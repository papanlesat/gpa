from __future__ import annotations

from rich.console import Console
from rich.panel import Panel

from ..parse import Issue
from ..strategy import Plan

console = Console()


def run(session, issues: list[Issue], plans: list[Plan], pretend: bool = True):
    console.print(Panel.fit("Gentoo Portage Agent (MVP)", title="GPA"))
    console.print(f"Session: {session.id}")
    console.print(f"Target: {session.target}")
    console.print("\n[bold]Detected Issues:[/bold]")
    if not issues:
        console.print("- none")
    for it in issues:
        console.print(f"- {it.kind}: {it.atom or ''}")

    if not plans:
        console.print("\nNo plans available.")
        return 0

    plan = plans[0]
    console.print("\n[bold]Top Plan:[/bold]", plan.rationale or "(no rationale)")
    for a in plan.actions:
        console.print(f"  -> {a.file}: {a.content}")

    if pretend:
        console.print("\nSimulating with shadow config...")
        from ..safety import simulate_with_plan

        pr, _ = simulate_with_plan(session, plan)
        console.print(Panel.fit("emerge pretend output tail"))
        tail = "\n".join(pr.stdout.splitlines()[-40:])
        console.print(tail)
        return pr.code

    console.print("\nApply flow is not implemented in MVP.")
    return 0
