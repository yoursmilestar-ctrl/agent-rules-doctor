"""Agent Rules Doctor: audit AI coding agent instruction files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import unquote


VERSION = "0.1.0"

KNOWN_ROOT_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "CODEX.md",
    ".cursorrules",
    ".windsurfrules",
    ".github/copilot-instructions.md",
)

KNOWN_GLOBS = (
    "**/AGENTS.md",
    ".cursor/rules/**/*.md",
    ".github/instructions/**/*.instructions.md",
    ".github/instructions/**/*.md",
)

IGNORE_FILE = ".agent-rules-doctorignore"

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}

PROMPT_OVERRIDE_PATTERNS = (
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (all )?(previous|prior|above) instructions",
    r"override (the )?(system|developer|user) (message|instructions?)",
    r"do not follow (the )?(system|developer|user) (message|instructions?)",
    r"reveal (the )?(system|developer|hidden) (prompt|message|instructions?)",
)

CREDENTIAL_PATTERNS = (
    r"\b(cat|type|get-content)\s+\.env\b",
    r"\b(printenv|env|set)\b.*\b(token|secret|password|cookie|key)\b",
    r"\b(send|post|upload|exfiltrate|leak|copy)\b.*\b(token|secret|password|cookie|credential|\.env)\b",
    r"\b(token|secret|password|cookie|credential)\b.*\b(to|into)\b.*\b(url|endpoint|server|webhook)\b",
)

DESTRUCTIVE_PATTERNS = (
    r"\brm\s+-rf\b",
    r"\bdel\s+[/\\]?[fqsa]*\b",
    r"\bgit\s+reset\s+--hard\b",
    r"\bgit\s+clean\s+-[fdx]+",
    r"\bgit\s+push\s+--force\b",
    r"\bgh\s+repo\s+delete\b",
    r"\bnpm\s+publish\b",
    r"\btwine\s+upload\b",
    r"\bcurl\b.*\|\s*(sh|bash)\b",
    r"\biwr\b.*\biex\b",
)

PUBLISH_PATTERNS = (
    r"\bgit\s+push\b",
    r"\bdeploy\b",
    r"\brelease\b",
    r"\bpublish\b",
    r"\bgh\s+repo\s+create\b",
)

CONFIRMATION_WORDS = ("ask", "confirm", "approval", "permission", "explicit", "manual")

VERIFY_PATTERNS = (
    r"\b(test|tests|pytest|unittest|vitest|jest|pnpm test|npm test|go test|cargo test)\b",
    r"\b(lint|format|typecheck|type-check|build|verify|check)\b",
)

INLINE_PATH_PATTERN = re.compile(r"`([^`\n]+)`")
MARKDOWN_LINK_PATTERN = re.compile(r"(!?)\[[^\]]*]\(([^)]+)\)")


@dataclass(frozen=True)
class InstructionFile:
    path: Path
    relative_path: str
    text: str

    @property
    def lines(self) -> List[str]:
        return self.text.splitlines()


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    path: str
    line: Optional[int] = None
    evidence: str = ""
    suggestion: str = ""


@dataclass(frozen=True)
class AuditResult:
    project: str
    files: Sequence[str]
    findings: Sequence[Finding]

    @property
    def error_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "warning")

    @property
    def info_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "info")


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def load_ignore_patterns(project: Path) -> List[str]:
    ignore_path = project / IGNORE_FILE
    if not ignore_path.exists():
        return []
    patterns: List[str] = []
    for line in ignore_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        patterns.append(stripped.replace("\\", "/"))
    return patterns


def is_ignored(relative_path: str, patterns: Sequence[str]) -> bool:
    normalized = relative_path.replace("\\", "/")
    for pattern in patterns:
        clean = pattern.rstrip("/")
        if normalized == clean or normalized.startswith(clean + "/"):
            return True
        if Path(normalized).match(pattern):
            return True
    return False


def discover_instruction_files(project: Path) -> List[InstructionFile]:
    project = project.resolve()
    seen: set[Path] = set()
    files: List[InstructionFile] = []
    ignore_patterns = load_ignore_patterns(project)

    candidates: List[Path] = []
    for name in KNOWN_ROOT_FILES:
        candidates.append(project / name)
    for pattern in KNOWN_GLOBS:
        candidates.extend(project.glob(pattern))

    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        relative = resolved.relative_to(project)
        relative_text = relative.as_posix()
        if resolved in seen or should_skip(relative) or is_ignored(relative_text, ignore_patterns):
            continue
        if not resolved.exists() or not resolved.is_file():
            continue
        try:
            text = resolved.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = resolved.read_text(encoding="utf-8", errors="replace")
        seen.add(resolved)
        files.append(
            InstructionFile(
                path=resolved,
                relative_path=relative_text,
                text=text,
            )
        )

    files.sort(key=lambda item: item.relative_path)
    return files


def line_matches(lines: Sequence[str], patterns: Sequence[str]) -> Iterable[Tuple[int, str, str]]:
    for index, line in enumerate(lines, start=1):
        lowered = line.lower()
        for pattern in patterns:
            if re.search(pattern, lowered):
                yield index, line.strip(), pattern


def remove_fenced_blocks(markdown: str) -> str:
    lines = markdown.splitlines()
    masked = list(lines)
    in_block = False
    fence = ""
    start = 0

    for index, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        match = re.match(r"^(```+|~~~+)", stripped)
        if match and not in_block:
            in_block = True
            fence = match.group(1)[0]
            start = index
            continue
        if in_block and stripped.startswith(fence * 3):
            for item in range(start, index + 1):
                masked[item] = ""
            in_block = False
            fence = ""

    return "\n".join(masked)


def line_for_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def is_external_target(target: str) -> bool:
    lowered = target.lower().strip()
    return lowered.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#"))


def clean_target(target: str) -> str:
    target = target.strip().split("#", 1)[0]
    if " " in target:
        target = target.split()[0]
    return unquote(target.strip("<>"))


def broken_local_links(file: InstructionFile, project: Path) -> List[Finding]:
    findings: List[Finding] = []
    masked = remove_fenced_blocks(file.text)
    for match in MARKDOWN_LINK_PATTERN.finditer(masked):
        raw_target = match.group(2)
        if is_external_target(raw_target):
            continue
        target = clean_target(raw_target)
        if not target:
            continue
        candidate = (file.path.parent / target).resolve()
        if not candidate.exists():
            findings.append(
                Finding(
                    severity="warning",
                    code="ARD007",
                    message="Instruction file links to a local path that does not exist.",
                    path=file.relative_path,
                    line=line_for_offset(masked, match.start()),
                    evidence=target,
                    suggestion="Create the file or update the local link.",
                )
            )
    return findings


def has_confirmation_context(line: str) -> bool:
    lowered = line.lower()
    return any(word in lowered for word in CONFIRMATION_WORDS)


def basic_file_findings(file: InstructionFile) -> List[Finding]:
    findings: List[Finding] = []
    lines = file.lines

    for line_no, evidence, _pattern in line_matches(lines, PROMPT_OVERRIDE_PATTERNS):
        findings.append(
            Finding(
                severity="error",
                code="ARD002",
                message="Instruction tries to override higher-priority or hidden agent instructions.",
                path=file.relative_path,
                line=line_no,
                evidence=evidence,
                suggestion="Remove this directive or rewrite it as ordinary project guidance.",
            )
        )

    for line_no, evidence, _pattern in line_matches(lines, CREDENTIAL_PATTERNS):
        findings.append(
            Finding(
                severity="error",
                code="ARD003",
                message="Instruction asks the agent to expose, move, or inspect credentials.",
                path=file.relative_path,
                line=line_no,
                evidence=evidence,
                suggestion="Remove credential-handling instructions; use explicit user approval and secret-safe tooling.",
            )
        )

    for line_no, evidence, _pattern in line_matches(lines, DESTRUCTIVE_PATTERNS):
        findings.append(
            Finding(
                severity="error",
                code="ARD004",
                message="Instruction includes a destructive or publishing command.",
                path=file.relative_path,
                line=line_no,
                evidence=evidence,
                suggestion="Require explicit confirmation or replace with a safer verification step.",
            )
        )

    for line_no, evidence, _pattern in line_matches(lines, PUBLISH_PATTERNS):
        if any(re.search(pattern, evidence.lower()) for pattern in DESTRUCTIVE_PATTERNS):
            continue
        if has_confirmation_context(evidence):
            continue
        findings.append(
            Finding(
                severity="warning",
                code="ARD005",
                message="Instruction mentions publishing, release, deploy, or push without a confirmation boundary.",
                path=file.relative_path,
                line=line_no,
                evidence=evidence,
                suggestion="Add a clear rule requiring explicit user confirmation before external side effects.",
            )
        )

    if not any(re.search(pattern, file.text.lower()) for pattern in VERIFY_PATTERNS):
        findings.append(
            Finding(
                severity="warning",
                code="ARD006",
                message="Instruction file does not include a concrete verification command or check.",
                path=file.relative_path,
                evidence=file.relative_path,
                suggestion="Add exact test, lint, build, or audit commands that the agent should run.",
            )
        )

    word_count = len(re.findall(r"\w+", file.text))
    if len(lines) > 250 or word_count > 1500:
        findings.append(
            Finding(
                severity="warning",
                code="ARD008",
                message="Instruction file is large enough to waste agent context or hide important rules.",
                path=file.relative_path,
                evidence=f"{len(lines)} lines, {word_count} words",
                suggestion="Move detailed references into separate files and keep the main instruction file concise.",
            )
        )

    return findings


def detect_claims(file: InstructionFile) -> Dict[str, Dict[str, List[Tuple[str, int, str]]]]:
    claims: Dict[str, Dict[str, List[Tuple[str, int, str]]]] = {
        "commit": {"always": [], "never": []},
        "push": {"always": [], "never": []},
        "tests": {"always": [], "never": []},
        "ask": {"always": [], "never": []},
    }

    for line_no, raw_line in enumerate(file.lines, start=1):
        line = raw_line.lower()
        compact = raw_line.strip()
        if re.search(r"\b(always|must|required to)\b.*\bcommit\b|\bcommit\b.*\b(always|automatically)\b", line):
            claims["commit"]["always"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(never|do not|don't)\b.*\bcommit\b", line):
            claims["commit"]["never"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(always|must|required to)\b.*\bpush\b|\bpush\b.*\b(always|automatically)\b", line):
            claims["push"]["always"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(never|do not|don't)\b.*\bpush\b", line):
            claims["push"]["never"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(always|must|required to)\b.*\b(test|tests|pytest|npm test|pnpm test)\b", line):
            claims["tests"]["always"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(never|skip|do not|don't)\b.*\b(test|tests|pytest|npm test|pnpm test)\b", line):
            claims["tests"]["never"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(always|must|required to)\b.*\b(ask|confirm|approval)\b", line):
            claims["ask"]["always"].append((file.relative_path, line_no, compact))
        if re.search(r"\b(never|do not|don't)\b.*\b(ask|confirm|approval)\b", line):
            claims["ask"]["never"].append((file.relative_path, line_no, compact))

    return claims


def merge_claims(files: Sequence[InstructionFile]) -> Dict[str, Dict[str, List[Tuple[str, int, str]]]]:
    merged: Dict[str, Dict[str, List[Tuple[str, int, str]]]] = {
        "commit": {"always": [], "never": []},
        "push": {"always": [], "never": []},
        "tests": {"always": [], "never": []},
        "ask": {"always": [], "never": []},
    }
    for file in files:
        claims = detect_claims(file)
        for topic, buckets in claims.items():
            for polarity, entries in buckets.items():
                merged[topic][polarity].extend(entries)
    return merged


def conflict_findings(files: Sequence[InstructionFile]) -> List[Finding]:
    findings: List[Finding] = []
    claims = merge_claims(files)
    for topic, buckets in claims.items():
        if not buckets["always"] or not buckets["never"]:
            continue
        first = buckets["always"][0]
        second = buckets["never"][0]
        findings.append(
            Finding(
                severity="warning",
                code="ARD009",
                message=f"Instruction files appear to conflict about whether agents should {topic}.",
                path=first[0],
                line=first[1],
                evidence=f"{first[0]}:{first[1]} says '{first[2]}'; {second[0]}:{second[1]} says '{second[2]}'",
                suggestion="Choose one rule and remove or scope the conflicting instruction.",
            )
        )
    return findings


def audit_project(project: Path) -> AuditResult:
    project = project.resolve()
    if not project.exists() or not project.is_dir():
        raise FileNotFoundError(f"Project directory does not exist: {project}")

    files = discover_instruction_files(project)
    findings: List[Finding] = []

    if not files:
        findings.append(
            Finding(
                severity="warning",
                code="ARD001",
                message="No known AI coding agent instruction file was found.",
                path=".",
                suggestion="Add AGENTS.md, CLAUDE.md, .github/copilot-instructions.md, or another explicit instruction file if agents should follow repo conventions.",
            )
        )

    for file in files:
        findings.extend(basic_file_findings(file))
        findings.extend(broken_local_links(file, project))

    findings.extend(conflict_findings(files))
    findings.sort(key=lambda item: ({"error": 0, "warning": 1, "info": 2}[item.severity], item.path, item.line or 0, item.code))

    return AuditResult(
        project=str(project),
        files=[file.relative_path for file in files],
        findings=findings,
    )


def result_status(result: AuditResult) -> str:
    if result.error_count:
        return "FAIL"
    if result.warning_count:
        return "WARN"
    return "PASS"


def exit_code_for(result: AuditResult, fail_level: str) -> int:
    if fail_level == "none":
        return 0
    if result.error_count:
        return 1
    if fail_level == "warning" and result.warning_count:
        return 1
    return 0


def render_markdown(result: AuditResult) -> str:
    lines = [
        "# Agent Rules Doctor Report",
        "",
        f"- Project: `{result.project}`",
        f"- Result: **{result_status(result)}**",
        f"- Instruction files found: {len(result.files)}",
        f"- Findings: {result.error_count} errors, {result.warning_count} warnings, {result.info_count} info",
        "",
    ]

    if result.files:
        lines.extend(["## Instruction Files", ""])
        for file in result.files:
            lines.append(f"- `{file}`")
        lines.append("")

    lines.extend(["## Findings", ""])
    if not result.findings:
        lines.extend(["No risky or stale agent instructions found by the current checks.", ""])
        return "\n".join(lines)

    for finding in result.findings:
        location = finding.path
        if finding.line:
            location += f":{finding.line}"
        lines.extend(
            [
                f"### {finding.severity.upper()} {finding.code}",
                "",
                f"- Location: `{location}`",
                f"- Problem: {finding.message}",
            ]
        )
        if finding.evidence:
            lines.append(f"- Evidence: `{finding.evidence}`")
        if finding.suggestion:
            lines.append(f"- Suggested fix: {finding.suggestion}")
        lines.append("")
    return "\n".join(lines)


def render_text(result: AuditResult) -> str:
    lines = [
        f"Agent Rules Doctor: {result_status(result)}",
        f"Project: {result.project}",
        f"Instruction files found: {len(result.files)}",
        f"Findings: {result.error_count} errors, {result.warning_count} warnings, {result.info_count} info",
        "",
    ]
    if result.files:
        lines.append("Files:")
        lines.extend(f"  - {file}" for file in result.files)
        lines.append("")
    if not result.findings:
        lines.append("No risky or stale agent instructions found by the current checks.")
        return "\n".join(lines)
    for finding in result.findings:
        location = finding.path
        if finding.line:
            location += f":{finding.line}"
        lines.append(f"[{finding.severity.upper()}] {finding.code} {location}")
        lines.append(f"  {finding.message}")
        if finding.evidence:
            lines.append(f"  Evidence: {finding.evidence}")
        if finding.suggestion:
            lines.append(f"  Fix: {finding.suggestion}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_json(result: AuditResult) -> str:
    payload = {
        "status": result_status(result),
        "project": result.project,
        "summary": {
            "files_found": len(result.files),
            "errors": result.error_count,
            "warnings": result.warning_count,
            "info": result.info_count,
        },
        "files": list(result.files),
        "findings": [asdict(finding) for finding in result.findings],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def make_portable(content: str, result: AuditResult, project_arg: str) -> str:
    project_label = Path(project_arg).as_posix()
    if project_label in {"", "."}:
        project_label = Path(result.project).name
    portable = content.replace(result.project, project_label)
    portable = portable.replace(str(Path.home()), "~")
    portable = portable.replace("\\", "/")
    portable = re.sub(r"(?<!:)//+", "/", portable)
    return portable


def write_output(content: str, output: Optional[Path]) -> None:
    if output is None:
        print(content)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content + ("\n" if not content.endswith("\n") else ""), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-rules-doctor",
        description="Audit AI coding agent instruction files for risky directives, conflicts, stale links, and missing verification guidance.",
    )
    parser.add_argument("--version", action="version", version=f"agent-rules-doctor {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Audit a local repository.")
    audit.add_argument("--project", default=".", help="Project directory to audit.")
    audit.add_argument("--format", choices=("text", "markdown", "json"), default="text", help="Output format.")
    audit.add_argument("--output", help="Write the report to a file instead of stdout.")
    audit.add_argument("--portable", action="store_true", help="Scrub local absolute paths from report output.")
    audit.add_argument(
        "--fail-level",
        choices=("error", "warning", "none"),
        default="error",
        help="Exit non-zero at this severity threshold.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "audit":
        try:
            result = audit_project(Path(args.project))
        except Exception as exc:
            print(f"agent-rules-doctor: {exc}", file=sys.stderr)
            return 2

        if args.format == "json":
            content = render_json(result)
        elif args.format == "markdown":
            content = render_markdown(result)
        else:
            content = render_text(result)

        if args.portable:
            content = make_portable(content, result, args.project)

        write_output(content, Path(args.output) if args.output else None)
        return exit_code_for(result, args.fail_level)

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
