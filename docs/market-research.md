# Market Research

Research date: 2026-05-29

## Public Signals Used

- OpenAI Codex repositories document `AGENTS.md` as a way to guide coding agents with repository instructions.
- GitHub Copilot and VS Code support repository custom instructions, making AI-facing repo rules a common workflow surface.
- OWASP's LLM risk taxonomy treats prompt injection as a first-class risk, which supports a verification-oriented agent-instruction workflow.
- Existing tools such as Snyk Agent Fix, Promptfoo, Garak, and other prompt-injection scanners suggest market interest, but most are broader security scanners rather than lightweight repo-instruction quality checks.

## Candidate Skill Longlist

Risk is scored as 1 = low risk, 5 = high risk. Difficulty and maintenance are also scored 1 = easier/lower, 5 = harder/higher.

| # | Candidate skill | Pain | Frequency | Codex fit | Difficulty | Demo | Search | Differentiation | Maintenance | Star potential | Risk |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Agent instruction auditor for AGENTS.md / CLAUDE.md / Copilot rules | 5 | 5 | 5 | 2 | 5 | 5 | 5 | 2 | 5 | 2 |
| 2 | Repository prompt-injection scanner | 5 | 4 | 4 | 4 | 5 | 5 | 3 | 4 | 4 | 4 |
| 3 | AI coding agent onboarding pack generator | 4 | 4 | 5 | 3 | 4 | 5 | 3 | 3 | 4 | 3 |
| 4 | Test failure reproduction pack builder | 5 | 5 | 4 | 4 | 4 | 4 | 3 | 4 | 4 | 3 |
| 5 | Local environment doctor for new repos | 5 | 5 | 4 | 3 | 4 | 5 | 3 | 3 | 4 | 3 |
| 6 | Issue-to-minimal-repro planner | 5 | 4 | 5 | 4 | 4 | 4 | 4 | 4 | 4 | 3 |
| 7 | CI failure explainer and patch planner | 5 | 5 | 4 | 3 | 4 | 5 | 2 | 4 | 4 | 3 |
| 8 | Monorepo task graph summarizer | 4 | 4 | 4 | 4 | 3 | 4 | 3 | 4 | 3 | 3 |
| 9 | Dependency upgrade risk auditor | 5 | 4 | 4 | 4 | 4 | 5 | 2 | 4 | 4 | 4 |
| 10 | Open-source release readiness gate | 4 | 3 | 5 | 2 | 5 | 4 | 3 | 2 | 4 | 2 |
| 11 | Secret-safe demo data generator | 4 | 3 | 4 | 3 | 4 | 4 | 4 | 3 | 4 | 3 |
| 12 | README truth checker | 5 | 5 | 5 | 2 | 5 | 5 | 3 | 2 | 5 | 2 |
| 13 | Prompt library deduplicator | 3 | 3 | 3 | 2 | 3 | 4 | 3 | 2 | 3 | 2 |
| 14 | Notebook reproducibility auditor | 5 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 4 | 3 |
| 15 | API example contract checker | 5 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 4 | 3 |
| 16 | Documentation diff impact analyzer | 4 | 4 | 4 | 4 | 4 | 5 | 3 | 4 | 4 | 3 |
| 17 | Browser smoke-test checklist generator | 4 | 4 | 4 | 3 | 5 | 4 | 2 | 3 | 3 | 3 |
| 18 | Local log-to-incident brief skill | 4 | 5 | 4 | 3 | 3 | 4 | 3 | 3 | 3 | 3 |
| 19 | Markdown command execution verifier | 4 | 4 | 4 | 3 | 4 | 5 | 2 | 3 | 3 | 3 |
| 20 | Docs i18n drift checker | 4 | 3 | 4 | 4 | 4 | 4 | 3 | 4 | 3 | 3 |
| 21 | Architecture decision record assistant | 3 | 3 | 4 | 2 | 3 | 4 | 2 | 2 | 3 | 2 |
| 22 | Security policy starter auditor | 4 | 3 | 3 | 3 | 3 | 4 | 2 | 3 | 3 | 3 |
| 23 | Package publishing preflight skill | 4 | 3 | 4 | 3 | 4 | 4 | 3 | 3 | 4 | 3 |
| 24 | Agent tool permission manifest checker | 5 | 3 | 5 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |

## Decision

Selected: Agent instruction auditor for AGENTS.md / CLAUDE.md / Copilot rules.

Reasoning:

- The workflow surface is growing quickly as coding agents adopt repository instruction files.
- The pain is concrete: bad instructions can make agents waste context, skip validation, push unexpectedly, or follow risky directives.
- It is narrower and more differentiated than a generic prompt-injection scanner.
- It is local-first and does not need a server or API key.
- The demo is obvious: a risky `AGENTS.md` produces a concrete report with line references.

## Originality Check

This is not claiming to invent prompt-injection detection. It overlaps with prompt-injection scanners and AI security tools, but the narrower positioning is different:

- It audits repo instruction files, not arbitrary prompts.
- It checks quality and maintainability, not only security.
- It is meant to feed Codex repair workflows with actionable file and line evidence.
- It is small enough for maintainers to run before sharing a repo or enabling agents.
