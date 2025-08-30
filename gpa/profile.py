from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict

from .portage_io import emerge_info, list_overlays, portageq_envvar


@dataclass
class DeviceFacts:
    arch: str
    profile: str
    kernel: str
    makeopts: str
    features: str
    python_targets: str
    python_single_target: str
    accept_keywords: str
    overlays: list[str]
    cpu: str
    memory_gb: float
    disk_gb_free: float


def _read_cpu() -> str:
    try:
        with open("/proc/cpuinfo", "r") as f:
            return next((l.split(":", 1)[1].strip() for l in f if "model name" in l), "unknown")
    except Exception:
        return "unknown"


def _mem_gb() -> float:
    try:
        with open("/proc/meminfo", "r") as f:
            for l in f:
                if l.startswith("MemTotal:"):
                    kb = float(l.split()[1])
                    return round(kb / 1024 / 1024, 2)
    except Exception:
        pass
    return 0.0


def _disk_free_gb(path: Path = Path("/")) -> float:
    st = os.statvfs(path)
    return round(st.f_bavail * st.f_frsize / 1024 / 1024 / 1024, 2)


def detect_facts() -> DeviceFacts:
    arch = portageq_envvar("ARCH") or "amd64"
    profile = portageq_envvar("PROFILE_PATH") or "unknown"
    kernel = portageq_envvar("KERNEL") or "linux"
    makeopts = portageq_envvar("MAKEOPTS")
    features = portageq_envvar("FEATURES")
    python_targets = portageq_envvar("PYTHON_TARGETS")
    python_single = portageq_envvar("PYTHON_SINGLE_TARGET")
    accept_keywords = portageq_envvar("ACCEPT_KEYWORDS")
    overlays = list_overlays()

    return DeviceFacts(
        arch=arch,
        profile=profile,
        kernel=kernel,
        makeopts=makeopts,
        features=features,
        python_targets=python_targets,
        python_single_target=python_single,
        accept_keywords=accept_keywords,
        overlays=overlays,
        cpu=_read_cpu(),
        memory_gb=_mem_gb(),
        disk_gb_free=_disk_free_gb(),
    )


def facts_json(facts: DeviceFacts) -> str:
    return json.dumps(asdict(facts), indent=2)
