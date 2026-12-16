## Summary

- Ported the Assignment 1 expense tracker and Assignment 2 pricing examples
  into this project.
- Added SQLite-backed expense persistence and unit/integration tests, including
  persistence across separate CLI processes.
- Added coverage reporting, a recorded business-rule mutation, and user-facing
  documentation.

## Validation

- `python -m pytest -q`: 101 passed.
- `python -m pytest --cov=. --cov-branch --cov-report=term-missing`: 100%
  statement coverage; 88/90 branch outcomes (97.8%); 99% combined coverage
  (measured on Python 3.15.2).
- The deliberate 10-unit pricing-tier mutation failed as expected (1 failed,
  99 passed), returning 18.00 instead of 20.00; restoring the boundary rule
  returned the suite to green. See `COVERAGE.md`.
- The documented Windows quickstart and expense CLI workflow were run locally.

## Reviewer notes and limitations

- SQLite uses Python's standard library; no container or external database is
  required.
- Existing JSON expense files are not automatically migrated.
- No HTTP API is exposed, so no endpoint specification is applicable.
- **Peer README walkthrough:** pending until another participant completes
  `README_PEER_REVIEW.md`. Do not claim peer verification until recorded there.

## Generated-description corrections

This description was reviewed against observed project behavior and test
output. It intentionally reports measured statement/branch coverage separately,
distinguishes local verification from peer verification, and avoids claiming
that an API specification or JSON migration exists.

## Checklist

- [ ] Peer walkthrough completed and recorded in `README_PEER_REVIEW.md`.
- [ ] CI/tests pass on the pushed branch.
- [ ] Final description reflects any peer feedback and CI results.
