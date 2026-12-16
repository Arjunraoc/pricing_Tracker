"""SQLite-backed personal expense tracking CLI."""

import argparse
import sqlite3
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable, Iterator, Optional


class StoreError(Exception):
    """Raised when expense data cannot be read from or written to SQLite."""


@dataclass(frozen=True)
class Expense:
    """One validated expense record."""

    id: str
    description: str
    amount: str
    category: str
    spent_on: str


class ExpenseStore:
    """Persist expenses in a local SQLite database."""

    def __init__(self, path: Path):
        self.path = Path(path)

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection: Optional[sqlite3.Connection] = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(self.path)
            connection.row_factory = sqlite3.Row
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id TEXT PRIMARY KEY,
                    description TEXT NOT NULL,
                    amount TEXT NOT NULL,
                    category TEXT NOT NULL,
                    spent_on TEXT NOT NULL
                )
                """
            )
            yield connection
            connection.commit()
        except (OSError, sqlite3.Error) as exc:
            if connection is not None:
                connection.rollback()
            raise StoreError(f"Could not access {self.path}: {exc}") from exc
        finally:
            if connection is not None:
                connection.close()

    def load(self) -> list[Expense]:
        """Return all expenses, ordered by insertion order."""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT id, description, amount, category, spent_on
                FROM expenses ORDER BY rowid
                """
            ).fetchall()
        return [Expense(**dict(row)) for row in rows]

    def save(self, expenses: Iterable[Expense]) -> None:
        """Replace all stored expenses atomically."""
        values = [
            (item.id, item.description, item.amount, item.category, item.spent_on)
            for item in expenses
        ]
        with self._connection() as connection:
            connection.execute("DELETE FROM expenses")
            connection.executemany(
                """
                INSERT INTO expenses (id, description, amount, category, spent_on)
                VALUES (?, ?, ?, ?, ?)
                """,
                values,
            )


def validate_amount(value: str) -> Decimal:
    """Parse a positive, finite expense amount."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("Amount must be a valid number.") from exc
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return amount


def validate_date(value: str) -> str:
    """Validate an ISO-8601 calendar date and return it unchanged."""
    try:
        parsed_date = date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Date must use YYYY-MM-DD format.") from exc
    if parsed_date.isoformat() != value:
        raise ValueError("Date must use YYYY-MM-DD format.")
    return value


def add_expense(
    store: ExpenseStore,
    description: str,
    amount: str,
    category: str,
    spent_on: str,
) -> Expense:
    """Validate and persist one expense."""
    if not description.strip():
        raise ValueError("Description cannot be empty.")
    if not category.strip():
        raise ValueError("Category cannot be empty.")

    decimal_amount = validate_amount(amount)
    validate_date(spent_on)
    expense = Expense(
        id=uuid.uuid4().hex[:8],
        description=description.strip(),
        amount=format(decimal_amount, "f"),
        category=category.strip(),
        spent_on=spent_on,
    )
    expenses = store.load()
    expenses.append(expense)
    store.save(expenses)
    return expense


def list_expenses(store: ExpenseStore) -> list[Expense]:
    """Return all persisted expenses."""
    return store.load()


def delete_expense(store: ExpenseStore, expense_id: str) -> bool:
    """Delete an expense by identifier and report whether it existed."""
    expenses = store.load()
    remaining = [expense for expense in expenses if expense.id != expense_id]
    if len(remaining) == len(expenses):
        return False
    store.save(remaining)
    return True


def summarize(expenses: Iterable[Expense]) -> dict[str, Decimal]:
    """Return exact decimal totals grouped by category."""
    totals: dict[str, Decimal] = {}
    for expense in expenses:
        totals[expense.category] = (
            totals.get(expense.category, Decimal("0")) + Decimal(expense.amount)
        )
    return totals


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line interface parser."""
    parser = argparse.ArgumentParser(description="Track personal expenses.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add an expense.")
    add_parser.add_argument("description")
    add_parser.add_argument("amount")
    add_parser.add_argument("--category", default="General")
    add_parser.add_argument("--date", dest="spent_on", default=date.today().isoformat())

    subparsers.add_parser("list", help="List all expenses.")

    delete_parser = subparsers.add_parser("delete", help="Delete an expense by ID.")
    delete_parser.add_argument("expense_id")

    subparsers.add_parser("summary", help="Show totals by category.")
    return parser


def main(
    argv: Optional[list[str]] = None,
    database_path: Path = Path("expenses.db"),
) -> int:
    """Run one CLI command, using an injectable database path for tests."""
    args = build_parser().parse_args(argv)
    store = ExpenseStore(database_path)

    try:
        if args.command == "add":
            expense = add_expense(
                store, args.description, args.amount, args.category, args.spent_on
            )
            print(f"Added {expense.id}: {expense.description} ({expense.amount})")
        elif args.command == "list":
            expenses = list_expenses(store)
            if not expenses:
                print("No expenses found.")
            for expense in expenses:
                print(
                    f"{expense.id} | {expense.spent_on} | {expense.category} | "
                    f"{expense.description} | {expense.amount}"
                )
        elif args.command == "delete":
            if delete_expense(store, args.expense_id):
                print(f"Deleted expense {args.expense_id}.")
            else:
                print(f"Expense {args.expense_id} not found.")
                return 1
        elif args.command == "summary":
            for category, total in sorted(summarize(list_expenses(store)).items()):
                print(f"{category}: {total}")
    except (StoreError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
