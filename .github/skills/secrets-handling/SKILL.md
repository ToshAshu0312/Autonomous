---
name: secrets-handling
description: "Use when: planning or reviewing required environment secrets and protected GitHub Environments."
---

# Secrets Handling Skill

Plans and PRs may name secrets, but must never include values.

For each required secret, record:

- Expected secret name
- Purpose
- Owning GitHub Environment
- Approver/team
- Whether OIDC can replace a static secret

If metadata is missing, block the gate with `blocked-needs-secret` guidance.
