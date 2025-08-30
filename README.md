# LLM Portage Agent (Gentoo)

Moderated assistant to analyze Portage resolver conflicts and propose minimal, reversible edits to /etc/portage. Local-first and safety-focused.

Status: MVP scaffold.

## Install (dev)

- Python 3.10+
- Use a virtualenv (PEP 668 on Gentoo forbids system pip installs)
- Gentoo packages: `app-portage/gentoolkit`, `dev-vcs/git`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
# Diagnose and propose fixes for @world (read-only dry-run by default)
gpa fix --pretend --target @world

# Analyze a specific atom
gpa fix --pretend --target dev-vcs/git

# Show detected device facts
gpa diag

# Show version
gpa version
```

Notes
- The apply flow is not implemented yet (MVP = simulate only). No writes to `/etc/portage` are made.
- A local SQLite state is stored at `~/.local/share/gpa/state.sqlite3` for audit/troubleshooting.

## Features (per SPEC-1)
- Device profiling via emerge/portageq/eselect
- Parse resolver conflicts
- Strategy engine to propose minimal edits
- Shadow config dry-run using PORTAGE_CONFIGROOT
- Git-manage /etc/portage diffs and rollback
- TUI flow (Textual) optional

## Config
~/.config/gpa/config.toml

```toml
[policy]
prefer_stable = true
max_changes = 10
allow_unmask = false
allow_toolchain = false

[llm]
provider = "none"
send_context = false
model = "llama3:instruct"
endpoint = "http://localhost:11434"

[tui]
enabled = true

[paths]
etc_portage = "/etc/portage"
repo_dir = "/etc/portage"
```

## Troubleshooting
- PEP 668 error when installing: use a virtualenv (`python3 -m venv .venv; source .venv/bin/activate`).
- Empty pretend output: ensure `emerge` is installed and accessible; try `gpa diag` to verify environment.
- Missing tools: install `gentoolkit` for `equery`/`revdep-rebuild` and `git` to manage `/etc/portage`.

## Docs
- Detailed usage: see `docs/USAGE.md`.
- Configuration reference: see `docs/CONFIG.md`.
- Troubleshooting: see `docs/TROUBLESHOOTING.md`.
- Contributing and doc style: see `CONTRIBUTING.md`.
