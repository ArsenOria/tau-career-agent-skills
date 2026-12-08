---
name: career-agent-action-preview
description: Preview proposed career agent review actions against exact job grants, owner approvals, current revisions, expiration, and global or per-job stops.
---

# Career agent action preview

Ask for the path to the user-supplied [review JSON](references/review-format.md) when needed. Run the bundled Python script through Bash using the installed skill directory and the supplied input path.

```sh
python3 -B skills/career-agent-action-preview/scripts/preview_actions.py career-review.json
```

Return the Markdown unchanged when requested. Keep the distinction between Stopped, Held, and Eligible for manual review. Eligibility describes the records at the supplied review time. These steps produce a local review for the user. Open the schema reference with Read if you need it.
