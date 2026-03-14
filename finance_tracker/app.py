#!/usr/bin/env python3
"""Personal Finance Tracker — a CLI app for managing income and expenses."""

from datetime import date
from database import (
    init_db,
    add_transaction,
    get_all_transactions,
    get_transaction_by_id,
    filter_by_type,
    filter_by_category,
    filter_by_date_range,
    search_transactions,
    get_transactions_sorted,
    get_summary_by_category,
    get_totals,
    update_transaction,
    delete_transaction,
)

VALID_TYPES = ("income", "expense")
SORTABLE_COLUMNS = ("description", "amount", "category", "type", "date", "payment_method")
CATEGORIES = {
    "expense": [
        "Food", "Rent", "Utilities", "Transportation", "Entertainment",
        "Shopping", "Health", "Education", "Subscriptions", "Other",
    ],
    "income": [
        "Salary", "Freelance", "Investment", "Gift", "Refund", "Other",
    ],
}


# ── Display helpers ─────────────────────────────────────────────────────────

def fmt_money(amount):
    return f"${amount:,.2f}"


def print_transaction(txn):
    sign = "+" if txn["type"] == "income" else "-"
    color_amount = f"{sign}{fmt_money(txn['amount'])}"
    print(f"  [{txn['id']:>3}]  {txn['date']}  {color_amount:<14} {txn['category']:<16} {txn['description']}")
    extras = []
    if txn["payment_method"]:
        extras.append(f"Paid via: {txn['payment_method']}")
    if txn["notes"]:
        extras.append(f"Notes: {txn['notes']}")
    if extras:
        print(f"        {'  |  '.join(extras)}")


def print_transactions(transactions, label="Results"):
    if not transactions:
        print(f"\n  No transactions found.\n")
        return
    count = len(transactions)
    print(f"\n  -- {label} ({count} transaction{'s' if count != 1 else ''}) --\n")
    print(f"  {'ID':>5}  {'Date':<12} {'Amount':<14} {'Category':<16} Description")
    print(f"  {'---':>5}  {'----':<12} {'------':<14} {'--------':<16} -----------")
    for txn in transactions:
        print_transaction(txn)
    print()


def prompt_choice(prompt_text, valid_options):
    while True:
        choice = input(prompt_text).strip().lower()
        if choice in valid_options:
            return choice
        print(f"  Invalid choice. Options: {', '.join(valid_options)}")


def prompt_float(prompt_text, min_val=None, allow_empty=False):
    while True:
        raw = input(prompt_text).strip()
        if allow_empty and raw == "":
            return None
        try:
            val = float(raw)
            if min_val is not None and val <= min_val:
                print(f"  Must be greater than {min_val}.")
                continue
            return round(val, 2)
        except ValueError:
            print("  Please enter a valid number.")


def prompt_int(prompt_text, min_val=None):
    while True:
        raw = input(prompt_text).strip()
        try:
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"  Must be at least {min_val}.")
                continue
            return val
        except ValueError:
            print("  Please enter a valid number.")


def prompt_date(prompt_text, allow_empty=False):
    while True:
        raw = input(prompt_text).strip()
        if allow_empty and raw == "":
            return None
        try:
            year, month, day = raw.split("-")
            date(int(year), int(month), int(day))
            return raw
        except (ValueError, TypeError):
            print("  Please enter a valid date in YYYY-MM-DD format.")


def pick_category(txn_type):
    cats = CATEGORIES.get(txn_type, CATEGORIES["expense"])
    print(f"  Categories for {txn_type}:")
    for i, cat in enumerate(cats, 1):
        print(f"    {i}. {cat}")
    print(f"    {len(cats) + 1}. Enter custom category")
    while True:
        raw = input("  Pick a number: ").strip()
        try:
            idx = int(raw)
            if 1 <= idx <= len(cats):
                return cats[idx - 1]
            elif idx == len(cats) + 1:
                custom = input("  Enter custom category: ").strip()
                if custom:
                    return custom
                print("  Category cannot be empty.")
            else:
                print(f"  Pick 1-{len(cats) + 1}.")
        except ValueError:
            print("  Please enter a number.")


# ── CRUD menu actions ──────────────────────────────────────────────────────

def action_add():
    print("\n  -- Add a Transaction --\n")
    txn_type = prompt_choice("  Type (income / expense): ", VALID_TYPES)
    description = input("  Description: ").strip()
    if not description:
        print("  Description is required. Cancelled.\n")
        return
    amount = prompt_float("  Amount: $", min_val=0)
    category = pick_category(txn_type)
    payment_method = input("  Payment method (optional, press Enter to skip): ").strip() or None
    print(f"  Date (YYYY-MM-DD), or press Enter for today ({date.today().isoformat()}):")
    txn_date = prompt_date("  Date: ", allow_empty=True) or date.today().isoformat()
    notes = input("  Notes (optional, press Enter to skip): ").strip() or None

    add_transaction(description, amount, category, txn_type, txn_date, payment_method, notes)
    sign = "+" if txn_type == "income" else "-"
    print(f"\n  Added {txn_type}: {sign}{fmt_money(amount)} — {description}\n")


def action_view_all():
    txns = get_all_transactions()
    print_transactions(txns, label="All Transactions")
    if txns:
        total_income, total_expenses = get_totals()
        net = total_income - total_expenses
        print(f"  Total Income:   {fmt_money(total_income)}")
        print(f"  Total Expenses: {fmt_money(total_expenses)}")
        print(f"  Net Balance:    {fmt_money(net)}\n")


def action_filter_type():
    txn_type = prompt_choice("\n  Show (income / expense): ", VALID_TYPES)
    txns = filter_by_type(txn_type)
    print_transactions(txns, label=f"{txn_type.title()} Transactions")
    if txns:
        total = sum(t["amount"] for t in txns)
        print(f"  Total {txn_type}: {fmt_money(total)}\n")


