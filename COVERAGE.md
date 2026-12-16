# Coverage and behavior-break evidence

## How to reproduce

From the Assignment3 folder, install `requirements.txt` and run:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=. --cov-branch --cov-report=term-missing --cov-report=xml:coverage.xml
```

This uses pytest-cov to generate a terminal coverage report and `coverage.xml`.
The validation run on Python 3.15.2 reported **100% statement coverage** and
**88/90 branch outcomes (97.8%; 99% combined coverage)** across the project.
Every pricing and legacy-pricing module had 100% statement and branch coverage.
The expense tracker had 122/122 statements and 32/34 branch outcomes covered.
The XML report is generated during validation rather than checked in.

## Coverage rationale

| Component | Statement coverage | Branch outcomes | Remaining gap rationale |
|---|---:|---:|---|
| `expense_tracker.py` | 122/122 (100%) | 32/34 (94.1%) | Two defensive/control-flow edges described below |
| Pricing and legacy pricing modules | 112/112 (100%) | 56/56 (100%) | None |

The remaining expense-tracker edges are the `connection is None` cleanup path
when SQLite connection setup fails before a connection exists, and the final
dispatch fall-through after the parser's recognized commands. The first is a
resource-cleanup safeguard; the latter cannot be selected through the required
argparse subcommand choices. Tests prioritize user-reachable CRUD, persistence,
rollback, validation failures, CLI output/status, pricing tier boundaries,
rounding, and legacy discount combinations.

## Deliberate business-rule break

The tier rule requires exactly 10 units to receive no discount. During
validation, the zero-shot implementation's upper-bound condition was
temporarily changed from `units <= 10` to `units < 10`.

- **Mutated run:** `pytest -q` failed as expected: 1 failed, 99 passed. At 10
  units the broken implementation returned `18.00` instead of `20.00`.
- **Restored run:** the immediate `pytest -q` run passed: 100 passed. The final
  run after adding the strict ISO-date edge case passed: 101 passed, with the
  coverage results above.

The mutation failed the 10-unit acceptance case as intended, and the restored
rule passed the full suite.
