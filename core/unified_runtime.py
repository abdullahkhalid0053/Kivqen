"""Unified runtime manager coordinating NUVOS, OpenJarvis, and FreeLLMAPI."""

from __future__ import annotations

import logging
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from typing import Any

import httpx

from config.settings import NuvosSettings

logger = logging.getLogger("nuvos.unified_runtime")

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(text: str) -> str:
    """Strip ANSI escape codes from CLI output."""
    return _ANSI_RE.sub("", text or "").strip()


def build_openjarvis_env(settings: NuvosSettings) -> dict[str, str]:
    """Build subprocess env pointing OpenJarvis engines (vllm/cloud) at FreeLLMAPI when configured."""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["NO_COLOR"] = "1"
    if settings.freellmapi_api_key:
        root = freellmapi_root_url(settings.freellmapi_base_url)
        if not env.get("OPENAI_API_KEY"):
            env["OPENAI_BASE_URL"] = f"{root}/v1"
            env["OPENAI_API_KEY"] = settings.freellmapi_api_key
        if not env.get("VLLM_API_KEY"):
            env["VLLM_HOST"] = root
            env["VLLM_API_KEY"] = settings.freellmapi_api_key
    return env


def resolve_node_executable() -> str:
    """Resolve the Node.js executable on PATH or the user-local install directory."""
    found = shutil.which("node")
    if found:
        return found
    candidate = Path.home() / "AppData" / "Local" / "Programs" / "nodejs" / "node.exe"
    if candidate.exists():
        return str(candidate)
    return "node"


def freellmapi_root_url(base_url: str) -> str:
    """Return the FreeLLMAPI root origin without a trailing /v1."""
    clean = (base_url or "http://localhost:3001/v1").strip().rstrip("/")
    if clean.lower().endswith("/v1"):
        return clean[:-3]
    return clean


class UnifiedRuntime:
    """Manages local FreeLLMAPI lifecycle and OpenJarvis readiness for NUVOS."""

    def __init__(self, settings: NuvosSettings) -> None:
        self.settings = settings
        self.last_freellmapi_online: bool = False

    def openjarvis_ready(self) -> bool:
        """Return True when both OpenJarvis CLI and its config.toml exist."""
        return (
            self.settings.openjarvis_executable.exists()
            and self.settings.openjarvis_config_path.exists()
        )

    def is_freellmapi_online(self, timeout: float = 2.0) -> bool:
        """Synchronously probe whether FreeLLMAPI is responding on its local port."""
        root = freellmapi_root_url(self.settings.freellmapi_base_url)
        url = f"{root}/v1/models?available=true"
        headers = (
            {"Authorization": f"Bearer {self.settings.freellmapi_api_key}"}
            if self.settings.freellmapi_api_key
            else {}
        )
        try:
            resp = httpx.get(url, headers=headers, timeout=timeout)
            ok = resp.status_code == 200
        except Exception:
            ok = False
        self.last_freellmapi_online = ok
        return ok

    def ensure_freellmapi_running(self, wait_seconds: float = 4.0) -> tuple[bool, str]:
        """Start local FreeLLMAPI in the background if offline and auto-start is enabled."""
        if self.is_freellmapi_online(timeout=1.5):
            return True, "FreeLLMAPI already online."
        if not self.settings.freellmapi_auto_start:
            return False, "FreeLLMAPI offline (auto-start disabled)."

        entry = self.settings.freellmapi_server_entry
        if not entry.exists():
            return False, f"FreeLLMAPI server entry not found at {entry}."

        node_exe = resolve_node_executable()
        env = dict(os.environ)
        env["NODE_ENV"] = "production"
        flags = 0
        if sys.platform == "win32":
            flags = (
                getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                | getattr(subprocess, "DETACHED_PROCESS", 0)
                | getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
        try:
            subprocess.Popen(
                [node_exe, str(entry)],
                cwd=str(self.settings.freellmapi_dir),
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=flags,
            )
        except Exception as exc:
            logger.warning("Failed to launch FreeLLMAPI daemon: %s", exc)
            return False, f"Failed to start FreeLLMAPI: {exc}"

        deadline = time.monotonic() + max(0.5, wait_seconds)
        while time.monotonic() < deadline:
            if self.is_freellmapi_online(timeout=1.0):
                return True, "Started local FreeLLMAPI router."
            time.sleep(0.35)
        return False, "Launched FreeLLMAPI; still warming up."

    def status_snapshot(self) -> dict[str, Any]:
        """Return non-blocking cached runtime status for UI telemetry."""
        return {
            "freellmapi_online": self.last_freellmapi_online,
            "openjarvis_ready": self.openjarvis_ready(),
            "openjarvis_config_exists": self.settings.openjarvis_config_path.exists(),
        }
