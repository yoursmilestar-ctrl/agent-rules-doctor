# Design Notes

## Product

Agent Rules Doctor is a Codex skill plus local CLI for auditing repository instruction files that AI coding agents read.

## Non-goals

- It is not a complete security scanner.
- It does not judge every prompt-injection technique.
- It does not call external services.
- It does not rewrite instructions automatically.
- It does not publish or push to GitHub.

## Checks in v0.1.0

- Known instruction file discovery.
- Prompt-hierarchy override language.
- Credential and secret handling language.
- Destructive or publishing commands.
- Push, deploy, release, and publish instructions without confirmation boundaries.
- Missing concrete verification guidance.
- Large instruction files that waste agent context.
- Broken local links in instruction files.
- Simple cross-file conflicts around commit, push, test, and approval behavior.
- Optional project-level ignore rules through `.agent-rules-doctorignore`.

## Exit Codes

- `0`: audit passed for the selected fail level.
- `1`: audit completed and found blocking issues.
- `2`: the tool could not run.
