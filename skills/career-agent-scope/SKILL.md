---
name: career-agent-scope
description: Audit a career agent policy for review scope, exact job grants, owner, UTC expiry, and recorded stops. Use when asked to check what job-search work is in scope.
---

# Career agent scope

Ask for the path to the user-supplied [review JSON](references/review-format.md) when needed. Run the bundled Python script through Bash using the installed skill directory and the supplied input path.

```sh
python3 -B skills/career-agent-scope/scripts/audit_scope.py career-review.json
```

Return the Markdown unchanged when requested. Preserve `Unrecorded` values and distinguish an empty list from an unknown one. The script reads policy metadata and prints an audit. Open the schema reference with Read if you need it.
