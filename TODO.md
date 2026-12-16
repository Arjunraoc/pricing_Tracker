Focus
Generating tests that assert behaviour rather than mirror implementation, and producing documentation a stranger can actually follow.

Task
Take the codebase you have built across HA-1 and HA-2 and bring it to a defined quality bar. Generate a full unit and integration test suite with Copilot, then strengthen it so it genuinely protects the code. Produce the complete documentation set — inline documentation comments, a README with a verified quickstart, and an API specification if your project exposes endpoints. Raise a pull request on your personal repository with a Copilot-generated description that you have reviewed and corrected.

Requirements
Coverage report generated and the highest-risk uncovered branches closed. You must deliberately break one business rule, run the suite, prove it fails, then restore the rule — evidence of both runs required. Integration tests must run against an embedded database or a local PostgreSQL instance; no container runtime is used. README quickstart must be followed start to finish by another participant, and every gap they hit must be fixed. Pull request must be raised on your own personal repository.

Expected Outcome
A test suite that demonstrably fails when the product breaks and passes when it is restored. A coverage report with the gap-closure rationale documented. A complete documentation set including a peer-verified README. A reviewable pull request with a corrected description, showing which generated claims you had to fix.