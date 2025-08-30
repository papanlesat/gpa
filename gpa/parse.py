from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Issue:
    kind: str  # MASKED, KEYWORD, REQUIRED_USE, BLOCKER, SLOT, CIRCULAR, PRESERVED
    atom: Optional[str]
    detail: str


ISSUE_PATTERNS = [
    ("BLOCKER", re.compile(r"^\s*\*\s*\(blocker\)\s*(?P<atom>[^\s]+)", re.I | re.M)),
    ("MASKED", re.compile(r"masked by (profile|keyword|missing keyword|package\.mask)", re.I)),
    ("KEYWORD", re.compile(r"keyword (unstable|missing|masked)", re.I)),
    ("REQUIRED_USE", re.compile(r"REQUIRED_USE", re.I)),
    ("SLOT", re.compile(r"slot conflict|sub-slot conflict", re.I)),
    ("CIRCULAR", re.compile(r"circular dependencies", re.I)),
    ("PRESERVED", re.compile(r"@preserved-rebuild|preserved libs", re.I)),
]


def parse_issues(text: str) -> List[Issue]:
    issues: List[Issue] = []
    lines = text.splitlines()
    blob = "\n".join(lines[-1000:])  # tail focus for performance

    for kind, rx in ISSUE_PATTERNS:
        for m in rx.finditer(blob):
            atom = m.groupdict().get("atom") if m.groupdict() else None
            # capture a small context snippet
            start = max(blob.rfind("\n", 0, max(m.start() - 200, 0)), 0)
            end = blob.find("\n", min(m.end() + 200, len(blob)))
            if end == -1:
                end = len(blob)
            detail = blob[start:end]
            issues.append(Issue(kind=kind, atom=atom, detail=detail))

    # de-duplicate by (kind, atom, detail)
    seen = set()
    unique: List[Issue] = []
    for it in issues:
        key = (it.kind, it.atom, it.detail)
        if key not in seen:
            seen.add(key)
            unique.append(it)
    return unique
