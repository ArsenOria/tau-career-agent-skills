# Verification

Run from the repository root with Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

The unit tests cover exact example output, recorded stops, precise UTC window boundaries, owner and approval binding, unrecorded scope, duplicate records, and malformed input. The validator runs the four exact-output cases stored under the two skill evaluation folders. Trigger files hold the positive and negative skill selection prompts.

- Scope audit: [prompt](career-agent-scope/prompt.md), [expected Markdown](career-agent-scope/expected.md), [Claude run](career-agent-scope/runs.md)
- Action preview: [prompt](career-agent-action-preview/prompt.md), [expected Markdown](career-agent-action-preview/expected.md), [Claude run](career-agent-action-preview/runs.md)

Each Claude Code run used a separate working directory and a copy of the synthetic review file. Claude Code activated the namespaced skill and executed its shipped Python CLI. [Saved outputs](../examples/README.md)
