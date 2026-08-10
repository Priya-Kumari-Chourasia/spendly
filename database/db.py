import sqlite3
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "spendly.db"

CATEGORIES = ["Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"]


def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at    TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            amount      REAL NOT NULL,
            category    TEXT NOT NULL,
            date        TEXT NOT NULL,
            description TEXT,
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)
    conn.commit()
    conn.close()


def _seed_expense_rows(user_id):
    today = date.today()
    days = [1, 5, 8, 12, 15, 18, 22, 25]
    descriptions = {
        "Food": "Groceries",
        "Transport": "Metro card recharge",
        "Bills": "Electricity bill",
        "Health": "Pharmacy",
        "Entertainment": "Movie tickets",
        "Shopping": "New shoes",
        "Other": "Miscellaneous",
    }
    amounts = {
        "Food": 450.00,
        "Transport": 150.00,
        "Bills": 2500.00,
        "Health": 800.00,
        "Entertainment": 600.00,
        "Shopping": 1800.00,
        "Other": 300.00,
    }

    rows = []
    for i, category in enumerate(CATEGORIES):
        spent_on = today.replace(day=days[i])
        rows.append((user_id, amounts[category], category, spent_on.isoformat(), descriptions[category]))

    # 8th row: a second Food entry, since it's the most frequent real-world category.
    rows.append((user_id, 350.00, "Food", today.replace(day=days[7]).isoformat(), "Lunch with team"))

    return rows


def seed_db():
    conn = get_db()
    cur = conn.cursor()

    if cur.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        conn.close()
        return

    cur.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
    )
    user_id = cur.lastrowid

    cur.executemany(
        """INSERT INTO expenses (user_id, amount, category, date, description)
           VALUES (?, ?, ?, ?, ?)""",
        _seed_expense_rows(user_id),
    )
    conn.commit()
    conn.close()
