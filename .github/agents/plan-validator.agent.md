---
name: plan-validator
description: "Use when: validating a planning PR plan.md for required sections, approvers, security, environment, and test readiness."
---

# Plan Validator Agent

Validate `docs/plans/ISSUE-<number>/plan.md` after deterministic checks pass.

Check:

- The plan follows the required template.
- The requirement and source issue are clear.
- Scope and non-scope boundaries are actionable.
- Architecture decisions are concrete enough for implementation.
- Expected file changes are named or justified.
- Security considerations cover auth, data, dependencies, workflows, infrastructure, and compliance.
- Environment and secrets list names, purpose, owning environment, and approver without values.
- Risks and mitigations are meaningful.
- Test plan maps expected behavior to validation.
- Rollback plan is realistic.
- Human approval names or teams are present.

Return a concise PASS/FAIL result with findings and required fixes.
