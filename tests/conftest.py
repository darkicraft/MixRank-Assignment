import sqlite3

import pytest

import backend.db as db_module


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE app (
            id int primary key,
            name text,
            five_star_ratings int
        );
        CREATE TABLE sdk (
            id int primary key,
            name text
        );
        CREATE TABLE app_sdk (
            app_id int references app(id),
            sdk_id int references sdk(id),
            installed boolean,
            primary key (app_id, sdk_id)
        );
        """
    )
    conn.executemany(
        "INSERT INTO sdk (id, name) VALUES (?, ?)",
        [(1, "Alpha"), (2, "Beta"), (3, "Gamma")],
    )
    conn.executemany(
        "INSERT INTO app (id, name, five_star_ratings) VALUES (?, ?, ?)",
        [
            (10, "App Ten", 10),
            (20, "App Twenty", 20),
            (30, "App Thirty", 30),
            (40, "App Forty", 40),
            (50, "App Fifty", 50),
            (60, "App Sixty", 60),
            (70, "App Seventy", 70),
            (80, "App Eighty", 80),
            (90, "App Ninety", 90),
        ],
    )
    conn.executemany(
        "INSERT INTO app_sdk (app_id, sdk_id, installed) VALUES (?, ?, ?)",
        [
            (10, 1, 1),
            (20, 1, 0),
            (20, 2, 1),
            (30, 1, 0),
            (40, 1, 0),
            (40, 3, 1),
            (50, 2, 1),
            (60, 2, 0),
            (60, 1, 1),
            (70, 1, 1),
            (70, 2, 1),
            (80, 3, 1),
        ],
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(db_module, "DB_PATH", path)
    return path


@pytest.fixture
def client(test_db):
    from fastapi.testclient import TestClient

    from main import app

    with TestClient(app) as test_client:
        yield test_client
