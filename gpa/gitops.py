from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from git import Repo


def ensure_repo(path: Path) -> Repo:
    if (path / ".git").exists():
        return Repo(str(path))
    repo = Repo.init(str(path))
    if repo.is_dirty(untracked_files=True):
        repo.index.add(["."])
        repo.index.commit("Init /etc/portage tracking")
    return repo


def start_session_branch(repo_dir: Path, prefix: str = "llm-fix") -> str:
    repo = ensure_repo(repo_dir)
    branch = f"{prefix}/{datetime.now().strftime('%Y-%m-%dT%H-%M-%S')}"
    repo.git.checkout("-b", branch)
    return branch


def commit_all(repo_dir: Path, message: str):
    repo = Repo(str(repo_dir))
    repo.git.add(A=True)
    if repo.is_dirty(untracked_files=True):
        repo.index.commit(message)


def diff(repo_dir: Path) -> str:
    repo = Repo(str(repo_dir))
    return repo.git.diff()
