# Implementation Plan

## Requirement

Source-Issue: #12

Two defects block the autonomous planner flow (failing run: https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37465222745):

1. The Planner Agent Copilot CLI step fails with `error: Invalid command format.` The prompt assembled by `.github/scripts/build_planner_prompt.py` begins with the planner agent file (`.github/agents/planner.agent.md`), whose first characters are YAML frontmatter dashes (`---`). The Copilot CLI argument parser rejects any `--prompt` value that starts with a dash (reproduced locally: `copilot -s --prompt "--- test"` fails with the identical error).

2. Each requirement issue created from the template triggers two identical Planner Agent runs, because `planner-agent.yml` subscribes to `issues: [opened, labeled]` and the template applies the `needs-plan` label at creation time, so GitHub emits both an `opened` and a `labeled` event.

3. Amendment (post-implementation finding, run https://github.com/msft-shared-org-owner-demo/autonomous/actions/runs/37470520875): the Copilot CLI rejects both classic PATs and org-owned fine-grained PATs for Copilot authentication. It requires a user-owned fine-grained PAT with the `Copilot Requests` account permission, supplied via the `COPILOT_GITHUB_TOKEN` environment variable, while repository git/API operations continue to use the org-scoped `PLANNER_AGENT_TOKEN`.

## Scope

In scope:

- `.github/scripts/build_planner_prompt.py`: prepend a fixed heading line (`# Planner Agent Request`) to the assembled prompt so its first character is never a dash, regardless of agent/prompt file content.
- `.github/workflows/planner-agent.yml`:
  - Change the `issues` trigger from `types: [opened, labeled]` to `types: [labeled]`; the `labeled` event also fires for labels applied at issue creation, so template-created issues trigger exactly once and manual labeling still works. `workflow_dispatch` is unchanged.
  - Add a `concurrency` group keyed on the resolved issue number to deduplicate overlapping runs defensively.
  - Amendment: add `COPILOT_GITHUB_TOKEN: ${{ secrets.COPILOT_GITHUB_TOKEN }}` to the env of the `Run planner agent through Copilot CLI` step so Copilot authenticates with the user-owned Copilot-Requests token while `GH_TOKEN`/`GITHUB_TOKEN` remain the org repo token.

Out of scope:

- Agent definition files, prompt template content, permissions blocks, secrets, and all other workflows.
- Application code and requirements documents.

## Architecture

Script-plus-workflow change, no new components. The prompt builder gains one constant heading line at the top of its output (`build_prompt` return value), eliminating the dash-prefixed-argument class of CLI failures at the source. The planner workflow becomes single-fire per labeling action: the `labeled` event covers both template-created issues (label at creation) and retro-labeled issues; a `concurrency` block (`planner-<issue number>`, `cancel-in-progress: false`) prevents duplicate concurrent runs for the same issue from any residual event overlap.

## Files Expected to Change

- `.github/scripts/build_planner_prompt.py`
- `.github/workflows/planner-agent.yml`

(Implementation PR only; this planning PR changes only `docs/plans/ISSUE-12/plan.md`.)

## Security Considerations

- Auth: amendment adds a second credential path — `COPILOT_GITHUB_TOKEN` (user-owned fine-grained PAT, sole permission `Copilot Requests`, no repository access) is used only by the Copilot CLI; the issue #8 token verification step and `PLANNER_AGENT_TOKEN` usage are untouched. Both secrets are referenced by name only and never printed.
- Data: the prompt content is unchanged except for one added heading line; no new data is read, stored, or transmitted.
- Dependencies: no dependency changes; the same `@github/copilot` npm package is used.
- Workflow: trigger surface is reduced (one event type instead of two); permissions blocks are unchanged; no privilege escalation; concurrency limits duplicate runs.
- Infrastructure: no infrastructure changes; GitHub-hosted `ubuntu-latest` runners only.
- Compliance: no secrets appear in code, prompts, logs, issues, or PRs; aligns with organization secret-handling policy.

## Environment and Secrets

- `PLANNER_AGENT_TOKEN` (existing, org-scoped fine-grained PAT): checkout, `gh` API calls. Referenced by name only.
- `COPILOT_GITHUB_TOKEN` (amendment, new GitHub Actions repository secret): user-owned fine-grained PAT whose only permission is `Copilot Requests` (Account) with no repository access; consumed exclusively by the Copilot CLI step. Rotated by the repository admin (@ashupadhyay_MSDEMO) under Settings -> Secrets and variables -> Actions. Referenced by name only; never printed or stored.
- `ENABLE_COPILOT_CLI_AGENTS` remains `true`. No secret values are printed or stored.

## Risks

- `labeled`-only triggering means an issue created without any label will not start the planner until `needs-plan` is applied; this matches the documented flow (the template always applies the label). Mitigation: `workflow_dispatch` remains available for manual runs.
- The Copilot CLI may evolve its argument parsing; the heading-prefix fix removes the dependency on CLI quirk behavior rather than pinning a CLI version.
- Workflow trigger changes only take effect after merge to the default branch, so verification requires a post-merge test issue.

## Test Plan

- Pre-merge: YAML syntax validation of the workflow; `python -m py_compile` of the script (covered by `ci.yml`); unit check that `build_prompt` output starts with `# Planner Agent Request`.
- Post-merge: create a test issue from the template and confirm exactly one Planner Agent run starts, the Copilot CLI step passes the argument-parsing stage, a planning branch/PR is produced, and the issue receives the planning comment.
- Regression: trigger `workflow_dispatch` with an issue number and confirm identical behavior.
- Negative: confirm an unlabeled manually created issue does not trigger the planner until `needs-plan` is added.

## Rollback Plan

Revert the single implementation commit touching the two files (git revert on main). No data, secret, or infrastructure changes are involved, so rollback fully restores prior behavior (including the duplicate-trigger behavior).

## Human Approval

Required approver for this plan and the implementation PR: @ashupadhyay_MSDEMO (repository owner, acting product and security approver). Approval is granted by approving and merging this planning PR, then applying the `plan-approved` label to issue #12.
