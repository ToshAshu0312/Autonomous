# Implementation Plan

## Requirement

Source-Issue: #19

The Planner Agent workflow (`.github/workflows/planner-agent.yml`) fails at its final `Create or update planning PR` step with exit code 1 even though the planning PR is actually created (failing run: https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37473054824). The step invokes `gh pr create ... --json url --jq .url`, but `gh pr create` does not support the `--json`/`--jq` output flags (they exist only on `gh pr view`/`gh pr list`), so the GitHub CLI prints usage help and exits non-zero. Every other stage of the autonomous flow (trigger, token verification, checkout, Copilot CLI plan generation, template validation, branch push) succeeded in the same run.

Amendment: every pull request event also spawns workflow runs that immediately self-skip (Security Agent and Tester Agent skip `planning/*` head branches; Validate Approved Plan File skips planning PRs), cluttering the Actions history with skipped runs. Because `on.pull_request.branches` filters only the base branch, head-branch filtering must instead use path filters: planning PRs change only `docs/plans/**`, so `paths-ignore: ['docs/plans/**']` prevents these workflows from spawning at all for plan-only PRs while still triggering for implementation PRs.

## Scope

In scope:

- `.github/workflows/planner-agent.yml`, `Create or update planning PR` step only: in the create path, replace `pr_url=$(gh pr create ... --json url --jq .url)` with `pr_url=$(gh pr create ...)` capturing the PR URL that `gh pr create` prints to stdout on success.
- Keep the existing-PR path (`gh pr view "$branch" --json url --jq .url`) unchanged; those flags are valid there.
- Keep the issue-comment logic unchanged; it continues to interpolate `$pr_url`.
- Amendment — skipped-run noise reduction: add `paths-ignore: ['docs/plans/**']` to the `pull_request` triggers of `.github/workflows/security-agent.yml`, `.github/workflows/tester-agent.yml`, and `.github/workflows/validate-approved-plan-file.yml`, keeping their existing job-level `if` guards as defense in depth.

Out of scope:

- All other workflow steps, triggers, permissions, secrets, agents, prompts, and scripts.
- Application code and requirements documents.

## Architecture

Workflow-only changes; no new components. (1) `gh pr create` prints the canonical PR URL as its only stdout line on success, so command substitution captures it directly; the idempotent branch logic and `gh pr view` fallback are preserved. (2) Path filters on `pull_request` triggers stop workflows from spawning when all changed files fall under `docs/plans/**` (planning PRs), eliminating skipped-run noise; implementation PRs touch files outside that path and continue to trigger the security, tester, and approved-plan gates normally. Job-level `if` guards remain so behavior is unchanged even for mixed-path PRs.

## Files Expected to Change

- `.github/workflows/planner-agent.yml`
- `.github/workflows/security-agent.yml`
- `.github/workflows/tester-agent.yml`
- `.github/workflows/validate-approved-plan-file.yml`

(Implementation PR only; this planning PR changes only `docs/plans/ISSUE-19/plan.md`.)

## Security Considerations

- Auth: no authentication changes; the step keeps using the job-level `GH_TOKEN` (`PLANNER_AGENT_TOKEN` fallback `github.token`). No token material is printed.
- Data: only the public PR URL is captured and echoed into an issue comment, same as the intended current behavior.
- Dependencies: no dependency changes; uses the preinstalled `gh` CLI.
- Workflow: no permission or privilege changes. The amendment narrows when three gate workflows spawn (path filters), with job-level `if` guards retained; required-check behavior on implementation PRs is unchanged because they modify files outside `docs/plans/**`.
- Infrastructure: none; GitHub-hosted `ubuntu-latest` runners only.
- Compliance: no secrets in code, issues, plans, PRs, or logs; aligns with organization secret-handling policy.

## Environment and Secrets

- No new or changed secrets or variables. Existing `PLANNER_AGENT_TOKEN` and `COPILOT_GITHUB_TOKEN` GitHub Actions repository secrets continue to be referenced by name only; values are never printed or stored. `ENABLE_COPILOT_CLI_AGENTS` remains `true`.

## Risks

- If a future gh CLI version changes `gh pr create` stdout format, URL capture could degrade; mitigation: the URL is also discoverable via the unchanged `gh pr view` path on re-runs.
- A hypothetical PR mixing `docs/plans/**` and code changes would still trigger the gate workflows (paths-ignore only suppresses all-match PRs), so no gate can be bypassed; `validate-plan.yml` separately rejects planning PRs containing non-plan files.
- If Security Agent / Tester Agent are configured as required status checks on `main`, plan-only PRs would stall waiting for checks that never spawn; mitigation: they are not currently required checks (branch protection requires reviews only), and if made required later, use `paths`-aware required checks or restore job-level skips.
- Workflow edits take effect only after merge to the default branch, so verification requires a post-merge planner run.

## Test Plan

- Pre-merge: YAML syntax validation of the workflows; CI (`ci.yml`) passes on the implementation PR.
- Post-merge end-to-end: create a template requirement issue (auto `needs-plan`) and confirm the planner run completes fully green, the planning PR exists, the issue comment contains the correct PR URL, and the planning PR spawns no skipped Security Agent / Tester Agent / Validate Approved Plan File runs.
- Gate regression: open an implementation PR (code paths) and confirm Security Agent, Tester Agent, and Validate Approved Plan File all still trigger and pass.
- Idempotency: re-dispatch `workflow_dispatch` for the same issue and confirm the existing-PR path returns the same URL without error.

## Rollback Plan

Revert the single implementation commit touching the four workflow files (git revert on main). No data, secret, or infrastructure changes are involved; rollback restores the previous behavior verbatim.

## Human Approval

Required approver for this plan and the implementation PR: @ashupadhyay_MSDEMO (repository owner, acting product and security approver). Approval is granted by approving and merging this planning PR, then applying the `plan-approved` label to issue #19.
