---
name: test-design
description: "Use when: mapping plan acceptance criteria and implementation changes to automated and manual tests."
---

# Test Design Skill

For every planned behavior, identify:

- Unit tests for local logic.
- Integration tests for boundaries and dependencies.
- Regression tests for changed behavior.
- Manual validation only when automation is impractical, with justification.
- Negative/error-path tests for risky behavior.

The tester agent should fail when important behavior has neither automated coverage nor a documented manual validation reason.
