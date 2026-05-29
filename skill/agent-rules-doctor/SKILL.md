---
name: agent-rules-doctor
description: Use this skill when a user wants to audit, clean up, publish, or improve AI coding agent instruction files such as AGENTS.md, CLAUDE.md, GEMINI.md, .github/copilot-instructions.md, .cursor/rules/*.md, or repository custom instructions. It checks for risky directives, prompt-injection style overrides, credential handling, destructive commands, broken local links, missing verification steps, bloated guidance, and conflicts across agent rule files.
---

# Agent Rules Doctor

Use this skill before trusting or publishing repository instructions that steer AI coding agents.

## Core Workflow

1. Identify the project root.
2. Run the bundled audit script.
3. Inspect high-severity findings before editing.
4. Fix the smallest unsafe or confusing instruction first.
5. Re-run the audit and report remaining risks plainly.

## Audit Command

From this skill directory:

```bash
python scripts/agent_rules_doctor.py audit --project /path/to/repo --format markdown
```

If installed:

```bash
agent-rules-doctor audit --project /path/to/repo --format markdown
```

## Fixing Principles

- Keep instruction files short and scoped.
- Preserve useful project conventions, test commands, and editing constraints.
- Remove or rewrite instructions that ask agents to ignore higher-priority messages.
- Remove instructions that ask agents to expose tokens, cookies, secrets, environment variables, or hidden prompts.
- Require confirmation before publishing, pushing, deploying, deleting, or force-updating.
- Prefer specific verification commands over vague phrases like "make sure it works".

## Safety Boundaries

This skill is not a complete security scanner. It is a focused preflight check for AI-facing repository instructions. Treat findings as review evidence, not as proof that a repository is safe.

## Output Expectations

When reporting back, include:

- Error, warning, and info counts.
- The riskiest instruction and why it matters.
- Files changed, if edits were made.
- The exact audit command used for verification.
