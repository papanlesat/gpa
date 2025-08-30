from __future__ import annotations

from pathlib import Path
from typing import Iterable

from .strategy import Action


def apply_actions_to_tree(actions: Iterable[Action], config_root: Path):
    for a in actions:
        target = config_root / Path(a.file)
        target.parent.mkdir(parents=True, exist_ok=True)
        if a.op == "add":
            with open(target, "a", encoding="utf-8") as f:
                f.write(a.content.rstrip() + "\n")
        # more ops (remove/change) can be added later
