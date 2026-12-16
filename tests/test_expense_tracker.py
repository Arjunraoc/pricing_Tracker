"""Unit and SQLite-backed integration tests for the expense tracker."""

from contextlib import closing
import runpy
import sqlite3
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

from expense_tracker import (
    Expense,
    ExpenseStore,
    StoreError,
    add_expense,
    delete_expense,
    main,
    summarize,
    validate_amount,
    validate_date,
)


@pytest.fixture
def store(tmp_path: Path) -> ExpenseStore:
    """Provide an isolated SQLite store for a test."""
    return ExpenseStore(tmp_path / "expenses.db")


def test_add_load_and_reopen_round_trip(store: ExpenseStore) -> None:
    expense = add_expense(store, " Train ticket ", "12.50", " Travel ", "2026-12-16")

    assert expense.description == "Train ticket"
    assert expense.category == "Travel"
    assert store.load() == [expense]
    assert ExpenseStore(store.path).load() == [expense]


@pytest.mark.parametrize("value", ("0", "-1", "NaN", "Infinity", "not-a-number"))
def test_validate_amount_rejects_non_positive_or_non_finite_values(value: str) -> None:
    with pytest.raises(ValueError):
        validate_amount(value)


@pytest.mark.parametrize("value", ("16-12-2026", "2026-02-30", "20261216", ""))
def test_validate_date_rejects_invalid_dates(value: str) -> None:
    with pytest.raises(ValueError):
        validate_date(value)


@pytest.mark.parametrize(
    ("description", "amount", "category", "spent_on", "message"),
    (
        (" ", "1", "General", "2026-12-16", "Description"),
        ("Lunch", "1", " ", "2026-12-16", "Category"),
        ("Lunch", "-1", "Food", "2026-12-16", "greater than zero"),
        ("Lunch", "1", "Food", "bad-date", "YYYY-MM-DD"),
    ),
)
def test_add_expense_rejects_invalid_fields(
    store: ExpenseStore,
    description: str,
    amount: str,
    category: str,
    spent_on: str,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        add_expense(store, description, amount, category, spent_on)
    assert store.load() == []


def test_delete_existing_and_missing_expense(store: ExpenseStore) -> None:
    expense = add_expense(store, "Book", "20", "Learning", "2026-12-16")

    assert delete_expense(store, expense.id) is True
    assert store.load() == []
    assert delete_expense(store, "missing") is False


def test_summary_uses_exact_category_totals(store: ExpenseStore) -> None:
    add_expense(store, "Coffee", "3.25", "Food", "2026-12-16")
    add_expense(store, "Lunch", "12.75", "Food", "2026-12-16")
    add_expense(store, "Bus", "2.50", "Travel", "2026-12-16")

    totals = summarize(store.load())

    assert totals == {"Food": Decimal("16.00"), "Travel": Decimal("2.50")}


def test_save_replaces_data_atomically(store: ExpenseStore) -> None:
    first = Expense("first", "Coffee", "3.25", "Food", "2026-12-16")
    second = Expense("second", "Bus", "2.50", "Travel", "2026-12-16")
    store.save([first])

    store.save([second])

    assert store.load() == [second]


def test_save_rolls_back_when_a_record_conflicts(store: ExpenseStore) -> None:
    original = Expense("same-id", "Coffee", "3.25", "Food", "2026-12-16")
    conflict = Expense("same-id", "Bus", "2.50", "Travel", "2026-12-16")
    store.save([original])

    with pytest.raises(StoreError):
        store.save([conflict, conflict])

    assert store.load() == [original]


def test_invalid_database_file_reports_store_error(tmp_path: Path) -> None:
    database = tmp_path / "invalid.db"
    database.write_text("not a SQLite database", encoding="utf-8")

    with pytest.raises(StoreError, match="Could not access"):
        ExpenseStore(database).load()


def test_cli_commands_persist_and_read_from_embedded_database(
    tmp_path: Path,
) -> None:
    """Exercise the CLI in separate processes against one SQLite database."""
    database = tmp_path / "expenses.db"
    script = Path(__file__).resolve().parents[1] / "expense_tracker.py"

    added = subprocess.run(
        [
            sys.executable,
            str(script),
            "add",
            "Train ticket",
            "12.50",
            "--category",
            "Travel",
            "--date",
            "2026-12-16",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    listed = subprocess.run(
        [sys.executable, str(script), "list"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert added.returncode == 0
    assert added.stdout.startswith("Added ")
    assert listed.returncode == 0
    assert "Travel | Train ticket | 12.50" in listed.stdout
    with closing(sqlite3.connect(database)) as connection:
        rows = connection.execute(
            "SELECT description, amount, category FROM expenses"
        ).fetchall()
    assert rows == [("Train ticket", "12.50", "Travel")]


def test_cli_empty_list_and_missing_delete_report_expected_status(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "expenses.db"

    assert main(["list"], database) == 0
    assert "No expenses found." in capsys.readouterr().out
    assert main(["summary"], database) == 0
    assert capsys.readouterr().out == ""
    assert main(["delete", "missing"], database) == 1
    assert "not found" in capsys.readouterr().out


def test_cli_reports_validation_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    result = main(
        ["add", "Lunch", "-1", "--date", "2026-12-16"],
        tmp_path / "expenses.db",
    )

    assert result == 1
    assert "greater than zero" in capsys.readouterr().out


def test_cli_add_list_summary_and_delete(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "expenses.db"

    assert main(
        ["add", "Bus", "2.50", "--category", "Travel", "--date", "2026-12-16"],
        database,
    ) == 0
    added_output = capsys.readouterr().out
    expense_id = added_output.split()[1].rstrip(":")

    assert main(["list"], database) == 0
    assert "Travel | Bus | 2.50" in capsys.readouterr().out
    assert main(["summary"], database) == 0
    assert capsys.readouterr().out.strip() == "Travel: 2.50"
    assert main(["delete", expense_id], database) == 0
    assert capsys.readouterr().out.strip() == f"Deleted expense {expense_id}."


def test_store_reports_uncreatable_database_parent(tmp_path: Path) -> None:
    not_a_directory = tmp_path / "a-file"
    not_a_directory.write_text("block parent creation", encoding="utf-8")

    with pytest.raises(StoreError, match="Could not access"):
        ExpenseStore(not_a_directory / "expenses.db").load()


def test_cli_reports_store_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    database = tmp_path / "invalid.db"
    database.write_text("not a SQLite database", encoding="utf-8")

    assert main(["list"], database) == 1
    assert "Could not access" in capsys.readouterr().out


def test_module_entrypoint_exits_with_cli_status(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    script = Path(__file__).resolve().parents[1] / "expense_tracker.py"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(script), "list"])

    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(script), run_name="__main__")

    assert error.value.code == 0
    assert "No expenses found." in capsys.readouterr().out
