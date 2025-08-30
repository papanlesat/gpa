from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Tuple

from .config import Config, load_config
from .gitops import commit_all, diff, start_session_branch
from .parse import Issue, parse_issues
from .patches import apply_actions_to_tree
from .portage_io import PretendResult, pretend
from .profile import DeviceFacts, detect_facts, facts_json
from .store import DB, open_db
from .strategy import Plan, plan_from_issues
from .util import copy_tree, mktemp_tree


@dataclass
class Session:
    id: str
    target: str
    cfg: Config
    facts: DeviceFacts


def _persist_session(db: DB, session: Session):
    db.execute(
        "INSERT OR REPLACE INTO sessions(id, profile, arch, kernel, policy, mode) VALUES(?,?,?,?,?,?)",
        (
            session.id,
            session.facts.profile,
            session.facts.arch,
            session.facts.kernel,
            json.dumps(asdict(session.cfg.policy)),
            "pretend",
        ),
    )
    for k, v in asdict(session.facts).items():
        db.execute(
            "INSERT OR REPLACE INTO facts(session_id, key, value) VALUES(?,?,?)",
            (session.id, k, json.dumps(v) if not isinstance(v, str) else v),
        )


def start_session(target: str) -> Session:
    cfg = load_config()
    facts = detect_facts()
    sid = f"sess-{facts.arch}-{facts.profile.split('/')[-1]}-{target.replace('@','at-')}"
    session = Session(id=sid, target=target, cfg=cfg, facts=facts)
    db = open_db()
    _persist_session(db, session)
    db.close()
    return session


def discover_issues(target: str) -> List[Issue]:
    pr = pretend(target)
    text = pr.stdout + "\n" + pr.stderr
    issues = parse_issues(text)
    # persist a run without session linkage (linked during make_plans)
    db = open_db()
    db.execute(
        "INSERT INTO runs(session_id, cmd, stdout, stderr, exit_code, pretend) VALUES(?,?,?,?,?,1)",
        ("", f"emerge -p {target}", pr.stdout, pr.stderr, pr.code),
    )
    db.close()
    return issues


def make_plans(session: Session, issues: List[Issue]) -> List[Plan]:
    plans = plan_from_issues(issues, session.cfg, arch=session.facts.arch or "amd64")

    db = open_db()
    # link last run to this session (best-effort)
    db.execute(
        "UPDATE runs SET session_id=? WHERE id=(SELECT id FROM runs ORDER BY id DESC LIMIT 1)",
        (session.id,),
    )
    # store issues
    for it in issues:
        db.execute(
            "INSERT INTO issues(session_id, kind, atom, detail) VALUES(?,?,?,?)",
            (session.id, it.kind, it.atom or "", it.detail),
        )
    # store plans and actions
    for p in plans:
        cur = db.execute(
            "INSERT INTO plans(session_id, rank, rationale, metrics, selected) VALUES(?,?,?,?,0)",
            (session.id, p.rank, p.rationale, p.metrics),
        )
        plan_id = cur.lastrowid
        for a in p.actions:
            db.execute(
                "INSERT INTO actions(plan_id, file, op, content, target) VALUES(?,?,?,?,?)",
                (plan_id, a.file, a.op, a.content, a.target),
            )
    db.close()
    return plans


def simulate_with_plan(session: Session, plan: Plan) -> Tuple[PretendResult, Path]:
    shadow = mktemp_tree("gpa-shadow-")
    # mirror /etc/portage into shadow/config_root/etc/portage so PORTAGE_CONFIGROOT works
    config_root = shadow  # we treat shadow as a root containing etc/portage
    etcp = config_root / "etc/portage"
    etcp.mkdir(parents=True, exist_ok=True)
    copy_tree(Path(session.cfg.paths.etc_portage), etcp)

    # apply actions under shadow/etc/portage
    apply_actions_to_tree(plan.actions, etcp)

    # simulate
    pr = pretend(session.target, config_root=config_root)

    # persist simulation run
    db = open_db()
    db.execute(
        "INSERT INTO runs(session_id, cmd, stdout, stderr, exit_code, pretend) VALUES(?,?,?,?,?,1)",
        (
            session.id,
            f"PORTAGE_CONFIGROOT={config_root} emerge -p {session.target}",
            pr.stdout,
            pr.stderr,
            pr.code,
        ),
    )
    db.close()

    return pr, config_root


def apply_selected(session_id: str):
    # placeholder for an explicit apply flow; in MVP we simulate only
    pass
