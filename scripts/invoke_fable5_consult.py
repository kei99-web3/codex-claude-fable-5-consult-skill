#!/usr/bin/env python3
"""Invoke Claude Fable 5 through Claude Code CLI with safer defaults."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable


MODEL_ALIASES = {
    "fable": "claude-fable-5",
    "fable-5": "claude-fable-5",
    "claude fable 5": "claude-fable-5",
    "claude-fable5": "claude-fable-5",
}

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
        description="Ask Claude Fable 5 through Claude Code CLI using a prompt file."
    )
    parser.add_argument("--prompt-file", required=True, help="UTF-8 prompt file to send.")
    parser.add_argument("--out-file", help="Path to save raw Claude output.")
    parser.add_argument("--model", default="claude-fable-5", help="Claude model name.")
    parser.add_argument(
        "--effort",
        default="max",
        choices=["low", "medium", "high", "xhigh", "max"],
        help="Claude Code effort level.",
    )
    parser.add_argument(
        "--max-budget-usd",
        default="0.75",
        help="Maximum USD budget for the Claude CLI call.",
    )
    parser.add_argument(
        "--output-format",
        default="json",
        choices=["json", "text"],
        help="Claude CLI output format.",
    )
    parser.add_argument(
        "--add-dir",
        action="append",
        default=[],
        help="Directory Claude may read when combined with allowed read tools.",
    )
    parser.add_argument(
        "--allowed-tools",
        action="append",
        default=[],
        help="Allowed Claude tools, repeatable or comma-separated, e.g. Read.",
    )
    parser.add_argument(
        "--keep-tools-enabled",
        action="store_true",
        help="Do not disable Claude tools when --allowed-tools is omitted.",
    )
    parser.add_argument(
        "--no-execute",
        action="store_true",
        help="Print invocation metadata without calling Claude.",
    )
    return parser.parse_args()


def normalize_model(model: str) -> str:
    stripped = model.strip()
    normalized = stripped.lower()
    alias_hit = normalized in MODEL_ALIASES
    resolved = MODEL_ALIASES.get(normalized, stripped)
    if alias_hit:
        print(
            f"warning: model '{model}' is not reliable in Claude Code CLI; "
            f"using '{resolved}'.",
            file=sys.stderr,
        )
    return resolved


def split_tools(values: Iterable[str]) -> list[str]:
    tools: list[str] = []
    for value in values:
        tools.extend(part.strip() for part in value.split(",") if part.strip())
    return tools


def read_prompt(path: Path) -> str:
    prompt = path.read_text(encoding="utf-8")
    if not prompt.strip():
        raise SystemExit(f"prompt file is empty: {path}")
    for pattern in SECRET_PATTERNS:
        if pattern.search(prompt):
            raise SystemExit(
                "prompt file appears to contain a secret-like value; "
                f"blocked by pattern: {pattern.pattern}"
            )
    return prompt


def ensure_parent(path: Path) -> None:
    if path.parent:
        path.parent.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, text: str) -> None:
    ensure_parent(path)
    path.write_text(text, encoding="utf-8", newline="\n")


def build_command(args: argparse.Namespace, model: str, allowed_tools: list[str]) -> list[str]:
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("Claude Code CLI was not found on PATH. Install/authenticate claude first.")

    command = [
        claude,
        "-p",
        "--model",
        model,
        "--effort",
        args.effort,
        "--max-budget-usd",
        str(args.max_budget_usd),
        "--output-format",
        args.output_format,
        "--permission-mode",
        "dontAsk",
        "--no-session-persistence",
    ]

    for directory in args.add_dir:
        command.extend(["--add-dir", str(Path(directory).expanduser().resolve())])

    if allowed_tools:
        command.extend(["--allowedTools", ",".join(allowed_tools)])
    elif not args.keep_tools_enabled:
        command.append("--tools=")

    return command


def save_sidecar_if_possible(out_file: Path, output: str) -> None:
    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        return

    result = data.get("result")
    if isinstance(result, str):
        sidecar = out_file.with_suffix(".md")
        write_text(sidecar, result)


def main() -> int:
    args = parse_args()
    prompt_file = Path(args.prompt_file).expanduser().resolve()
    prompt = read_prompt(prompt_file)
    model = normalize_model(args.model)
    allowed_tools = split_tools(args.allowed_tools)
    command = build_command(args, model, allowed_tools)

    metadata = {
        "prompt_file": str(prompt_file),
        "prompt_chars": len(prompt),
        "model": model,
        "effort": args.effort,
        "max_budget_usd": str(args.max_budget_usd),
        "output_format": args.output_format,
        "add_dir_count": len(args.add_dir),
        "allowed_tools": allowed_tools if allowed_tools else "(disabled)",
        "command_preview": [os.path.basename(command[0]), *command[1:]],
    }

    if args.no_execute:
        print(json.dumps(metadata, ensure_ascii=False, indent=2))
        return 0

    completed = subprocess.run(
        command,
        input=prompt,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )

    output = completed.stdout
    if args.out_file:
        out_file = Path(args.out_file).expanduser().resolve()
        write_text(out_file, output)
        if args.output_format == "json":
            save_sidecar_if_possible(out_file, output)
        print(f"saved Fable response to {out_file}")
        sidecar = out_file.with_suffix(".md")
        if sidecar.exists():
            print(f"saved extracted result to {sidecar}")
    else:
        print(output, end="")

    if completed.returncode != 0:
        return completed.returncode

    if args.output_format == "json":
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return 0
        if data.get("is_error"):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
