#!/usr/bin/env python3
"""Automated tests for the personal finance tracker database layer."""

import os
import sys

import database
database.DB_PATH = os.path.join(os.path.dirname(__file__), "test_finance.db")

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


def cleanup():
    if os.path.exists(database.DB_PATH):
        os.remove(database.DB_PATH)


def test_all():
    cleanup()
    init_db()
    passed = 0

    # ── CREATE ──────────────────────────────────────────────────────────────
    print("Testing CREATE...")

    add_transaction("Grocery run", 85.50, "Food", "expense", "2024-03-01", "Credit Card", "Weekly groceries")
    add_transaction("Electric bill", 120.00, "Utilities", "expense", "2024-03-02", "Bank Transfer", None)
    add_transaction("Monthly salary", 4500.00, "Salary", "income", "2024-03-01", "Direct Deposit", "March pay")
    add_transaction("Coffee shop", 6.75, "Food", "expense", "2024-03-05", "Cash", None)
    add_transaction("Freelance project", 800.00, "Freelance", "income", "2024-03-10", "PayPal", "Logo design")
    add_transaction("Netflix", 15.99, "Subscriptions", "expense", "2024-03-01", "Credit Card", None)
    add_transaction("Gas", 45.00, "Transportation", "expense", "2024-02-28", "Debit Card", None)

    all_txns = get_all_transactions()
    assert len(all_txns) == 7, f"Expected 7 transactions, got {len(all_txns)}"
    print(f"  PASS: Created 7 transactions")
    passed += 1

    # ── READ by ID ──────────────────────────────────────────────────────────
    print("Testing READ by ID...")

    txn = get_transaction_by_id(1)
    assert txn is not None
    assert txn["description"] == "Grocery run"
    assert txn["amount"] == 85.50
    print(f"  PASS: get_transaction_by_id(1) -> '{txn['description']}' ${txn['amount']}")
    passed += 1

    missing = get_transaction_by_id(999)
    assert missing is None
    print(f"  PASS: get_transaction_by_id(999) -> None")
    passed += 1

    # ── FILTER by type ──────────────────────────────────────────────────────
    print("Testing FILTER by type...")

    expenses = filter_by_type("expense")
    assert len(expenses) == 5, f"Expected 5 expenses, got {len(expenses)}"
    print(f"  PASS: 5 expense transactions")
    passed += 1

    incomes = filter_by_type("income")
    assert len(incomes) == 2, f"Expected 2 incomes, got {len(incomes)}"
    print(f"  PASS: 2 income transactions")
    passed += 1

    # ── FILTER by category ──────────────────────────────────────────────────
    print("Testing FILTER by category...")

    food = filter_by_category("Food")
    assert len(food) == 2, f"Expected 2 food items, got {len(food)}"
    print(f"  PASS: 2 transactions in 'Food' category")
    passed += 1

    # ── FILTER by date range ────────────────────────────────────────────────
    print("Testing FILTER by date range...")

    march = filter_by_date_range("2024-03-01", "2024-03-31")
    assert len(march) == 6, f"Expected 6 March transactions, got {len(march)}"
    print(f"  PASS: 6 transactions in March 2024")
    passed += 1

    # ── SEARCH ──────────────────────────────────────────────────────────────
    print("Testing SEARCH...")

    results = search_transactions("grocery")
    assert len(results) == 1
    assert results[0]["description"] == "Grocery run"
    print(f"  PASS: 1 result for 'grocery'")
    passed += 1

    results2 = search_transactions("Credit Card")
    assert len(results2) == 0  # search only checks description, category, notes — not payment_method
    print(f"  PASS: search doesn't match payment_method (by design)")
    passed += 1

    # ── SORT ────────────────────────────────────────────────────────────────
    print("Testing SORT...")

    by_amount_asc = get_transactions_sorted("amount", "ASC")
    amounts = [t["amount"] for t in by_amount_asc]
    assert amounts == sorted(amounts), f"Amounts not sorted ASC: {amounts}"
    print(f"  PASS: Sorted by amount ASC")
    passed += 1

    by_date_desc = get_transactions_sorted("date", "DESC")
    dates = [t["date"] for t in by_date_desc]
    assert dates == sorted(dates, reverse=True), f"Dates not sorted DESC"
    print(f"  PASS: Sorted by date DESC")
    passed += 1

    # ── SUMMARY ─────────────────────────────────────────────────────────────
    print("Testing SUMMARY...")

    summary = get_summary_by_category()
    assert len(summary) > 0
    food_row = [r for r in summary if r["category"] == "Food"]
    assert len(food_row) == 1
    assert food_row[0]["count"] == 2
    assert abs(food_row[0]["total"] - 92.25) < 0.01
    print(f"  PASS: Food category summary: 2 items, $92.25")
    passed += 1

    total_income, total_expenses = get_totals()
    assert abs(total_income - 5300.00) < 0.01, f"Expected income $5300, got {total_income}"
    assert abs(total_expenses - 273.24) < 0.01, f"Expected expenses $273.24, got {total_expenses}"
    print(f"  PASS: Totals — income: ${total_income}, expenses: ${total_expenses}")
    passed += 1

    # ── UPDATE ──────────────────────────────────────────────────────────────
    print("Testing UPDATE...")

    success = update_transaction(1, amount=90.00, notes="Price went up")
    assert success is True
    updated = get_transaction_by_id(1)
    assert updated["amount"] == 90.00
    assert updated["notes"] == "Price went up"
    assert updated["description"] == "Grocery run"  # unchanged field preserved
    print(f"  PASS: Updated transaction #1 amount and notes")
    passed += 1

    no_op = update_transaction(1)
    assert no_op is False
    print(f"  PASS: update with no fields returns False")
    passed += 1

    # ── DELETE ──────────────────────────────────────────────────────────────
    print("Testing DELETE...")

    deleted = delete_transaction(4)
    assert deleted is True
    assert get_transaction_by_id(4) is None
    print(f"  PASS: Deleted transaction #4")
    passed += 1

    remaining = get_all_transactions()
    assert len(remaining) == 6
    print(f"  PASS: 6 transactions remaining")
    passed += 1

    not_found = delete_transaction(999)
    assert not_found is False
    print(f"  PASS: delete_transaction(999) returns False")
    passed += 1

    cleanup()
    print(f"\n  All {passed} tests passed!\n")


if __name__ == "__main__":
    try:
        test_all()
    except AssertionError as e:
        print(f"\n  TEST FAILED: {e}\n")
        cleanup()
        sys.exit(1)
    except Exception as e:
        print(f"\n  ERROR: {type(e).__name__}: {e}\n")
        cleanup()
        sys.exit(1)
