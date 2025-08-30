from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, Tuple
import difflib


def run(cmd: Iterable[str], env: dict | None = None) -> Tuple[int, str, str]:
    p = subprocess.run(list(cmd), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    return p.returncode, p.stdout, p.stderr


def which(name: str, default: str | None = None) -> str:
    return shutil.which(name) or (default or name)


def mktemp_tree(prefix: str = "gpa-") -> Path:
    return Path(tempfile.mkdtemp(prefix=prefix))


def copy_tree(src: Path, dst: Path):
    if not src.exists():
        return
    shutil.copytree(src, dst, dirs_exist_ok=True)


def read_text_safe(path: Path) -> str:
    try:
        return path.read_text()
    except FileNotFoundError:
        return ""


def unified_diff(old: str, new: str, path: str) -> str:
    old_lines = old.splitlines(keepends=True)
    new_lines = new.splitlines(keepends=True)
    return "".join(difflib.unified_diff(old_lines, new_lines, fromfile=f"a/{path}", tofile=f"b/{path}"))
