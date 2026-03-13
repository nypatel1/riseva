#!/usr/bin/env python3
"""Automated tests for the book tracker database layer."""

import os
import sys

# Use a temporary database so tests don't affect real data
import database
database.DB_PATH = os.path.join(os.path.dirname(__file__), "test_books.db")

from database import (
    init_db,
    add_book,
    get_all_books,
    get_book_by_id,
    filter_books_by_status,
    filter_books_by_rating,
    search_books,
    get_books_sorted,
    update_book,
    delete_book,
)


def cleanup():
    if os.path.exists(database.DB_PATH):
        os.remove(database.DB_PATH)


def test_crud():
    cleanup()
    init_db()

    # ── CREATE ──────────────────────────────────────────────────────────────
    print("Testing CREATE...")
    add_book("Dune", "Frank Herbert", "Sci-Fi", 5, "finished", "2024-01-15", "A masterpiece")
    add_book("1984", "George Orwell", "Dystopian", 4, "finished", "2024-02-20", None)
    add_book("The Hobbit", "J.R.R. Tolkien", "Fantasy", 5, "finished", "2024-03-10", "Cozy adventure")
    add_book("Neuromancer", "William Gibson", "Sci-Fi", 3, "reading", "2024-04-01", None)
    add_book("Project Hail Mary", "Andy Weir", "Sci-Fi", None, "wishlist", "2024-04-15", "Recommended by a friend")

    all_books = get_all_books()
    assert len(all_books) == 5, f"Expected 5 books, got {len(all_books)}"
    print(f"  PASS: Created 5 books")

    # ── READ ────────────────────────────────────────────────────────────────
    print("Testing READ...")

    book = get_book_by_id(1)
    assert book is not None
    assert book["title"] == "Dune"
    print(f"  PASS: get_book_by_id(1) returned '{book['title']}'")

    missing = get_book_by_id(999)
    assert missing is None
    print(f"  PASS: get_book_by_id(999) returned None")

    # ── READ with FILTER (status) ───────────────────────────────────────────
    print("Testing FILTER by status...")
    finished = filter_books_by_status("finished")
    assert len(finished) == 3, f"Expected 3 finished, got {len(finished)}"
    print(f"  PASS: 3 books with status 'finished'")

    reading = filter_books_by_status("reading")
    assert len(reading) == 1
    print(f"  PASS: 1 book with status 'reading'")

    # ── READ with FILTER (rating) ───────────────────────────────────────────
    print("Testing FILTER by minimum rating...")
    top_rated = filter_books_by_rating(5)
    assert len(top_rated) == 2, f"Expected 2 five-star books, got {len(top_rated)}"
    print(f"  PASS: 2 books rated 5 stars")

    rated_3_plus = filter_books_by_rating(3)
    assert len(rated_3_plus) == 4, f"Expected 4 books rated 3+, got {len(rated_3_plus)}"
    print(f"  PASS: 4 books rated 3+ stars")

    # ── READ with SEARCH ────────────────────────────────────────────────────
    print("Testing SEARCH...")
    sci_fi = search_books("Sci-Fi")
    assert len(sci_fi) == 3
    print(f"  PASS: 3 books match 'Sci-Fi'")

    tolkien = search_books("Tolkien")
    assert len(tolkien) == 1
    print(f"  PASS: 1 book matches 'Tolkien'")

    # ── READ with SORT ──────────────────────────────────────────────────────
    print("Testing SORT...")
    by_title = get_books_sorted("title", "ASC")
    titles = [b["title"] for b in by_title]
    assert titles == sorted(titles), f"Titles not sorted: {titles}"
    print(f"  PASS: Books sorted by title ASC")

    by_rating_desc = get_books_sorted("rating", "DESC")
    ratings = [b["rating"] for b in by_rating_desc if b["rating"] is not None]
    assert ratings == sorted(ratings, reverse=True)
    print(f"  PASS: Books sorted by rating DESC")

    # ── UPDATE ──────────────────────────────────────────────────────────────
    print("Testing UPDATE...")
    success = update_book(2, rating=5, notes="Terrifyingly relevant")
    assert success is True
    updated = get_book_by_id(2)
    assert updated["rating"] == 5
    assert updated["notes"] == "Terrifyingly relevant"
    print(f"  PASS: Updated book #2 rating to 5 and added notes")

    no_change = update_book(2)
    assert no_change is False
    print(f"  PASS: update_book with no fields returns False")

    # ── DELETE ──────────────────────────────────────────────────────────────
    print("Testing DELETE...")
    deleted = delete_book(4)
    assert deleted is True
    assert get_book_by_id(4) is None
    print(f"  PASS: Deleted book #4")

    remaining = get_all_books()
    assert len(remaining) == 4
    print(f"  PASS: 4 books remaining after deletion")

    not_deleted = delete_book(999)
    assert not_deleted is False
    print(f"  PASS: delete_book(999) returned False")

    cleanup()
    print("\n  All tests passed!\n")


if __name__ == "__main__":
    try:
        test_crud()
    except AssertionError as e:
        print(f"\n  TEST FAILED: {e}\n")
        cleanup()
        sys.exit(1)
    except Exception as e:
        print(f"\n  ERROR: {e}\n")
        cleanup()
        sys.exit(1)
