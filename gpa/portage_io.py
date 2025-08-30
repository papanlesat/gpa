from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from .util import run, which

EMERGE = which("emerge", "/usr/bin/emerge")
PORTAGEQ = which("portageq", "/usr/bin/portageq")
EQUERY = which("equery", "/usr/bin/equery")
ESELECT = which("eselect", "/usr/bin/eselect")
REVDEP = which("revdep-rebuild", "/usr/bin/revdep-rebuild")

EMERGE_PRETEND = [
    EMERGE,
    "-pvuDN",
    "--with-bdeps=y",
    "--verbose-conflicts",
    "--backtrack=150",
]


@dataclass
class PretendResult:
    code: int
    stdout: str
    stderr: str


def pretend(target: str, config_root: Optional[Path] = None) -> PretendResult:
    env = os.environ.copy()
    if config_root:
        env["PORTAGE_CONFIGROOT"] = str(config_root)
    code, out, err = run([*EMERGE_PRETEND, target], env=env)
    return PretendResult(code, out, err)


def emerge_info() -> str:
    return run([EMERGE, "--info"])[1]


def portageq_envvar(var: str) -> str:
    return run([PORTAGEQ, "envvar", var])[1].strip()


def list_overlays(conf_dir: Path = Path("/etc/portage/repos.conf")) -> list[str]:
    if not conf_dir.exists():
        return []
    return [p.name for p in conf_dir.iterdir() if p.is_file()]


def preserved_libs_in(output: str) -> bool:
    return "@preserved-rebuild" in output or "preserved libs" in output
