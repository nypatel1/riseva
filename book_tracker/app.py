#!/usr/bin/env python3
"""Book Tracker — a CLI app for managing your personal reading log."""

from datetime import date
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

VALID_STATUSES = ("reading", "finished", "wishlist", "dropped")
SORTABLE_COLUMNS = ("title", "author", "genre", "rating", "status", "date_added")


# ── Display helpers ─────────────────────────────────────────────────────────

def stars(n):
    if n is None:
        return "unrated"
    return "*" * n + " " * (5 - n) + f" ({n}/5)"


def print_book(book):
    print(f"  [{book['id']}] \"{book['title']}\" by {book['author']}")
    print(f"       Genre: {book['genre'] or '—'}  |  Status: {book['status']}  |  Rating: {stars(book['rating'])}")
    print(f"       Added: {book['date_added']}  |  Notes: {book['notes'] or '—'}")


def print_books(books, label="Results"):
    if not books:
        print(f"\n  No books found.\n")
        return
    print(f"\n  ── {label} ({len(books)} book{'s' if len(books) != 1 else ''}) ──\n")
    for b in books:
        print_book(b)
        print()


def prompt_choice(prompt_text, valid_options):
    while True:
        choice = input(prompt_text).strip().lower()
        if choice in valid_options:
            return choice
        print(f"  Invalid choice. Options: {', '.join(valid_options)}")


def prompt_int(prompt_text, min_val=None, max_val=None, allow_empty=False):
    while True:
        raw = input(prompt_text).strip()
        if allow_empty and raw == "":
            return None
        try:
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"  Must be at least {min_val}.")
                continue
            if max_val is not None and val > max_val:
                print(f"  Must be at most {max_val}.")
                continue
            return val
        except ValueError:
            print("  Please enter a valid number.")


# ── CRUD menu actions ──────────────────────────────────────────────────────

def action_add():
    print("\n  ── Add a New Book ──\n")
    title = input("  Title: ").strip()
    if not title:
        print("  Title is required. Cancelled.\n")
        return
    author = input("  Author: ").strip()
    if not author:
        print("  Author is required. Cancelled.\n")
        return
    genre = input("  Genre (optional, press Enter to skip): ").strip() or None
    rating = prompt_int("  Rating 1-5 (optional, press Enter to skip): ", 1, 5, allow_empty=True)
    print(f"  Status options: {', '.join(VALID_STATUSES)}")
    status = prompt_choice("  Status [default: wishlist]: ", (*VALID_STATUSES, ""))
    if status == "":
        status = "wishlist"
    notes = input("  Notes (optional, press Enter to skip): ").strip() or None
    today = date.today().isoformat()

    add_book(title, author, genre, rating, status, today, notes)
    print(f"\n  Added \"{title}\" to your library!\n")


def action_view_all():
    books = get_all_books()
    print_books(books, label="Your Library")


def action_filter_status():
    print(f"\n  Filter by status: {', '.join(VALID_STATUSES)}")
    status = prompt_choice("  Choose status: ", VALID_STATUSES)
    books = filter_books_by_status(status)
    print_books(books, label=f"Books with status '{status}'")


def action_filter_rating():
    min_r = prompt_int("\n  Show books rated at least (1-5): ", 1, 5)
    books = filter_books_by_rating(min_r)
    print_books(books, label=f"Books rated {min_r}+ stars")


def action_search():
    keyword = input("\n  Search title / author / genre: ").strip()
    if not keyword:
        print("  Search term required.\n")
        return
    books = search_books(keyword)
    print_books(books, label=f"Search results for '{keyword}'")


def action_sort():
    print(f"\n  Sort by: {', '.join(SORTABLE_COLUMNS)}")
    col = prompt_choice("  Column: ", SORTABLE_COLUMNS)
    direction = prompt_choice("  Direction (asc / desc): ", ("asc", "desc"))
    books = get_books_sorted(col, direction)
    print_books(books, label=f"Sorted by {col} ({direction})")


def action_update():
    book_id = prompt_int("\n  Enter book ID to update: ", min_val=1)
    book = get_book_by_id(book_id)
    if not book:
        print(f"  No book found with ID {book_id}.\n")
        return

    print(f"\n  Updating: \"{book['title']}\" by {book['author']}")
    print("  Press Enter on any field to keep the current value.\n")

    new_title = input(f"  Title [{book['title']}]: ").strip() or None
    new_author = input(f"  Author [{book['author']}]: ").strip() or None
    new_genre = input(f"  Genre [{book['genre'] or '—'}]: ").strip() or None
    new_rating = prompt_int(
        f"  Rating [{stars(book['rating'])}]: ", 1, 5, allow_empty=True
    )
    print(f"  Status options: {', '.join(VALID_STATUSES)}")
    new_status_raw = input(f"  Status [{book['status']}]: ").strip().lower()
    new_status = new_status_raw if new_status_raw in VALID_STATUSES else None
    new_notes = input(f"  Notes [{book['notes'] or '—'}]: ").strip() or None

    changed = update_book(
        book_id,
        title=new_title,
        author=new_author,
        genre=new_genre,
        rating=new_rating,
        status=new_status,
        notes=new_notes,
    )

    if changed:
        print(f"\n  Book #{book_id} updated!\n")
    else:
        print(f"\n  No changes made.\n")


def action_delete():
    book_id = prompt_int("\n  Enter book ID to delete: ", min_val=1)
    book = get_book_by_id(book_id)
    if not book:
        print(f"  No book found with ID {book_id}.\n")
        return

    print_book(book)
    confirm = input("\n  Are you sure you want to delete this book? (yes/no): ").strip().lower()
    if confirm == "yes":
        delete_book(book_id)
        print(f"  Deleted \"{book['title']}\".\n")
    else:
        print("  Cancelled.\n")


# ── Main menu ──────────────────────────────────────────────────────────────

MENU = """
  ╔══════════════════════════════════════╗
  ║        📖  Book Tracker  📖         ║
  ╠══════════════════════════════════════╣
  ║  1. Add a book                      ║
  ║  2. View all books                  ║
  ║  3. Filter by status                ║
  ║  4. Filter by minimum rating        ║
  ║  5. Search by keyword               ║
  ║  6. Sort books                      ║
  ║  7. Update a book                   ║
  ║  8. Delete a book                   ║
  ║  9. Quit                            ║
  ╚══════════════════════════════════════╝
"""

ACTIONS = {
    "1": action_add,
    "2": action_view_all,
    "3": action_filter_status,
    "4": action_filter_rating,
    "5": action_search,
    "6": action_sort,
    "7": action_update,
    "8": action_delete,
}


def main():
    init_db()
    print("\n  Welcome to Book Tracker!")
    print("  Track your reading life with a personal SQLite-powered library.\n")

    while True:
        print(MENU)
        choice = input("  Enter choice (1-9): ").strip()

        if choice == "9":
            print("\n  Happy reading! Goodbye.\n")
            break
        elif choice in ACTIONS:
            ACTIONS[choice]()
        else:
            print("  Invalid option. Please choose 1-9.\n")


if __name__ == "__main__":
    main()
