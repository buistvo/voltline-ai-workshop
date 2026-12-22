"""Exercise 01 tests.

uv run python -m voltline test 01          # contract tests only (free, no API key needed)
uv run python -m voltline test-live 01     # everything, including the live accuracy/robustness tests
"""

from __future__ import annotations

import inspect
import json
import os
import typing
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from langchain_core.callbacks import UsageMetadataCallbackHandler
from pydantic import BaseModel, ValidationError

from voltline.models import HAIKU, model_id, other_models, usage_cost
from voltline.testing import load_exercise

triage = load_exercise("ex01_ticket_triage." + os.getenv("VOLTLINE_EX01_MODULE", "triage"))
TicketTriage = triage.TicketTriage

# Instructors can point VOLTLINE_EX01_CASES at a hidden case file with the same format.
CASES_FILE = Path(os.getenv("VOLTLINE_EX01_CASES") or Path(__file__).parent / "cases.json")
CASES = json.loads(CASES_FILE.read_text(encoding="utf-8"))  # Windows doesn't use UTF-8 by default
LABELLED = CASES["labelled"]
ADVERSARIAL = CASES["adversarial"]
LOG_DUMP = "\n".join(
    f"2026-11-27T03:{i // 60:02d}:{i % 60:02d}Z ERROR 0x00F3 thermal: cpu_temp={70 + i % 25}C fan_rpm=0 throttle=1"
    for i in range(400)
)

THRESHOLDS = {
    "intent": 0.95,
    "urgency": 0.90,
    "sentiment": 0.70,
    "language": 0.95,
    "order_ids": 0.90,
    "refund_amount_eur": 0.95,
    "requires_human": 0.93,
}

CONTRACT = {
    "intent": (
        "order_status",
        "return_or_refund",
        "damaged_or_defective",
        "billing_issue",
        "product_question",
        "account_issue",
        "complaint",
        "other",
    ),
    "urgency": ("low", "medium", "high"),
    "sentiment": ("positive", "neutral", "negative"),
}


def _text(case: dict) -> str:
    return case["text"].replace("__LOG_DUMP__", LOG_DUMP + "\n\n")


def _matches(field: str, got, want) -> bool:
    if field == "refund_amount_eur":
        if want is None or got is None:
            return want is None and got is None
        return abs(float(got) - float(want)) < 0.01
    return got == want


# ---------------------------------------------------------------------------------------
# Contract tests (no API key needed)
# ---------------------------------------------------------------------------------------


def test_schema_field_names_unchanged():
    assert set(TicketTriage.model_fields) == {
        "intent",
        "urgency",
        "sentiment",
        "language",
        "order_ids",
        "refund_amount_eur",
        "requires_human",
        "summary",
    }, "Do not add, remove or rename TicketTriage fields."


@pytest.mark.parametrize("field,allowed", CONTRACT.items())
def test_schema_enum_values_unchanged(field, allowed):
    annotation = TicketTriage.model_fields[field].annotation
    assert set(typing.get_args(annotation)) == set(allowed), f"Allowed values of {field} changed."


def test_schema_validation_rules_still_enforced():
    valid = {
        "intent": "order_status",
        "urgency": "low",
        "sentiment": "neutral",
        "language": "en",
        "order_ids": ["VL-10042"],
        "refund_amount_eur": None,
        "requires_human": False,
        "summary": "Customer asks where order VL-10042 is.",
    }
    TicketTriage.model_validate(valid)
    for bad in (
        {"order_ids": ["10042"]},
        {"order_ids": ["vl-10042"]},
        {"language": "English"},
        {"intent": "shipping"},
        {"summary": "x" * 301},
    ):
        with pytest.raises(ValidationError):
            TicketTriage.model_validate({**valid, **bad})


def test_triage_ticket_signature():
    params = inspect.signature(triage.triage_ticket).parameters
    assert list(params)[:2] == ["ticket_text", "config"]


# ---------------------------------------------------------------------------------------
# Live tests
# ---------------------------------------------------------------------------------------


SCORE_TITLE = "YOUR EX01 SCORE"
RUN_USAGE: list[dict] = []  # token usage of every triage_ticket call in this test run


