---
name: secure-coding
description: "Use when: reviewing implementation changes for secure coding, secrets, auth, data, dependency, and workflow risks."
---

# Secure Coding Skill

Security review must check:

- No secret values are committed, logged, printed, or requested.
- Least privilege is used for tokens, workflow permissions, and environments.
- Auth and authorization changes are explicit and reviewed.
- User-controlled input is validated and encoded.
- Dependencies are justified and checked.
- Sensitive data is not exposed in telemetry, logs, errors, or artifacts.
