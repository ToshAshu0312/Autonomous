# Agentic SDLC Threat Model

## Assets

- Requirement issues and attached documents
- Planning PRs and approved `plan.md` files
- Implementation PRs and code changes
- GitHub Actions tokens, secrets, environments, and logs
- Agent prompts, skills, and workflow definitions

## Primary Risks

- Implementation starts before a reviewed plan is approved.
- Agents broaden scope beyond the approved plan.
- Secret values are requested or exposed in issues, plans, PRs, or logs.
- Malicious workflow changes increase token permissions.
- Tester or security agent output is treated as advisory instead of a required gate.

## Controls

- Two-PR separation for planning and implementation.
- `validate-plan.yml` required before planning PR merge.
- `plan-approved` label gate before implementation.
- Required implementation PR checks for plan linkage, CI, tester agent, and security agent.
- CODEOWNERS for workflow, security, and plan paths.
- Protected GitHub Environments for secrets.
- Least-privilege workflow permissions.
