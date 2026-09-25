---
description: "Create or update the planning PR plan.md for a source issue without writing implementation code."
---

# Planning Prompt

Given a source issue and linked requirement document, create or update only:

```text
docs/plans/ISSUE-<number>/plan.md
```

Do not write implementation code. Do not edit product files.

The plan must use this exact template and heading order:

```md
# Implementation Plan

## Requirement

## Scope

## Architecture

## Files Expected to Change

## Security Considerations

## Environment and Secrets

## Risks

## Test Plan

## Rollback Plan

## Human Approval
```

Planning rules:

- `## Requirement` must include the source issue and requirement document link.
- `## Scope` must include in-scope and out-of-scope items.
- `## Architecture` must describe the intended design, even for documentation-only changes.
- `## Files Expected to Change` must name expected paths or explain why none are expected.
- `## Security Considerations` must address auth, data, dependencies, workflows, infrastructure, and compliance.
- `## Environment and Secrets` must list secret names, purpose, environment, and approver only. Never include secret values.
- `## Test Plan` must map acceptance criteria to validation.
- `## Human Approval` must list approver names or teams.

If information is missing, include explicit questions and mark the relevant section as not ready.
