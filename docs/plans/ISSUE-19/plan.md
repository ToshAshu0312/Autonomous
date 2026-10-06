# Implementation Plan

## Requirement

Source-Issue: #19

The Planner Agent workflow (`.github/workflows/planner-agent.yml`) fails at its final `Create or update planning PR` step with exit code 1 even though the planning PR is actually created (failing run: https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37473054824). The step invokes `gh pr create ... --json url --jq .url`, but `gh pr create` does not support the `--json`/`--jq` output flags (they exist only on `gh pr view`/`gh pr list`), so the GitHub CLI prints usage help and exits non-zero. Every other stage of the autonomous flow (trigger, token verification, checkout, Copilot CLI plan generation, template validation, branch push) succeeded in the same run.

## Scope

In scope:

- `.github/workflows/planner-agent.yml`, `Create or update planning PR` step only: in the create path, replace `pr_url=$(gh pr create ... --json url --jq .url)` with `pr_url=$(gh pr create ...)` capturing the PR URL that `gh pr create` prints to stdout on success.
- Keep the existing-PR path (`gh pr view "$branch" --json url --jq .url`) unchanged; those flags are valid there.
- Keep the issue-comment logic unchanged; it continues to interpolate `$pr_url`.

Out of scope:

- All other workflow steps, triggers, permissions, secrets, agents, prompts, and scripts.
- Application code and requirements documents.

## Architecture

Single-step shell fix inside an existing workflow job; no new components. `gh pr create` prints the canonical PR URL as its only stdout line on success, so command substitution captures it directly; stderr (progress text) is unaffected. The idempotent branch logic is preserved: if a PR for `planning/issue-<n>` already exists the step reads its URL via `gh pr view --json url`, otherwise it creates the PR and captures stdout. Failure behavior improves: a genuine creation failure now surfaces as a non-zero exit with gh's error, instead of a false failure after successful creation.

## Files Expected to Change

- `.github/workflows/planner-agent.yml`

(Implementation PR only; this planning PR changes only `docs/plans/ISSUE-19/plan.md`.)

## Security Considerations

- Auth: no authentication changes; the step keeps using the job-level `GH_TOKEN` (`PLANNER_AGENT_TOKEN` fallback `github.token`). No token material is printed.
- Data: only the public PR URL is captured and echoed into an issue comment, same as the intended current behavior.
- Dependencies: no dependency changes; uses the preinstalled `gh` CLI.
- Workflow: no trigger, permission, or privilege changes; a two-flag removal in one shell command.
- Infrastructure: none; GitHub-hosted `ubuntu-latest` runners only.
- Compliance: no secrets in code, issues, plans, PRs, or logs; aligns with organization secret-handling policy.

## Environment and Secrets

- No new or changed secrets or variables. Existing `PLANNER_AGENT_TOKEN` and `COPILOT_GITHUB_TOKEN` GitHub Actions repository secrets continue to be referenced by name only; values are never printed or stored. `ENABLE_COPILOT_CLI_AGENTS` remains `true`.

## Risks

- If a future gh CLI version changes `gh pr create` stdout format, URL capture could degrade; mitigation: the URL is also discoverable via the unchanged `gh pr view` path on re-runs.
- Workflow edits take effect only after merge to the default branch, so verification requires a post-merge planner run.

## Test Plan

- Pre-merge: YAML syntax validation of the workflow; `bash -n`-equivalent review of the modified shell block; CI (`ci.yml`) passes on the implementation PR.
- Post-merge end-to-end: create a template requirement issue (auto `needs-plan`) and confirm the planner run completes fully green, the planning PR exists, and the issue comment contains the correct PR URL.
- Idempotency: re-dispatch `workflow_dispatch` for the same issue and confirm the existing-PR path returns the same URL without error.

## Rollback Plan

Revert the single implementation commit touching `.github/workflows/planner-agent.yml` (git revert on main). No data, secret, or infrastructure changes are involved; rollback restores the previous (buggy) step verbatim.

## Human Approval

Required approver for this plan and the implementation PR: @ashupadhyay_MSDEMO (repository owner, acting product and security approver). Approval is granted by approving and merging this planning PR, then applying the `plan-approved` label to issue #19.
