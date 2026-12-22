"""Access to the Voltline SQLite database (customers, products, orders, tickets, refunds).

    from voltline.db import get_connection

    with get_connection() as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", ("VL-10042",)).fetchone()
        print(dict(row))

The DB is created by `scripts/seed_db.py` (run `uv run python -m voltline seed`). Tests run against a
temporary copy, so feel free to write to it.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from voltline.config import get_settings


def db_path() -> Path:
    return get_settings().db_path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    path = db_path()
    if not path.exists():
        raise FileNotFoundError(f"Database not found at {path}. Run `uv run python -m voltline seed` first.")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
