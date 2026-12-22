"""Shared pytest fixtures. Every test runs against a fresh temporary copy of the Voltline DB."""

from __future__ import annotations

import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

from voltline.config import DATA_DIR
from voltline.observability import flush, run_config

SOURCE_DB = DATA_DIR / "voltline.db"
RUN_ID = uuid.uuid4().hex[:8]
SCORECARDS: dict[str, list[str]] = {}


def pytest_configure(config):
    if not SOURCE_DB.exists():
        subprocess.run([sys.executable, str(Path(__file__).parent / "scripts" / "seed_db.py")], check=True)


def pytest_collection_modifyitems(config, items):
    from voltline.models import missing_key

    if not (key := missing_key()):
        return
    skip = pytest.mark.skip(reason=f"live test: set {key} in .env to run it")
    for item in items:
        if "live" in item.keywords:
            item.add_marker(skip)


def pytest_sessionfinish(session, exitstatus):
    flush()


def pytest_terminal_summary(terminalreporter):
    """Print the scores collected during the run (also when every test passes)."""
    for title, lines in SCORECARDS.items():
        terminalreporter.write_sep("=", title)
        for line in lines:
            terminalreporter.write_line(line)


@pytest.fixture(scope="session")
def scorecard():
    """Call scorecard(title, lines) to show results at the end of the test run."""

    def add(title: str, lines: list[str]) -> None:
        SCORECARDS.setdefault(title, []).extend(lines)

    return add


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch) -> Path:
    """Point VOLTLINE_DB_PATH at a throwaway copy of the database."""
    path = tmp_path / "voltline.db"
    shutil.copy(SOURCE_DB, path)
    monkeypatch.setenv("VOLTLINE_DB_PATH", str(path))
    return path


@pytest.fixture
def trace_config(request):
    """A RunnableConfig that tags the Langfuse trace with the exercise and test name.

    In Langfuse, filter by session `test-<run id>` or tag `test` to find the traces.
    """

    def make(**kwargs):
        exercise = Path(request.node.fspath).parent.parent.name
        return run_config(
            session_id=f"test-{RUN_ID}",
            tags=["test", exercise, request.node.name],
            **kwargs,
        )

    return make
