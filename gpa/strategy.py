from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from .config import Config
from .parse import Issue


@dataclass
class Action:
    file: str  # package.use, package.accept_keywords, etc.
    op: str    # add|remove|change
    content: str
    target: str  # relative or full path


@dataclass
class Plan:
    rank: int
    rationale: str
    actions: List[Action]
    metrics: str = ""


def plan_from_issues(issues: Iterable[Issue], cfg: Config, arch: str = "amd64") -> List[Plan]:
    actions: List[Action] = []
    rationale_parts: List[str] = []

    # very naive seed heuristics; expand later
    for it in issues:
        if it.kind == "KEYWORD" and it.atom:
            actions.append(Action(
                file="package.accept_keywords/local",
                op="add",
                content=f"{it.atom} ~{arch}",
                target="/etc/portage/package.accept_keywords/local",
            ))
            rationale_parts.append(f"Allow unstable keyword for {it.atom} (scoped)")
        elif it.kind == "REQUIRED_USE" and it.atom:
            actions.append(Action(
                file="package.use/required_use",
                op="add",
                content=f"{it.atom} <set-required-flags>",
                target="/etc/portage/package.use/required_use",
            ))
            rationale_parts.append(f"Satisfy REQUIRED_USE for {it.atom}")
        elif it.kind == "BLOCKER" and it.atom:
            rationale_parts.append(f"Blocker detected near {it.atom} — consider deselect/removal of older slot")
        elif it.kind == "SLOT":
            rationale_parts.append("Resolve slot/subslot by selecting compatible versions or pin consumer")
        elif it.kind == "MASKED" and cfg.policy.allow_unmask:
            actions.append(Action(
                file="package.unmask/local",
                op="add",
                content=f"{it.atom or '# specify atom'}",
                target="/etc/portage/package.unmask/local",
            ))
            rationale_parts.append("Unmask requested atom per policy")

    rationale = "; ".join(rationale_parts) or "Baseline plan"
    if actions:
        return [Plan(rank=1, rationale=rationale, actions=actions)]
    return [Plan(rank=1, rationale=rationale, actions=[])]
