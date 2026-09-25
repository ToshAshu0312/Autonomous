#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def read_text(path):
    return Path(path).read_text(encoding="utf-8")


def extract_markdown(output):
    fence_start = output.find("```")
    if fence_start != -1:
        line_end = output.find("\n", fence_start)
        fence_end = output.find("```", line_end + 1 if line_end != -1 else fence_start + 3)
        if line_end != -1 and fence_end != -1:
            return output[line_end + 1:fence_end].strip() + "\n"
    return output.strip() + "\n"


def build_prompt(issue, agent_text, prompt_text, output_path):
    issue_body = issue.get("body") or ""
    labels = ", ".join(label.get("name", "") for label in issue.get("labels", []))
    return f"""{agent_text}

{prompt_text}

# Source Issue Context

Issue number: #{issue.get('number')}
Issue title: {issue.get('title')}
Issue URL: {issue.get('html_url')}
Issue labels: {labels}

Issue body:

{issue_body}

# Output Contract

Write only the complete Markdown content for this file:

{output_path}

Do not include implementation code. Do not include commentary outside the plan markdown.
"""


def main():
    parser = argparse.ArgumentParser(description="Run the planner agent through a configured Copilot CLI command.")
    parser.add_argument("--issue-json", required=True)
    parser.add_argument("--agent-file", required=True)
    parser.add_argument("--prompt-file", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--prompt-output", default=".agent-context/planner-request.md")
    args = parser.parse_args()

    command = os.environ.get("PLANNER_COPILOT_COMMAND")
    if not command:
        print(
            "PLANNER_COPILOT_COMMAND is required. Configure it to your Enterprise-approved non-interactive Copilot CLI command.\n"
            "The command must read the planner prompt from stdin and write plan markdown to stdout.",
            file=sys.stderr,
        )
        return 2

    issue = json.loads(read_text(args.issue_json))
    prompt = build_prompt(
        issue=issue,
        agent_text=read_text(args.agent_file),
        prompt_text=read_text(args.prompt_file),
        output_path=args.output,
    )

    prompt_path = Path(args.prompt_output)
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    prompt_path.write_text(prompt, encoding="utf-8")

    completed = subprocess.run(
        command,
        input=prompt,
        text=True,
        capture_output=True,
        shell=True,
    )

    if completed.stderr:
        print(completed.stderr, file=sys.stderr)

    if completed.returncode != 0:
        print(f"Planner Copilot command failed with exit code {completed.returncode}.", file=sys.stderr)
        return completed.returncode

    plan = extract_markdown(completed.stdout)
    if not plan.strip():
        print("Planner Copilot command produced empty output.", file=sys.stderr)
        return 3

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(plan, encoding="utf-8")
    print(f"Wrote planner output to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
