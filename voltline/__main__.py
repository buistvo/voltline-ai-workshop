"""Workshop commands that work the same on Windows, macOS and Linux.

uv run python -m voltline setup          # create the practice database (uv installs the packages)
uv run python -m voltline check          # check your .env, model and Langfuse
uv run python -m voltline test 01        # free offline tests for exercise 01
uv run python -m voltline test-live 01   # all tests, including live ones (costs a few cents)
uv run python -m voltline test-all       # offline tests for every exercise
uv run python -m voltline app            # the Streamlit playground
uv run python -m voltline format         # format your code with black
uv run python -m voltline seed           # recreate the practice database
"""

from __future__ import annotations

import subprocess
import sys

from voltline.config import REPO_ROOT

USAGE = __doc__.split("\n\n", 1)[1]


def _exercise(number: str | None) -> str:
    if not number:
        raise SystemExit("Which exercise? For example: uv run python -m voltline test 01")
    matches = sorted((REPO_ROOT / "exercises").glob(f"ex{number.zfill(2)}_*"))
    if not matches:
        raise SystemExit(f"No exercise {number} in exercises/. Get new exercises with the update command.")
    return str(matches[0].relative_to(REPO_ROOT))


def _run(*args: str) -> int:
    return subprocess.run([sys.executable, *args], cwd=REPO_ROOT).returncode


def main(argv: list[str]) -> int:
    command, number = (argv + [None, None])[:2]
    if command in ("setup", "seed"):
        return _run("scripts/seed_db.py")
    if command == "check":
        return _run("scripts/check_setup.py")
    if command == "test":
        return _run("-m", "pytest", _exercise(number), "-m", "not live")
    if command == "test-live":
        return _run("-m", "pytest", _exercise(number))
    if command == "test-all":
        return _run("-m", "pytest", "exercises", "-m", "not live")
    if command == "app":
        return _run("-m", "streamlit", "run", "app/streamlit_app.py")
    if command == "format":
        return _run("-m", "black", ".")
    print(USAGE)
    return 0 if command in (None, "help", "-h", "--help") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
