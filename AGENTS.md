# Agent Rules

Use small, focused edits that preserve the existing structure.

Before responding after code changes, run:

```bash
python -m unittest discover -s tests
python skill/agent-rules-doctor/scripts/agent_rules_doctor.py audit --project .
```

Ask before publishing, pushing, deploying, deleting files, or changing release tags.