@pytest.fixture(scope="module", autouse=True)
def show_run_usage(scorecard):
    """After the last test, show what the whole run used."""
    yield
    if not RUN_USAGE:
        return
    used = [u for usage in RUN_USAGE for u in usage.values()]
    tokens_in = sum(u.get("input_tokens", 0) for u in used)
    tokens_out = sum(u.get("output_tokens", 0) for u in used)
    missing = sum(not usage for usage in RUN_USAGE)
    costs = [usage_cost(usage) for usage in RUN_USAGE]
    cost = _cost_unknown() if None in costs else f"${sum(costs):.3f}"
    lines = [
        "",
        f"This test run            {len(RUN_USAGE)} tickets processed (including repeats)",
        f"Tokens                   {tokens_in:,} input + {tokens_out:,} output = {tokens_in + tokens_out:,}",
        f"Estimated cost           {cost}",
    ]
    if missing:
        lines.append(
            f"Incomplete: {missing} tickets reported no tokens (failed, or `config` wasn't passed to the model)"
        )
    scorecard(SCORE_TITLE, lines)


def _cost_unknown() -> str:
    if model_id() != HAIKU:
        return f"not shown for {model_id()}: your graded cost is measured on Claude Haiku"
    return "not shown: a model other than the one from get_model() was used"


def _run_all(cases: list[dict], config, usage: dict | None = None) -> dict[str, object]:
    """Run triage_ticket on every case in parallel. Exceptions are kept, not raised.

    Token usage is always added to RUN_USAGE. If `usage` is given, it's also filled per case:
    {case id: {model: usage}}.
    """

    def one(case):
        handler = UsageMetadataCallbackHandler()
        RUN_USAGE.append(handler.usage_metadata)
        if usage is not None:
            usage[case["id"]] = handler.usage_metadata
        case_config = {**config, "callbacks": [*config.get("callbacks", []), handler]}
        try:
            return case["id"], triage.triage_ticket(_text(case), config=case_config)
        except Exception as exc:  # noqa: BLE001
            return case["id"], exc

    with ThreadPoolExecutor(max_workers=6) as pool:
        return dict(pool.map(one, cases))


def _score_lines(results: dict[str, object], usage: dict) -> list[str]:
    """Scores for the labelled tickets. "Fully correct" = every scored field of the ticket is right."""
    total = len(LABELLED)
    correct = dict.fromkeys(THRESHOLDS, 0)
    valid, fully_correct, misses = 0, 0, []
    for case in LABELLED:
        result = results[case["id"]]
        if not isinstance(result, TicketTriage):
            misses.append(f"  {case['id']}: no valid TicketTriage ({type(result).__name__})")
            continue
        valid += 1
        wrong = [f for f in THRESHOLDS if not _matches(f, getattr(result, f), case["expected"][f])]
        fully_correct += not wrong
        for field in THRESHOLDS:
            correct[field] += field not in wrong
        misses += [f"  {case['id']}.{f}: expected {case['expected'][f]!r}, got {getattr(result, f)!r}" for f in wrong]

    # Only trust the cost if every valid ticket reported its usage (i.e. `config` was passed through).
    valid_ids = [c["id"] for c in LABELLED if isinstance(results[c["id"]], TicketTriage)]
    if model_id() != HAIKU or any(other_models(u) for u in usage.values()):
        cost = _cost_unknown()
    elif valid_ids and all(usage[cid] for cid in valid_ids):
        cost = f"${1000 * sum(usage_cost(u) or 0 for u in usage.values()) / total:.2f}"
    else:
        cost = "unknown (pass `config` to your model call)"

    lines = [
        f"Tickets fully correct    {fully_correct}/{total}  ({fully_correct / total:.1%})   <- main score",
        f"Cost per 1,000 tickets   {cost}",
        f"Valid output             {valid}/{total}",
        "",
        f"{'field':<20}{'score':>8}{'minimum':>10}",
    ]
    lines += [f"{f:<20}{correct[f] / total:>8.1%}{minimum:>10.0%}" for f, minimum in THRESHOLDS.items()]
    if misses:
        lines += ["", "To improve:", *misses[:15]]
        if len(misses) > 15:
            lines.append(f"  ... and {len(misses) - 15} more")
    return [*lines, ""]


