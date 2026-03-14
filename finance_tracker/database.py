import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            description     TEXT    NOT NULL,
            amount          REAL    NOT NULL CHECK(amount > 0),
            category        TEXT    NOT NULL,
            type            TEXT    NOT NULL CHECK(type IN ('income', 'expense')),
            date            TEXT    NOT NULL,
            payment_method  TEXT,
            notes           TEXT
        )
    """)
    conn.commit()
    conn.close()


# ── Create ──────────────────────────────────────────────────────────────────

def add_transaction(description, amount, category, txn_type, date, payment_method, notes):
    conn = get_connection()
    conn.execute(
        """INSERT INTO transactions
           (description, amount, category, type, date, payment_method, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (description, amount, category, txn_type, date, payment_method, notes),
    )
    conn.commit()
    conn.close()


# ── Read ────────────────────────────────────────────────────────────────────

def get_all_transactions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC").fetchall()
    conn.close()
    return rows


def get_transaction_by_id(txn_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM transactions WHERE id = ?", (txn_id,)).fetchone()
    conn.close()
    return row


def filter_by_type(txn_type):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE type = ? ORDER BY date DESC",
        (txn_type,),
    ).fetchall()
    conn.close()
    return rows


def filter_by_category(category):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE category = ? ORDER BY date DESC",
        (category,),
    ).fetchall()
    conn.close()
    return rows


def filter_by_date_range(start_date, end_date):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE date BETWEEN ? AND ? ORDER BY date DESC",
        (start_date, end_date),
    ).fetchall()
    conn.close()
    return rows


def search_transactions(keyword):
    conn = get_connection()
    pattern = f"%{keyword}%"
    rows = conn.execute(
        """SELECT * FROM transactions
           WHERE description LIKE ? OR category LIKE ? OR notes LIKE ?
           ORDER BY date DESC""",
        (pattern, pattern, pattern),
    ).fetchall()
    conn.close()
    return rows


def get_transactions_sorted(column, direction="ASC"):
    allowed_columns = {"description", "amount", "category", "type", "date", "payment_method"}
    if column not in allowed_columns:
        column = "date"
    if direction.upper() not in ("ASC", "DESC"):
        direction = "ASC"
    conn = get_connection()
    rows = conn.execute(
        f"SELECT * FROM transactions ORDER BY {column} {direction.upper()}"
    ).fetchall()
    conn.close()
    return rows


def get_summary_by_category(txn_type=None):
    conn = get_connection()
    if txn_type:
        rows = conn.execute(
            """SELECT category, type, COUNT(*) as count, SUM(amount) as total
               FROM transactions WHERE type = ?
               GROUP BY category ORDER BY total DESC""",
            (txn_type,),
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT category, type, COUNT(*) as count, SUM(amount) as total
               FROM transactions
               GROUP BY category, type ORDER BY type, total DESC"""
        ).fetchall()
    conn.close()
    return rows


def get_totals():
    conn = get_connection()
    row = conn.execute(
        """SELECT
               COALESCE(SUM(CASE WHEN type='income'  THEN amount ELSE 0 END), 0) AS total_income,
               COALESCE(SUM(CASE WHEN type='expense'  THEN amount ELSE 0 END), 0) AS total_expenses
           FROM transactions"""
    ).fetchone()
    conn.close()
    return row["total_income"], row["total_expenses"]


# ── Update ──────────────────────────────────────────────────────────────────

def update_transaction(txn_id, **fields):
    allowed = {"description", "amount", "category", "type", "payment_method", "notes"}
    updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
    if not updates:
        return False

    set_clause = ", ".join(f"{col} = ?" for col in updates)
    values = list(updates.values()) + [txn_id]

    conn = get_connection()
    cursor = conn.execute(
        f"UPDATE transactions SET {set_clause} WHERE id = ?", values
    )
    conn.commit()
    changed = cursor.rowcount > 0
    conn.close()
    return changed


# ── Delete ──────────────────────────────────────────────────────────────────

def delete_transaction(txn_id):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (txn_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
