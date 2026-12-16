# Prompts and implementation decisions

This file records the prompts and review decisions for the Assignment3 work.

## Implementation prompts

1. **User request:** “Verify the Task and requirements from TODO and implement
   them considering the Focus and validate the expected outcome once the
   implementation is done. add requirements.txt for the required packages and
   add Promts.md also.”
   - **Action:** Read `TODO.md`, checked the available prior assignment folders,
     and found Assignment3 initially contained only the task file.
   - **Decision:** Asked which prior codebases to carry forward instead of
     inventing an application.

2. **Clarification:** “Both projects”; implement in Assignment3; “do it in
   local.”
   - **Action:** Inspected both projects and found an expense CLI with JSON
     persistence and separate pricing functions, with no database or HTTP API.
   - **Decision:** Asked whether to add SQLite persistence because the task
     explicitly requires embedded-database integration tests.

3. **Clarification:** “Add SQLite persistence.”
   - **Implementation prompt:** “Add a SQLite-backed store to the expense
     tracker, preserve its public CRUD and CLI behavior, use parameterized SQL
     and transactions, and exercise persistence through separate CLI
     processes.”
   - **Review:** Kept SQLite in the standard library, added rollback coverage,
     and documented that the former JSON file is not auto-migrated.

4. **Test prompt:** “Test externally observable business behavior, including
   expense validation and persistence, every quantity-discount boundary,
   currency rounding, legacy discount combinations, and invalid input.”
   - **Review:** Shared parametrized acceptance cases across all three pricing
     implementations. Added tests for the free-coupon validation edge case and
     database transaction rollback.

5. **Documentation prompt:** “Write a stranger-friendly README with Windows
   quickstart commands, actual CLI examples, database location, tests, and
   limitations; record coverage and the mutation-test result.”
   - **Review:** Quickstart commands were run locally. A peer walkthrough is
     still needed; the documentation does not claim otherwise.

## Corrections and limitations

- No API endpoint or database behavior existed in the two supplied codebases.
  SQLite persistence was added only after the user approved that behavior
  change; pricing remains independent.
- “Full test coverage” is not claimed. `COVERAGE.md` reports measured line and
  branch coverage and explains any remaining branches.
- The Assignment3 source folder has no Git metadata. The project was published
  to the personal repository `Arjunraoc/pricing_Tracker`; PR #1, "Add
  Assignment3 tests and documentation," was merged into `main` as merge commit
  `9625b37`.
- PR #1 was merged without a description. Its description was updated after the
  merge with the fact-checked summary, measured validation, limitations, and
  pending peer-walkthrough status. No independent review or CI check runs were
  recorded on the PR.
- `README_PEER_REVIEW.md` is pending. Local quickstart execution is not peer
  verification; another participant must record their run and any corrections
  before that requirement can be claimed as complete.
