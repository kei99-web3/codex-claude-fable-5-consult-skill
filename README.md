# Claude Fable 5 Consult Skill for Codex

A Codex skill for asking Claude Fable 5 for a second opinion through Claude Code CLI without fighting shell quoting, model aliases, UTF-8 prompts, cost caps, or output capture.

It is designed for review-style work: strategy reviews, implementation reviews, risk reviews, architecture reviews, and other high-stakes reasoning passes where Codex should ask Fable, then verify and apply the result locally.

## What It Solves

- Normalizes unreliable aliases like `fable` and `fable-5` to `claude-fable-5`.
- Sends UTF-8 prompt files through stdin instead of fragile inline shell prompts.
- Adds explicit `--max-budget-usd` cost caps.
- Saves raw JSON output and extracts the `result` field into a Markdown sidecar.
- Disables Claude tools by default, with optional read-only file review.
- Blocks obvious secret-like values before sending the prompt.

## Requirements

- Codex with local skills support.
- Claude Code CLI installed and authenticated.
- Access to `claude-fable-5` in Claude Code CLI.
- Python 3.9+ for the cross-platform script.

This repository was verified with Claude Code CLI `2.1.152`. Claude CLI flags can change, so rerun the no-cost preflight after CLI upgrades.

Claude model availability and pricing can change. Check Anthropic's current model and pricing docs before heavy use.

## Install

macOS/Linux:

```bash
git clone https://github.com/kei99-web3/codex-claude-fable-5-consult-skill.git \
  "$HOME/.codex/skills/claude-fable-5-consult"
```

Windows PowerShell:

```powershell
git clone https://github.com/kei99-web3/codex-claude-fable-5-consult-skill.git `
  "$env:USERPROFILE\.codex\skills\claude-fable-5-consult"
```

Then ask Codex:

```text
Use $claude-fable-5-consult to ask Claude Fable 5 for a second opinion on this plan.
```

## Manual Usage

Create a prompt file:

```bash
cp examples/fable_prompt_template.txt prompt.txt
```

Run a no-cost preflight:

```bash
python scripts/invoke_fable5_consult.py \
  --prompt-file ./prompt.txt \
  --out-file ./fable_response.json \
  --no-execute
```

Run a real Fable call:

```bash
python scripts/invoke_fable5_consult.py \
  --prompt-file ./prompt.txt \
  --out-file ./fable_response.json \
  --max-budget-usd 0.75
```

Read-only file review:

```bash
python scripts/invoke_fable5_consult.py \
  --prompt-file ./prompt.txt \
  --out-file ./fable_response.json \
  --add-dir /path/to/project \
  --allowed-tools Read \
  --max-budget-usd 1.00
```

The script accepts the friendly `--allowed-tools` flag and forwards it to Claude Code CLI's `--allowedTools` option.

Windows wrapper:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\invoke-fable5-consult.ps1 `
  -PromptFile .\prompt.txt `
  -OutFile .\fable_response.json `
  -MaxBudgetUsd 0.75
```

## Safety Notes

Fable output is a review artifact, not an automatic instruction to mutate systems. Let Codex verify the recommendation against local evidence before editing code, trading, deploying, posting, sending, or changing production settings.

Do not put secrets in the prompt file. The script blocks common secret-looking patterns, but it cannot guarantee complete data-loss prevention.

## License

MIT
