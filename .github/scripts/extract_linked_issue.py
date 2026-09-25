#!/usr/bin/env python3
import os
import re
import sys

body = os.environ.get("PR_BODY", "")
matches = re.findall(r"Source-Issue:\s*#(\d+)", body, flags=re.IGNORECASE)

if len(matches) != 1:
    print("Implementation PR must include exactly one `Source-Issue: #<number>` entry.")
    sys.exit(1)

print(matches[0])
