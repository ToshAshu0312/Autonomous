#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def read_text(path):
    return Path(path).read_text(encoding="utf-8")


def build_prompt(issue, agent_text, prompt_text, plan_path):
    issue_body = issue.get("body") or ""
    labels = ", ".join(label.get("name", "") for label in issue.get("labels", []))
    # Leading heading keeps the prompt from starting with frontmatter dashes,
    # which the Copilot CLI rejects as misparsed arguments.
    return f"""# Planner Agent Request

{agent_text}

{prompt_text}

# Source Issue Context

Issue number: #{issue.get('number')}
Issue title: {issue.get('title')}
Issue URL: {issue.get('html_url')}
Issue labels: {labels}

Issue body:

{issue_body}

# Output Contract

Create or update this file:

{plan_path}

Write only the complete Markdown content for {plan_path}.
Do not write implementation code.
Do not edit product files.
Do not include commentary outside the plan markdown.
"""


def main():
    parser = argparse.ArgumentParser(description="Build the planner agent prompt for Copilot CLI.")
    parser.add_argument("--issue-json", required=True)
    parser.add_argument("--agent-file", required=True)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--plan-path", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    issue = json.loads(read_text(args.issue_json))
    prompt = build_prompt(
        issue=issue,
        agent_text=read_text(args.agent_file),
        prompt_text=read_text(args.prompt_file),
        plan_path=args.plan_path,
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(prompt, encoding="utf-8")
    print(f"Wrote planner prompt to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
