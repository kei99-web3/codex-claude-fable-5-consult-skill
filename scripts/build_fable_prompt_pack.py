#!/usr/bin/env python3
"""Build a compact, token-conscious prompt pack for Claude Fable 5 review."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(
        r"(?i)\b(?:anthropic|openai|github|api|secret|token|password)[A-Z0-9_\- ]*"
        r"\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+=]{12,}"
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a compact Fable review prompt from selected context files."
    )
    parser.add_argument("--goal", help="Decision or question for Fable.")
    parser.add_argument("--goal-file", help="UTF-8 file containing the goal.")
    parser.add_argument(
        "--context-file",
        action="append",
        default=[],
        help="Context file to include. Repeat for multiple files.",
    )
    parser.add_argument("--out-file", required=True, help="Prompt pack output path.")
    parser.add_argument(
        "--max-chars-total",
        type=int,
        default=12000,
        help="Total context character budget, excluding instructions.",
    )
    parser.add_argument(
        "--max-chars-per-file",
        type=int,
        default=4000,
        help="Per-file character cap before head/tail truncation.",
    )
    parser.add_argument(
        "--language",
        default="Japanese Markdown",
        help="Requested output language/format for Fable.",
    )
    return parser.parse_args()


def read_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            raise SystemExit(
                f"secret-like value detected in {path}; blocked by pattern: {pattern.pattern}"
            )
    return text


def compact_text(text: str) -> str:
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    compacted: list[str] = []
    blank = False
    for line in lines:
        if not line.strip():
            if not blank:
                compacted.append("")
            blank = True
            continue
        compacted.append(line)
        blank = False
    return "\n".join(compacted).strip()


def fit_file(text: str, limit: int) -> tuple[str, bool]:
    if len(text) <= limit:
        return text, False
    if limit < 1000:
        return text[:limit], True

    head_size = int(limit * 0.65)
    tail_size = limit - head_size - 120
    head = text[:head_size].rstrip()
    tail = text[-tail_size:].lstrip()
    omitted = len(text) - len(head) - len(tail)
    marker = f"\n\n[... omitted {omitted} chars from the middle ...]\n\n"
    return f"{head}{marker}{tail}", True


def resolve_goal(args: argparse.Namespace) -> str:
    if args.goal_file:
        return compact_text(read_text(Path(args.goal_file).expanduser().resolve()))
    if args.goal:
        return args.goal.strip()
    raise SystemExit("provide --goal or --goal-file")


def main() -> int:
    args = parse_args()
    if args.max_chars_total <= 0 or args.max_chars_per_file <= 0:
        raise SystemExit("character limits must be positive")

    goal = resolve_goal(args)
    context_entries = [
        (Path(value).expanduser().resolve(), value.replace("\\", "/")) for value in args.context_file
    ]
    if not context_entries:
        raise SystemExit("provide at least one --context-file")

    remaining = args.max_chars_total
    sections: list[str] = []
    manifest: list[str] = []

    for path, display_path in context_entries:
        raw = read_text(path)
        compacted = compact_text(raw)
        file_limit = min(args.max_chars_per_file, remaining)
        if file_limit <= 0:
            manifest.append(f"- skipped: {display_path} (total budget exhausted)")
            continue

        fitted, truncated = fit_file(compacted, file_limit)
        remaining -= len(fitted)
        manifest.append(
            f"- {display_path} | original_chars={len(raw)} | compacted_chars={len(compacted)} "
            f"| included_chars={len(fitted)} | truncated={str(truncated).lower()}"
        )
        sections.append(f"## File: {display_path}\n\n{fitted}")

    prompt = f"""You are Claude Fable 5 acting as a senior external reviewer.

Objective:
{goal}

Review rules:
- Use only the context below.
- Do not invent unavailable data.
- Prefer concrete, falsifiable recommendations.
- Call out missing data and approval boundaries.
- Output {args.language}.

Context compression manifest:
{chr(10).join(manifest)}

Compressed context:
{chr(10).join(sections)}
"""

    out_path = Path(args.out_file).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(prompt, encoding="utf-8", newline="\n")
    print(f"wrote prompt pack to {out_path}")
    print(f"context_chars_included={args.max_chars_total - remaining}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