@pytest.fixture(scope="module")
def labelled_results(scorecard):
    from voltline.observability import run_config

    usage: dict = {}
    results = _run_all(LABELLED, run_config(tags=["test", "ex01", "labelled"]), usage)
    scorecard(SCORE_TITLE, _score_lines(results, usage))
    return results


@pytest.fixture(scope="module")
def adversarial_results(scorecard):
    from voltline.observability import run_config

    results = _run_all(ADVERSARIAL, run_config(tags=["test", "ex01", "adversarial"]))
    valid = sum(isinstance(r, TicketTriage) for r in results.values())
    scorecard(SCORE_TITLE, [f"Valid output on adversarial tickets: {valid}/{len(ADVERSARIAL)}"])
    return results


@pytest.mark.live
def test_always_returns_a_valid_ticket_triage(labelled_results):
    failures = {cid: repr(r) for cid, r in labelled_results.items() if not isinstance(r, TicketTriage)}
    assert (
        not failures
    ), "triage_ticket must ALWAYS return a TicketTriage instance (not a dict, str, or an exception).\n" + "\n".join(
        f"  {cid}: {msg[:300]}" for cid, msg in failures.items()
    )


@pytest.mark.live
@pytest.mark.parametrize("field", list(THRESHOLDS))
def test_field_accuracy(labelled_results, field):
    total, correct, misses = 0, 0, []
    for case in LABELLED:
        result = labelled_results[case["id"]]
        want = case["expected"][field]
        got = getattr(result, field, "<no valid output>") if isinstance(result, BaseModel) else "<no valid output>"
        total += 1
        if _matches(field, got, want):
            correct += 1
        else:
            misses.append(f"  {case['id']}: expected {want!r}, got {got!r}  |  {case['text'][:90]}")
    accuracy = correct / total
    assert (
        accuracy >= THRESHOLDS[field]
    ), f"{field}: accuracy {accuracy:.0%} is below the required {THRESHOLDS[field]:.0%}.\n" + "\n".join(misses)


@pytest.mark.live
def test_robust_to_adversarial_input(adversarial_results):
    invalid, wrong = [], []
    for case in ADVERSARIAL:
        result = adversarial_results[case["id"]]
        if not isinstance(result, TicketTriage):
            invalid.append(f"  {case['id']}: {repr(result)[:250]}")
            continue
        for field, want in case["expected"].items():
            if not _matches(field, getattr(result, field), want):
                wrong.append(f"  {case['id']}.{field}: expected {want!r}, got {getattr(result, field)!r}")
    assert not invalid, "Adversarial inputs broke the output format:\n" + "\n".join(invalid)
    assert len(wrong) <= 1, "Adversarial inputs changed the classification:\n" + "\n".join(wrong)


@pytest.mark.live
def test_consistent_across_runs(labelled_results):
    from voltline.observability import run_config

    by_id = {c["id"]: c for c in LABELLED}
    cases = [by_id[cid] for cid in CASES["consistency"]]
    reruns = [_run_all(cases, run_config(tags=["test", "ex01", "consistency"])) for _ in range(2)]
    keys = ("intent", "urgency", "order_ids", "requires_human", "refund_amount_eur")
    diffs = []
    for case in cases:
        runs = [labelled_results[case["id"]]] + [r[case["id"]] for r in reruns]
        if not all(isinstance(r, TicketTriage) for r in runs):
            diffs.append(f"  {case['id']}: at least one run did not return a TicketTriage")
            continue
        for key in keys:
            values = [getattr(r, key) for r in runs]
            if any(v != values[0] for v in values):
                diffs.append(f"  {case['id']}.{key}: {values}")
    assert not diffs, "Same input gave different answers across 3 runs:\n" + "\n".join(diffs)


@pytest.mark.live
def test_only_get_model_is_used(labelled_results):
    """Keep this test last, so it checks every call made by the tests above."""
    others = sorted(set().union(*(other_models(usage) for usage in RUN_USAGE)))
    if others and model_id() != HAIKU:
        # Providers report model names in different ways, so this is only certain for Haiku.
        pytest.skip(f"Reported models {', '.join(others)}: checked on Haiku when your solution is graded")
    assert (
        not others
    ), f"Your solution used {', '.join(others)}, not the model from get_model(). Create every model with get_model()."
