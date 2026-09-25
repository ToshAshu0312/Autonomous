#!/usr/bin/env bash
set -euo pipefail

# This script is the stable command that the Planner Agent workflow can call via:
#
#   PLANNER_COPILOT_COMMAND=bash .github/scripts/planner_copilot_command.sh
#
# Contract:
# - Read the full planner prompt from stdin.
# - Write only the generated plan.md markdown to stdout.
# - Exit non-zero on failure.
#
# Production mode:
#   Configure PLANNER_BACKEND_COMMAND with your Enterprise-approved non-interactive
#   Copilot/model command. The command must read stdin and write plan markdown to stdout.
#
# Example:
#   PLANNER_BACKEND_COMMAND="your-copilot-cli plan --stdin"
#
prompt="$(cat)"

if [[ -n "${PLANNER_BACKEND_COMMAND:-}" ]]; then
  printf '%s' "$prompt" | bash -lc "$PLANNER_BACKEND_COMMAND"
  exit $?
fi

cat >&2 <<'EOF'
No planner backend configured.

Set both of the following repository variables:

PLANNER_COPILOT_COMMAND="bash .github/scripts/planner_copilot_command.sh"
PLANNER_BACKEND_COMMAND="your-enterprise-copilot-cli --stdin"

The backend command must read stdin and write only generated plan.md markdown to stdout.
EOF
exit 2
