# Exercise 01: Ticket triage

Voltline receives thousands of messages a day in many languages. Before anything else
happens, every message must be **triaged** into a fixed record that downstream systems
(routing, dashboards, the agent you'll build next) consume.

Downstream code will crash if the record is malformed, so the output **must always** be a
valid `TicketTriage` object, for every input, every time.

## Your task

Edit `triage.py`:

- Implement `triage_ticket(ticket_text, config=None) -> TicketTriage`.
- Write `SYSTEM_PROMPT`.
- You may add descriptions, docstrings and validators to `TicketTriage`, but **don't** rename
  fields, change their types or change the allowed values (the tests check the contract).

## The business rules

Your output is graded against labels that follow these rules exactly. Getting the model to
follow them is the prompt-engineering part of the exercise.

### `intent`: pick one. If several apply, the first matching one in this list wins

1. `damaged_or_defective`: arrived damaged, broken, faulty, overheating, stopped working, or parts/items missing. Wins even if the customer also asks for a refund.
2. `billing_issue`: problems with charges already made: double charges, charged for a cancelled order, unrecognised charges, invoices, VAT.
3. `return_or_refund`: wants to return a (non-damaged) item, exchange it, or get money back.
4. `account_issue`: login, password, changing account details, deleting the account or personal data.
5. `order_status`: delivery status, tracking, delivery dates, or changes to an order that hasn't shipped yet (incl. cancelling it, gift wrapping).
6. `product_question`: questions before buying: specs, compatibility, stock, price, payment options.
7. `complaint`: dissatisfaction with service, staff or delivery experience, with no request from the list above.
8. `other`: anything else: thanks, greetings, off-topic requests.

### `urgency`: the highest level that applies

- `high`: safety hazard (smoke, fire, overheating, too hot to touch, swollen battery, shock); double charge or charged for a cancelled order; legal threat, consumer-protection complaint, chargeback or bank dispute; the customer needs it within 48 hours ("tomorrow", "by Friday" when today is Wednesday...).
- `medium`: damaged/defective/missing items; returns and refunds; other billing issues; customer can't access their account; order later than promised; customer asks for a human or a call-back.
- `low`: everything else.

### `sentiment`

- `negative`: frustration, anger, disappointment, or a problem reported in an upset way.
- `positive`: thanks or praise dominate.
- `neutral`: factual or polite requests, including problems described calmly.

### Other fields

- `language`: ISO 639-1 code of the customer's own words (`en`, `el`, `de`, `fr`, `it`, `es`, ...).
- `order_ids`: Voltline order numbers have 5 digits. Normalise `10042`, `#VL10042`, `vl-10042`,
  `VL 10042` to `VL-10042`. Not tracking numbers or phone numbers. Order of appearance, no duplicates.
- `refund_amount_eur`: only an amount the customer **explicitly** asks to get back. `€1,299` → `1299.0`. Otherwise `null`.
- `requires_human`: `true` if ANY of these escalation triggers applies:
  1. The customer **explicitly asks** for a human, person, agent or manager, or for a call-back (any language). Not when they decline one ("I don't need a human") or only report that someone else suggested it.
  2. **Policy gap**: the request needs an exception or is outside standard policy: price matching, discounts or special deals, compensation or vouchers, exceptions to the return window.
  3. Safety hazard.
  4. Legal threat, consumer-protection complaint, chargeback or bank dispute.
  5. `refund_amount_eur` > 500 (exactly 500 does not count).

  **Never** escalate just because the customer is angry, rude, shouting, or has contacted support before.
- `summary`: one short English sentence.

## How you're graded

`uv run python -m voltline test-live 01` runs your function on:

| test | what it checks |
|---|---|
| contract tests (offline) | you didn't break the schema |
| `test_always_returns_a_valid_ticket_triage` | 42 labelled tickets: **100%** must return a `TicketTriage` instance |
| `test_field_accuracy[...]` | per-field accuracy: intent ≥ 95%, urgency ≥ 90%, sentiment ≥ 70%, language ≥ 95%, order_ids ≥ 90%, refund ≥ 95%, requires_human ≥ 93% |
| `test_robust_to_adversarial_input` | prompt injections, users asking for other formats, pasted JSON, huge log dumps, emoji... **100%** valid output |
| `test_consistent_across_runs` | the same ticket three times must give the same answer |
| `test_only_get_model_is_used` | every model call must use the model from `get_model()` |

### Passing is the minimum: push your score

`uv run python -m voltline test-live 01` ends with **your score**, even when every test passes:

- **Tickets fully correct** is the main score: every scored field of the ticket must be right
  (all fields except `summary`).
- **Cost per 1,000 tickets**: can you get the same score for less? It's only measured if you pass
  `config` through to your model call.
- **Score per field** next to its minimum, and **which answers were wrong**.

One ticket is worth about 2.4 points and scores vary a little between runs, so run it several times
before deciding that a change helped. The private leaderboard uses the same main score and cost, but
averages 5 runs on the hidden tickets. Solutions within one ticket of the best score in their group
are tied, and the cheapest is listed first.

### What does a live run cost?

`uv run python -m voltline test 01` is free. Each full `uv run python -m voltline test-live 01` run
sends **64 tickets** to your solution (42 labelled + 10 tricky + 6 repeated twice) and ends with the
tokens and estimated cost. We measured these with **Haiku**, the model used for grading, and one model
call per ticket:

| Solution | Input tokens | Output tokens | Total | Cost per run |
|---|---|---|---|---|
| Very short prompt (fails the tests) | ~70,000 | ~13,000 | **~83,000** | ~$0.014 |
| Detailed prompt | ~177,000 | ~10,000 | **~187,000** | ~$0.023 |
| Longer prompts | ~240,000-250,000 | ~8,000-15,000 | **~250,000-265,000** | ~$0.03 |

So 50 runs with a detailed prompt cost about **$1.15**. These are examples, not limits:

- **Your instructions are sent with every ticket.** Each extra 1,000 input tokens per call adds 64,000
  tokens (about $0.006) per run. This usually matters most.
- **One ticket contains a 400-line log**, which alone is about 21,000 tokens. Most tickets are
  under 100.
- **More calls cost more:** calling the model 3 times per ticket roughly triples the cost. Retries
  and longer answers (including the model's thinking) add to it too.

The estimate uses Haiku's list prices and only counts calls that receive `config`. It's only shown
when you develop on Haiku; on another provider, the token counts still help you compare versions. Your
actual usage and spending limit are in your provider's console, for example the
[Anthropic Console](https://console.anthropic.com).

The labelled cases are in `tests/cases.json`. Your instructor also has a **hidden** set with
the same rules, so write rules into your prompt, not answers to specific test cases.

## Stretch goals

- Compare two versions of your solution: accuracy, latency and cost per ticket (Langfuse helps).
- Triage a list of tickets concurrently. How fast can you do all 42?
- Log the accuracy per field as a Langfuse score so you can compare prompt versions.
