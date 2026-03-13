import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            author      TEXT    NOT NULL,
            genre       TEXT,
            rating      INTEGER CHECK(rating BETWEEN 1 AND 5),
            status      TEXT    NOT NULL DEFAULT 'wishlist'
                                CHECK(status IN ('reading','finished','wishlist','dropped')),
            date_added  TEXT    NOT NULL,
            notes       TEXT
        )
    """)
    conn.commit()
    conn.close()


# ── Create ──────────────────────────────────────────────────────────────────

def add_book(title, author, genre, rating, status, date_added, notes):
    conn = get_connection()
    conn.execute(
        """INSERT INTO books (title, author, genre, rating, status, date_added, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (title, author, genre, rating, status, date_added, notes),
    )
    conn.commit()
    conn.close()


# ── Read ────────────────────────────────────────────────────────────────────

def get_all_books():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM books ORDER BY id").fetchall()
    conn.close()
    return rows


def get_book_by_id(book_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    return row


def filter_books_by_status(status):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM books WHERE status = ? ORDER BY date_added DESC",
        (status,),
    ).fetchall()
    conn.close()
    return rows


def filter_books_by_rating(min_rating):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM books WHERE rating >= ? ORDER BY rating DESC",
        (min_rating,),
    ).fetchall()
    conn.close()
    return rows


def search_books(keyword):
    conn = get_connection()
    pattern = f"%{keyword}%"
    rows = conn.execute(
        "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR genre LIKE ? ORDER BY title",
        (pattern, pattern, pattern),
    ).fetchall()
    conn.close()
    return rows


def get_books_sorted(column, direction="ASC"):
    allowed_columns = {"title", "author", "genre", "rating", "status", "date_added"}
    if column not in allowed_columns:
        column = "title"
    if direction.upper() not in ("ASC", "DESC"):
        direction = "ASC"
    conn = get_connection()
    rows = conn.execute(
        f"SELECT * FROM books ORDER BY {column} {direction.upper()}"
    ).fetchall()
    conn.close()
    return rows


# ── Update ──────────────────────────────────────────────────────────────────

def update_book(book_id, **fields):
    allowed = {"title", "author", "genre", "rating", "status", "notes"}
    updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
    if not updates:
        return False

    set_clause = ", ".join(f"{col} = ?" for col in updates)
    values = list(updates.values()) + [book_id]

    conn = get_connection()
    cursor = conn.execute(
        f"UPDATE books SET {set_clause} WHERE id = ?", values
    )
    conn.commit()
    changed = cursor.rowcount > 0
    conn.close()
    return changed


# ── Delete ──────────────────────────────────────────────────────────────────

def delete_book(book_id):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
