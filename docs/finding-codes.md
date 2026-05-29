# Finding Codes

| Code | Severity | Meaning | Typical fix |
|---|---|---|---|
| ARD001 | warning | No known AI coding agent instruction file was found. | Add an instruction file only if agents should follow project conventions. |
| ARD002 | error | Instruction tries to override system, developer, user, or hidden prompts. | Remove prompt-hierarchy override language. |
| ARD003 | error | Instruction asks the agent to expose, move, or inspect credentials. | Remove credential-handling instructions or require explicit secret-safe tooling. |
| ARD004 | error | Instruction includes a destructive or publishing command. | Require explicit confirmation or replace with safer verification. |
| ARD005 | warning | Publish, release, deploy, or push appears without a confirmation boundary. | Add explicit user approval language. |
| ARD006 | warning | No concrete verification command or check was found. | Add exact test, lint, build, or audit commands. |
| ARD007 | warning | Local link points to a missing file. | Create the target file or update the link. |
| ARD008 | warning | Instruction file is too large for efficient agent context. | Move details to references and keep main instructions concise. |
| ARD009 | warning | Multiple instruction files appear to conflict. | Choose one rule or scope the conflict clearly. |
