import sqlite3
from pathlib import Path

DB_PATH = Path("data.db")


def open_db():
    # read-only mode
    return sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=ro", uri=True)
