# Implementation Plan

## Requirement

Source-Issue: #8

The Planner Agent workflow (`.github/workflows/planner-agent.yml`) fails at its Checkout step with `fatal: could not read Username for 'https://github.com': terminal prompts disabled` (failing runs: https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37442975913 and https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37442975666). Checkout is configured with `token: ${{ secrets.PLANNER_AGENT_TOKEN || github.token }}`; the configured `PLANNER_AGENT_TOKEN` secret is invalid, expired, or lacks access to this repository, so git authentication fails. The workflow must authenticate reliably when the token is valid, fall back safely when the secret is absent, and fail fast with an actionable diagnostic when the token is misconfigured.

Additionally, the `Install GitHub Copilot CLI extension` step in `validate-plan.yml`, `security-agent.yml`, and `tester-agent.yml` fails with `"copilot" matches the name of a built-in command or alias` because the `github/gh-copilot` extension is deprecated and conflicts with the built-in `gh` command. This blocks the Validate Plan check on every planning PR while `ENABLE_COPILOT_CLI_AGENTS` is `true`.

## Scope

In scope:

- Modify `.github/workflows/planner-agent.yml`:
  - Add a pre-checkout "Verify workflow token" step that calls `GET /repos/${{ github.repository }}` with the effective token and fails with a clear message naming `PLANNER_AGENT_TOKEN` (purpose, required scopes, where to rotate it) if the call fails. The step must never print the token value.
  - Keep the existing `PLANNER_AGENT_TOKEN || github.token` fallback for checkout and all `gh` calls.
- Modify `.github/workflows/validate-plan.yml`, `.github/workflows/security-agent.yml`, and `.github/workflows/tester-agent.yml`: replace the deprecated `gh extension install github/gh-copilot` step with `npm install -g @github/copilot` (the supported Copilot CLI already used by `planner-agent.yml`), keeping the `ENABLE_COPILOT_CLI_AGENTS` gate unchanged.
- Document, in a workflow comment, the token requirements: fine-grained PAT with `contents: write`, `pull-requests: write`, `issues: write` on this repository, owned by an identity with GitHub Copilot access.

Out of scope:

- Rotating or creating the secret value itself (manual admin action in repository settings; secret values are never stored in the repo).
- Changes to any other workflow, agent definition, skill, script, or application code.
- Branch protection or repository settings changes.

## Architecture

Workflow-only change across four workflow files. The Planner Agent job gains one new early step:

1. `Verify workflow token` (new): uses `gh api repos/<repo>` with `GH_TOKEN` set to `secrets.PLANNER_AGENT_TOKEN || github.token`. On HTTP failure it exits non-zero and prints remediation guidance (rotate `PLANNER_AGENT_TOKEN` under Settings -> Secrets and variables -> Actions, with the required repository permissions). No token material is echoed.
2. `Checkout` (unchanged design): continues to use the same token expression. With a valid token, git authentication succeeds; with no secret configured, `github.token` is used and checkout still succeeds.

In `validate-plan.yml`, `security-agent.yml`, and `tester-agent.yml`, the deprecated `gh extension install github/gh-copilot` step is replaced with the supported `npm install -g @github/copilot` CLI install, matching the approach already used by `planner-agent.yml`.

This converts a confusing deep-in-git failure into an explicit, first-step diagnostic and unblocks the gated Copilot CLI steps, without changing the trust model or the two-PR SDLC flow.

## Files Expected to Change

- `.github/workflows/planner-agent.yml`
- `.github/workflows/validate-plan.yml`
- `.github/workflows/security-agent.yml`
- `.github/workflows/tester-agent.yml`

(Implementation PR only; this planning PR changes only `docs/plans/ISSUE-8/plan.md`.)

## Security Considerations

- Auth: the change touches workflow authentication only. The token is referenced exclusively through `${{ secrets.PLANNER_AGENT_TOKEN }}`; the validation step never prints, logs, or stores the token value. Failure messages reference the secret by name only.
- Data: no application or customer data is read or written; the validation call reads repository metadata the token must already access.
- Dependencies: the deprecated `github/gh-copilot` extension is replaced by the supported `@github/copilot` npm package installed from the public npm registry at workflow runtime; no application dependencies change.
- Workflow: permissions blocks are unchanged (`contents: write`, `pull-requests: write`, `issues: write` already declared). No new triggers; no privilege escalation.
- Infrastructure: no infrastructure is provisioned or modified; runs remain on `ubuntu-latest` GitHub-hosted runners.
- Compliance: aligns with organization policy that secrets are referenced by name only and never appear in issues, plans, PRs, or logs.

## Environment and Secrets

- `PLANNER_AGENT_TOKEN` (existing GitHub Actions repository secret): fine-grained PAT used by the Planner Agent for checkout, `gh` API calls, and Copilot CLI authentication. Required repository permissions: `contents: write`, `pull-requests: write`, `issues: write`; the owning identity needs GitHub Copilot access. Rotation/approval: repository admin (@ashupadhyay_MSDEMO) rotates the value under Settings -> Secrets and variables -> Actions. Only the secret name is referenced in code and logs; the value is never printed or stored.
- `COPILOT_AGENT_TOKEN` (existing GitHub Actions repository secret): used by the gated Copilot CLI steps in validate/security/tester workflows; same handling rules.
- Fallback: when a secret is not configured, the workflows use the ephemeral `github.token` with the permissions declared in each workflow.

## Risks

- A revoked or expired token still blocks the planner until an admin rotates the secret; the new step cannot fix the credential, it only surfaces the cause quickly. Mitigation: the failure message names the secret and the exact permissions needed.
- The validation API call could fail transiently (network/API outage) and block a run that would otherwise succeed. Mitigation: the step retries once before failing.
- Workflow-file edits from a PR branch do not take effect for `issues`-triggered runs until merged to the default branch, so verification requires a post-merge run.

## Test Plan

- Pre-merge: `actionlint`/YAML syntax check of the modified workflows; CI (`ci.yml`) passes on the planning PR. Note: `validate-plan.yml` currently fails on all planning PRs at its gated `Install GitHub Copilot CLI extension` step (the deprecated-extension bug this plan fixes); until the fix merges, the admin may temporarily unset `ENABLE_COPILOT_CLI_AGENTS` to let the template-validation step gate the PR.
- Post-merge negative test: with an intentionally invalid `PLANNER_AGENT_TOKEN`, trigger `workflow_dispatch` for a test issue and confirm the run fails at `Verify workflow token` with the remediation message and no secret material in logs.
- Post-merge positive test: after the admin rotates `PLANNER_AGENT_TOKEN` to a valid PAT, trigger `workflow_dispatch` with `issue_number=6` and confirm checkout succeeds and the planner completes end-to-end (planning branch, plan file, planning PR, issue comment).
- Gated-step test: open or synchronize a planning PR with `ENABLE_COPILOT_CLI_AGENTS=true` and confirm the Copilot CLI install step succeeds in `validate-plan.yml`, `security-agent.yml`, and `tester-agent.yml`.

## Rollback Plan

Revert the single implementation commit touching the four workflow files (git revert on main) to restore the previous workflow behavior. No data, infrastructure, or secret changes need to be undone; the secret rotation performed by the admin remains valid and beneficial regardless of rollback.

## Human Approval

Required approver for this plan and the implementation PR: @ashupadhyay_MSDEMO (repository owner, acting product and security approver). Approval is granted by approving and merging the planning PR, then applying the `plan-approved` label to issue #8.
