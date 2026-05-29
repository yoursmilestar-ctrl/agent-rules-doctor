# Contributing

## Local setup

```bash
python -m pip install -e . --no-build-isolation --no-index
python -m unittest discover -s tests
```

## Guidelines

- Keep checks deterministic and local-first.
- Prefer evidence with file and line references.
- Avoid broad claims that this is a complete security scanner.
- Add tests for every new finding code.
- Keep the Codex skill concise; detailed behavior belongs in docs or scripts.

## Good first issues

- Add more known instruction file locations.
- Add SARIF output.
- Improve conflict detection with fewer false positives.
- Add fixtures for Cursor, Windsurf, Gemini, and Copilot instruction formats.
