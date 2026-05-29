# Publishing Plan

Prepared for release only. No public repository has been created.

## Repository

- Name: `agent-rules-doctor`
- Visibility: public, after owner confirmation
- Description: `A Codex skill and CLI that audits AI coding agent instruction files before they steer your repo.`
- Topics: `codex-skill`, `agents-md`, `ai-agents`, `coding-agents`, `prompt-injection`, `developer-tools`, `python`, `cli`, `github-copilot`, `claude-code`
- GitHub Pages: not needed for v0.1.0
- Demo GIF: optional; the Markdown demo report is enough for MVP

## First Commit

```text
feat: launch Agent Rules Doctor v0.1.0
```

## Release v0.1.0 Notes

Agent Rules Doctor v0.1.0 is the first MVP of a local-first audit workflow for AI coding agent instruction files.

Included:

- Codex skill instructions for auditing and repairing repo agent rules.
- Local Python CLI with no runtime dependencies.
- Discovery for `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/*.md`, and related files.
- Checks for prompt-hierarchy overrides, credential handling, destructive commands, missing verification guidance, broken local links, instruction bloat, and simple cross-file conflicts.
- Demo fixture and generated report.
- Unit tests and contribution docs.

Known limits:

- It is not a full security scanner.
- Conflict detection is heuristic.
- External links are not checked.
