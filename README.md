# Assignment 3: Tested Expense and Pricing Tools

This local project carries forward the expense tracker from Assignment 1 and
the pricing implementations and legacy refactor from Assignment 2. The CLI
stores expenses in an embedded SQLite database; the pricing modules are
independent Python APIs.

## Requirements

- Python 3.10 or newer
- Dependencies in `requirements.txt` (`pytest` and `pytest-cov`)

## Quickstart (PowerShell)

Run these commands from the Assignment3 folder:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest --cov=. --cov-branch --cov-report=term-missing --cov-report=xml:coverage.xml
```

The test suite includes unit tests and an integration test that starts the CLI
in separate processes and verifies records persisted in the local SQLite file.
No container runtime or external database is used.

## Use the expense tracker

```powershell
.\.venv\Scripts\python.exe expense_tracker.py --help
.\.venv\Scripts\python.exe expense_tracker.py add "Train ticket" 12.50 --category Travel --date 2026-12-16
.\.venv\Scripts\python.exe expense_tracker.py list
.\.venv\Scripts\python.exe expense_tracker.py summary
.\.venv\Scripts\python.exe expense_tracker.py delete EXPENSE_ID
```

The CLI creates `expenses.db` in the current working directory. Amounts are
stored as decimal strings to avoid binary floating-point currency errors. The
old JSON file is not migrated automatically; back up any existing
`expenses.json` before switching to this SQLite-backed version.

## Pricing modules

Each implementation exposes the same API:

```python
calculate_tiered_price(units: int, unit_price: Decimal | str | int) -> Decimal
```

See `pricing_zero_shot.py`, `pricing_few_shot.py`, and
`pricing_chain_of_thought.py`. All apply a discount to the full order:

| Units | Discount |
|---:|---:|
| 0-10 | 0% |
| 11-50 | 10% |
| 51-100 | 20% |
| 101+ | 30% |

`legacy_pricing.py` is the characterized baseline. The typed refactor is in
`legacy_pricing_refactored.py`; invalid subtotals are rejected before the
`FREE` coupon is applied.

## Documentation and verification scope

This project exposes a command-line interface and importable Python functions,
not HTTP endpoints, so an endpoint API specification does not apply. See
`COVERAGE.md` for measured coverage, uncovered-branch rationale, and the
intentional-break test evidence. `Promts.md` records the implementation prompts
and decisions.

The quickstart and CLI workflow were executed locally. A peer walkthrough is
still required; record the participant, date, exact commands followed, and any
gaps found in `README_PEER_REVIEW.md` before describing this README as
peer-verified.

## Personal GitHub pull request

Use the existing personal repository's clone (rather than initializing an
unrelated Git history in this folder). Copy the Assignment3 project files into
the repository root, excluding `.git`, `.venv`, and generated coverage/cache
files. Run these commands from that clone's root, replacing `<base-branch>`
with the actual default branch. Install and authenticate the GitHub CLI
(`gh auth login`) if it is not already available.

```powershell
git remote -v
git fetch origin
git switch <base-branch>
git pull --ff-only origin <base-branch>
git switch -c assignment3/quality-bar
git add -A
git diff --cached --check
git diff --cached --stat
git commit -m "Add tested Assignment3 quality bar"
git push -u origin assignment3/quality-bar
gh pr create --base <base-branch> --head assignment3/quality-bar --title "Add Assignment3 tests and documentation" --body-file .github/PULL_REQUEST_TEMPLATE.md
```

Review the staged diff and PR body before pushing or submitting. The PR
template states measured results and the peer-review status accurately; update
it with the real verification record before claiming that requirement is
complete. If the project directory is not the repository root, place the
template at the `.github/PULL_REQUEST_TEMPLATE.md` path specified above.
