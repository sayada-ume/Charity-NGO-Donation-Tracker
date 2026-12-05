import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("charity_ngo.db")

def get_connection():
    """Open a SQLite connection and return rows by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    """Create normalized tables if they do not already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS donors (
                donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                pan_number TEXT NOT NULL UNIQUE,
                email TEXT,
                phone TEXT NOT NULL,
                city TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS causes (
                cause_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                target_amount REAL NOT NULL CHECK(target_amount >= 0),
                raised_amount REAL NOT NULL DEFAULT 0 CHECK(raised_amount >= 0)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS donations (
                donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                donor_id INTEGER NOT NULL,
                cause_id INTEGER NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                donation_date TEXT NOT NULL,
                receipt_no TEXT NOT NULL UNIQUE,
                is_80g_issued INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(donor_id) REFERENCES donors(donor_id) ON DELETE RESTRICT,
                FOREIGN KEY(cause_id) REFERENCES causes(cause_id) ON DELETE RESTRICT
            )
        """)
        conn.commit()

if __name__ == "__main__":
    initialize_database()
    print(f"Database ready: {DB_PATH}")
