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
# Sample mode:
#   For workflow smoke testing only, set PLANNER_SAMPLE_MODE=true. This emits a
#   valid sample plan so validate-plan.yml can exercise the rest of the flow.

prompt="$(cat)"

if [[ -n "${PLANNER_BACKEND_COMMAND:-}" ]]; then
  printf '%s' "$prompt" | bash -lc "$PLANNER_BACKEND_COMMAND"
  exit $?
fi

if [[ "${PLANNER_SAMPLE_MODE:-false}" == "true" ]]; then
  cat <<'EOF'
# Implementation Plan

## Requirement

Source issue: #1

Requirement document: linked from the source issue body.

Build a responsive online shopping website that lets shoppers browse products, search and filter the catalog, view details, manage a cart, and complete a simulated checkout flow.

## Scope

In scope:

- Create a frontend shopping experience with home, catalog, product details, cart, checkout, and confirmation views.
- Use a demo product catalog with at least 8 products.
- Implement search, category filtering, sorting, cart quantity updates, item removal, checkout validation, and simulated order confirmation.
- Keep payment simulated; do not collect real card details.

Out of scope:

- Real payment processing.
- User login and accounts.
- Admin product management.
- Real inventory, shipping, or email integrations.

## Architecture

Use the repository's existing application conventions where present. If no application framework exists, create a simple frontend-first implementation with static product data and isolated UI/state modules. Keep state local to the browser session for the first version.

## Files Expected to Change

- Application entry files for the selected frontend implementation.
- Product catalog data module or static data file.
- Cart state and checkout UI modules.
- Tests for cart calculations, search/filter behavior, and checkout validation.
- README or usage documentation if needed.

Exact file paths must be finalized by the implementation agent after inspecting the repository structure.

## Security Considerations

Auth impact: none expected; no login is in scope.

Data impact: checkout captures demo contact/shipping data only; do not log sensitive personal data unnecessarily.

Dependency impact: avoid new third-party scripts or packages unless justified in the implementation PR.

Workflow impact: no GitHub Actions changes expected for implementation.

Infrastructure impact: none expected for the first version.

Compliance impact: payment is simulated and no real payment data is collected.

## Environment and Secrets

No secrets required.

No protected environment access required.

Secret approver: not applicable for this version.

If a later plan introduces external services, use secret names only and store values in protected GitHub Environments.

## Risks

- Risk: scope expands into real payments or user accounts.
- Mitigation: keep checkout simulated and explicitly block real payment collection.
- Risk: cart totals are calculated incorrectly.
- Mitigation: add automated tests for subtotal, tax/shipping estimate, total, quantity update, and item removal.
- Risk: mobile usability is poor.
- Mitigation: include responsive layout checks in the test plan.

## Test Plan

- Test product search by name.
- Test category filtering.
- Test sorting by price or rating.
- Test add-to-cart behavior.
- Test cart quantity updates and item removal.
- Test cart total calculations.
- Test checkout required-field validation.
- Test order confirmation after simulated checkout.
- Perform manual responsive checks for mobile and desktop if browser automation is not available.

## Rollback Plan

Revert the implementation PR if the shopping flow fails validation, introduces real payment collection, or causes CI/security checks to fail.

## Human Approval

Required approvers:

- Product owner for scope and customer journey.
- Architecture/platform owner for framework and file structure decisions.
- Security owner if any external service, third-party script, authentication, payment, or secret is introduced.
EOF
  exit 0
fi

cat >&2 <<'EOF'
No planner backend configured.

Set one of the following:

1. Production mode:
   PLANNER_BACKEND_COMMAND="your-enterprise-copilot-cli --stdin"
   PLANNER_COPILOT_COMMAND="bash .github/scripts/planner_copilot_command.sh"

2. Smoke-test mode only:
   PLANNER_COPILOT_COMMAND="PLANNER_SAMPLE_MODE=true bash .github/scripts/planner_copilot_command.sh"
EOF
exit 2
