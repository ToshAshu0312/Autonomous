# GitHub Agentic SDLC Instructions

This repository uses a two-PR autonomous SDLC:

1. A planning PR creates or updates `docs/plans/ISSUE-<number>/plan.md`.
2. The planning PR must pass `validate-plan.yml` and required human approvals.
3. After the planning PR is merged, the source issue may be labeled `plan-approved`.
4. The implementation agent may then create one implementation PR that follows the merged plan.

Agents must follow these rules:

- Do not write implementation code during planning.
- Do not implement anything that is outside the approved `plan.md` scope.
- If implementation reveals a design gap, stop and request a plan amendment PR.
- Never request, print, or store secret values in issues, PRs, plans, logs, or prompts.
- Reference secrets only by expected secret name, purpose, environment, and approver.
- Keep changes minimal, reviewable, and tied to the source issue.
- Preserve the separation between planning PRs and implementation PRs.

Required `plan.md` headings, in order:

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

The implementation PR must include:

```md
Source-Issue: #<number>
Plan: docs/plans/ISSUE-<number>/plan.md
```
