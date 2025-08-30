from __future__ import annotations

import typer
from rich import print

from .safety import Session, discover_issues, make_plans, start_session
from .tui import app as tui_app

app = typer.Typer(help="LLM-assisted Portage fixer (moderated)")


@app.command()
def version():
    from . import __version__
    print(__version__)


@app.command()
def diag():
    from .profile import detect_facts, facts_json
    print(facts_json(detect_facts()))


@app.command()
def fix(target: str = "@world", pretend: bool = True):
    session: Session = start_session(target)
    issues = discover_issues(target)
    plans = make_plans(session, issues)
    return tui_app.run(session, issues, plans, pretend)


@app.command()
def apply(session_id: str):
    print("Apply flow not implemented in MVP. Use --pretend to simulate.")


if __name__ == "__main__":
    app()
