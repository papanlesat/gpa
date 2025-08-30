# Troubleshooting

## Installation
- PEP 668 error: Use a virtualenv.
- Missing `gentoolkit`: `emerge -av app-portage/gentoolkit`.
- Missing `git`: `emerge -av dev-vcs/git`.

## Runtime
- `gpa diag` shows `profile: unknown`: ensure Portage environment is set and `portageq envvar PROFILE_PATH` returns a path.
- Pretend shows no issues but merge fails later: check preserved-libs with `revdep-rebuild -p` and consider `@preserved-rebuild`.
- Overlays not detected: verify files under `/etc/portage/repos.conf`.

## Logs and state
- Inspect `~/.local/share/gpa/state.sqlite3` for runs/issues/plans.
- Use `sqlite3` to query tables when debugging.
