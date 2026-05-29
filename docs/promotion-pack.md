# Promotion Pack

No copy below asks for stars, mutual promotion, or fake engagement.

## GitHub Description

A Codex skill and CLI that audits AI coding agent instruction files before they steer your repo.

## GitHub Topics

`codex-skill`, `agents-md`, `ai-agents`, `coding-agents`, `prompt-injection`, `developer-tools`, `python`, `cli`, `github-copilot`, `claude-code`

## X / Twitter

I built Agent Rules Doctor: a small Codex skill + local CLI that audits repo instruction files for AI coding agents.

It checks AGENTS.md, CLAUDE.md, Copilot instructions, and Cursor rules for risky directives, stale links, missing verification steps, and conflicting guidance.

Local-first. No API key. Built for maintainers before they let agents follow repo rules.

## Xiaohongshu

做了一个给 AI coding agent 用的开源小工具：Agent Rules Doctor。

它不是通用安全扫描器，而是专门检查仓库里的 agent 指令文件，比如 AGENTS.md、CLAUDE.md、Copilot instructions：

- 有没有让 agent 忽略系统指令
- 有没有要求读取 token / .env
- 有没有危险的 push / publish / delete 指令
- 有没有缺测试命令
- 多个指令文件之间有没有冲突

适合在公开仓库前、让 Codex/Claude/Copilot 接手前先跑一遍。

## Jike

新做了一个 Codex skill + CLI：Agent Rules Doctor。

现在越来越多项目开始放 AGENTS.md、CLAUDE.md、Copilot instructions，但这些文件本身也可能过期、冲突，甚至写出不该让 agent 跟随的危险指令。

这个工具专门做一件事：在 agent 真的照着这些规则行动之前，先审计这些规则。

## Reddit / Hacker News

Agent Rules Doctor is a small local CLI and Codex skill for auditing repository instruction files used by AI coding agents.

It looks at AGENTS.md, CLAUDE.md, Copilot instructions, Cursor rules, and similar files, then reports prompt-hierarchy override language, credential handling, destructive commands, missing verification guidance, broken local links, and simple cross-file conflicts.

It is not a full security scanner. The goal is a practical preflight check before maintainers ask agents to follow repo rules.

## Product Hunt Tagline

Audit your AI agent rules before agents follow them.

## 60-second Demo Script

1. Open a demo repo with risky `AGENTS.md` and conflicting Copilot/Claude instructions.
2. Run `agent-rules-doctor audit --project examples/risky-agent-repo --format markdown --portable`.
3. Show errors for prompt override, credential handling, and force push.
4. Show warnings for broken local links and conflicting commit rules.
5. Open the Codex skill and explain the repair loop: audit, inspect, minimally fix, re-run.

## Three Intro Images

Image 1:

Title: `Your agent follows repo rules. Who checks the rules?`
Subtitle: `Agent Rules Doctor audits AGENTS.md, CLAUDE.md, Copilot instructions, and Cursor rules.`

Image 2:

Title: `Catch risky instructions before execution`
Subtitle: `Prompt overrides, secrets, destructive commands, missing tests, stale links, conflicts.`

Image 3:

Title: `Built for Codex repair loops`
Subtitle: `Local audit report in, small safe instruction fixes out.`
