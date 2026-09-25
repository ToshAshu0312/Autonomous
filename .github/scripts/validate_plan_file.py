#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_HEADINGS = [
    "# Implementation Plan",
    "## Requirement",
    "## Scope",
    "## Architecture",
    "## Files Expected to Change",
    "## Security Considerations",
    "## Environment and Secrets",
    "## Risks",
    "## Test Plan",
    "## Rollback Plan",
    "## Human Approval",
]

PLACEHOLDERS = {
    "",
    "tbd",
    "todo",
    "n/a",
    "na",
    "none",
    "placeholder",
    "to be determined",
}


def section_content(lines, start_index, end_index):
    body = "\n".join(lines[start_index + 1:end_index]).strip()
    return body


def is_meaningful(content):
    normalized = re.sub(r"[\s\-_*`>#:\[\]()]+", " ", content).strip().lower()
    return normalized not in PLACEHOLDERS and len(normalized) >= 12


def validate(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    findings = []

    heading_positions = []
    for heading in REQUIRED_HEADINGS:
        try:
            index = next(i for i, line in enumerate(lines) if line.strip() == heading)
            heading_positions.append(index)
        except StopIteration:
            findings.append(f"Missing required heading: {heading}")
            heading_positions.append(None)

    present_positions = [p for p in heading_positions if p is not None]
    if present_positions != sorted(present_positions):
        findings.append("Required headings are not in the expected order.")

    for idx, heading in enumerate(REQUIRED_HEADINGS):
        start = heading_positions[idx]
        if start is None:
            continue
        next_positions = [p for p in heading_positions[idx + 1:] if p is not None]
        end = next_positions[0] if next_positions else len(lines)
        content = section_content(lines, start, end)
        if heading != "# Implementation Plan" and not is_meaningful(content):
            findings.append(f"Section has missing or placeholder-only content: {heading}")

    requirement = get_section(lines, heading_positions, "## Requirement")
    if requirement and not re.search(r"#\d+|https?://", requirement):
        findings.append("## Requirement must include a source issue reference or requirement document link.")

    human_approval = get_section(lines, heading_positions, "## Human Approval")
    if human_approval and not re.search(r"@[\w.-]+(?:/[\w.-]+)?|approver|approval|team", human_approval, re.IGNORECASE):
        findings.append("## Human Approval must list required approver names or teams.")

    env_secrets = get_section(lines, heading_positions, "## Environment and Secrets")
    if env_secrets and re.search(r"(password|secret|token|key)\s*[:=]\s*[^\s`]+", env_secrets, re.IGNORECASE):
        findings.append("## Environment and Secrets appears to contain a secret-like value. List names and purpose only.")

    security = get_section(lines, heading_positions, "## Security Considerations")
    for keyword in ["auth", "data", "depend", "workflow", "infrastructure", "compliance"]:
        if security and keyword not in security.lower():
            findings.append(f"## Security Considerations should address {keyword} impact.")

    result = {
        "status": "fail" if findings else "pass",
        "plan": str(path),
        "findings": findings,
    }
    return result


def get_section(lines, heading_positions, heading):
    idx = REQUIRED_HEADINGS.index(heading)
    start = heading_positions[idx]
    if start is None:
        return ""
    next_positions = [p for p in heading_positions[idx + 1:] if p is not None]
    end = next_positions[0] if next_positions else len(lines)
    return section_content(lines, start, end)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plan")
    parser.add_argument("--json-output", default="agent-results/plan-validation.json")
    args = parser.parse_args()

    result = validate(args.plan)
    output_path = Path(args.json_output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    if result["findings"]:
        print("Plan validation failed:")
        for finding in result["findings"]:
            print(f"- {finding}")
        return 1

    print("Plan validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
