# Usage Guide

This guide covers common workflows.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Read-only analysis of @world
gpa fix --pretend --target @world
```

## Analyze a specific package

```bash
gpa fix --pretend --target dev-lang/python
```

## Reading the output
- Detected Issues: parsed from `emerge -p` with `--verbose-conflicts`.
- Top Plan: first ranked plan with proposed edits (append-only, per-package where possible).
- Emerge pretend output tail: last lines from the dry-run under a shadow config root.

## Where changes would go (not applied in MVP)
- `/etc/portage/package.use/<scope>`
- `/etc/portage/package.accept_keywords/<scope>`
- `/etc/portage/package.mask/<scope>`
- `/etc/portage/package.unmask/<scope>`
- `/etc/portage/package.license/<scope>`

## State and logs
- SQLite DB: `~/.local/share/gpa/state.sqlite3`
- Tables: sessions, facts, issues, plans, actions, runs

## Next: Applying changes (planned)
- Review diffs in TUI
- Approve plan
- Git branch under `/etc/portage` (e.g., `llm-fix/2025-08-29T12-00-00`)
- Apply edits and run `emerge -avuDN @world`
- Handle CONFIG_PROTECT via `dispatch-conf`
