from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import tomlkit

DEFAULT_CONFIG_PATH = Path.home() / ".config/gpa/config.toml"


@dataclass
class Policy:
    prefer_stable: bool = True
    max_changes: int = 10
    allow_unmask: bool = False
    allow_toolchain: bool = False


@dataclass
class LLM:
    provider: str = "none"  # none|ollama|cloud
    send_context: bool = False
    model: str = "llama3:instruct"
    endpoint: str = "http://localhost:11434"


@dataclass
class TUI:
    enabled: bool = True


@dataclass
class Paths:
    etc_portage: Path = Path("/etc/portage")
    repo_dir: Path = Path("/etc/portage")


@dataclass
class Config:
    policy: Policy = field(default_factory=Policy)
    llm: LLM = field(default_factory=LLM)
    tui: TUI = field(default_factory=TUI)
    paths: Paths = field(default_factory=Paths)


def load_config(path: Optional[Path] = None) -> Config:
    cfg_path = path or DEFAULT_CONFIG_PATH
    if not cfg_path.exists():
        return Config()
    data = tomlkit.parse(cfg_path.read_text())

    def get(section: str, key: str, default):
        return data.get(section, {}).get(key, default)

    return Config(
        policy=Policy(
            prefer_stable=bool(get("policy", "prefer_stable", True)),
            max_changes=int(get("policy", "max_changes", 10)),
            allow_unmask=bool(get("policy", "allow_unmask", False)),
            allow_toolchain=bool(get("policy", "allow_toolchain", False)),
        ),
        llm=LLM(
            provider=str(get("llm", "provider", "none")),
            send_context=bool(get("llm", "send_context", False)),
            model=str(get("llm", "model", "llama3:instruct")),
            endpoint=str(get("llm", "endpoint", "http://localhost:11434")),
        ),
        tui=TUI(enabled=bool(get("tui", "enabled", True))),
        paths=Paths(
            etc_portage=Path(str(get("paths", "etc_portage", "/etc/portage"))),
            repo_dir=Path(str(get("paths", "repo_dir", "/etc/portage"))),
        ),
    )