def action_filter_category():
    category = input("\n  Enter category to filter by: ").strip()
    if not category:
        print("  Category required.\n")
        return
    txns = filter_by_category(category)
    print_transactions(txns, label=f"Category: {category}")
    if txns:
        total = sum(t["amount"] for t in txns)
        print(f"  Total for '{category}': {fmt_money(total)}\n")


def action_filter_date():
    print("\n  Enter a date range (YYYY-MM-DD):")
    start = prompt_date("  Start date: ")
    end = prompt_date("  End date:   ")
    txns = filter_by_date_range(start, end)
    print_transactions(txns, label=f"Transactions from {start} to {end}")
    if txns:
        income = sum(t["amount"] for t in txns if t["type"] == "income")
        expenses = sum(t["amount"] for t in txns if t["type"] == "expense")
        print(f"  Period income:   {fmt_money(income)}")
        print(f"  Period expenses: {fmt_money(expenses)}")
        print(f"  Period net:      {fmt_money(income - expenses)}\n")


def action_search():
    keyword = input("\n  Search description / category / notes: ").strip()
    if not keyword:
        print("  Search term required.\n")
        return
    txns = search_transactions(keyword)
    print_transactions(txns, label=f"Search results for '{keyword}'")


def action_sort():
    print(f"\n  Sort by: {', '.join(SORTABLE_COLUMNS)}")
    col = prompt_choice("  Column: ", SORTABLE_COLUMNS)
    direction = prompt_choice("  Direction (asc / desc): ", ("asc", "desc"))
    txns = get_transactions_sorted(col, direction)
    print_transactions(txns, label=f"Sorted by {col} ({direction})")


def action_summary():
    print("\n  -- Spending Summary by Category --\n")
    rows = get_summary_by_category()
    if not rows:
        print("  No transactions yet.\n")
        return

    current_type = None
    for row in rows:
        if row["type"] != current_type:
            current_type = row["type"]
            print(f"  {current_type.upper()}:")
        print(f"    {row['category']:<20} {row['count']:>3} transaction(s)   {fmt_money(row['total']):>12}")
    print()

    total_income, total_expenses = get_totals()
    net = total_income - total_expenses
    print(f"  Total Income:   {fmt_money(total_income)}")
    print(f"  Total Expenses: {fmt_money(total_expenses)}")
    print(f"  Net Balance:    {fmt_money(net)}\n")


def action_update():
    txn_id = prompt_int("\n  Enter transaction ID to update: ", min_val=1)
    txn = get_transaction_by_id(txn_id)
    if not txn:
        print(f"  No transaction found with ID {txn_id}.\n")
        return

    print(f"\n  Updating transaction #{txn_id}:")
    print_transaction(txn)
    print("\n  Press Enter on any field to keep the current value.\n")

    new_desc = input(f"  Description [{txn['description']}]: ").strip() or None
    new_amount = prompt_float(f"  Amount [{fmt_money(txn['amount'])}]: $", min_val=0, allow_empty=True)
    new_category = input(f"  Category [{txn['category']}]: ").strip() or None
    new_type_raw = input(f"  Type [{txn['type']}]: ").strip().lower()
    new_type = new_type_raw if new_type_raw in VALID_TYPES else None
    new_method = input(f"  Payment method [{txn['payment_method'] or '—'}]: ").strip() or None
    new_notes = input(f"  Notes [{txn['notes'] or '—'}]: ").strip() or None

    changed = update_transaction(
        txn_id,
        description=new_desc,
        amount=new_amount,
        category=new_category,
        type=new_type,
        payment_method=new_method,
        notes=new_notes,
    )

    if changed:
        print(f"\n  Transaction #{txn_id} updated!\n")
    else:
        print(f"\n  No changes made.\n")


def action_delete():
    txn_id = prompt_int("\n  Enter transaction ID to delete: ", min_val=1)
    txn = get_transaction_by_id(txn_id)
    if not txn:
        print(f"  No transaction found with ID {txn_id}.\n")
        return

    print()
    print_transaction(txn)
    confirm = input("\n  Are you sure you want to delete this? (yes/no): ").strip().lower()
    if confirm == "yes":
        delete_transaction(txn_id)
        print(f"  Deleted transaction #{txn_id}.\n")
    else:
        print("  Cancelled.\n")


# ── Main menu ──────────────────────────────────────────────────────────────

MENU = """
  ========================================
       Personal Finance Tracker
  ========================================
   1.  Add a transaction
   2.  View all transactions
   3.  Filter by type (income/expense)
   4.  Filter by category
   5.  Filter by date range
   6.  Search by keyword
   7.  Sort transactions
   8.  Spending summary
   9.  Update a transaction
  10.  Delete a transaction
   0.  Quit
  ========================================
"""

ACTIONS = {
    "1": action_add,
    "2": action_view_all,
    "3": action_filter_type,
    "4": action_filter_category,
    "5": action_filter_date,
    "6": action_search,
    "7": action_sort,
    "8": action_summary,
    "9": action_update,
    "10": action_delete,
}


def main():
    init_db()
    print("\n  Welcome to Personal Finance Tracker!")
    print("  Track your income and expenses with a SQLite-powered ledger.\n")

    while True:
        print(MENU)
        choice = input("  Enter choice (0-10): ").strip()

        if choice == "0":
            print("\n  Goodbye! Stay on budget.\n")
            break
        elif choice in ACTIONS:
            ACTIONS[choice]()
        else:
            print("  Invalid option. Please choose 0-10.\n")


if __name__ == "__main__":
    main()
