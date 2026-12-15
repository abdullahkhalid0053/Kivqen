"""Bidirectional OpenJarvis bridge for NUVOS (CLI, status telemetry & reverse tool dispatch)."""

from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
import re
import shutil
import time
from typing import Any, Awaitable, Callable

from config.settings import NuvosSettings

logger = logging.getLogger("nuvos.openjarvis_bridge")

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
SubprocessRunner = Callable[
    [list[str], dict[str, str], Path, float],
    Awaitable[tuple[int, str, str]],
]


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text or "").strip()


def truncate_text(text: str, limit: int = 2400) -> str:
    clean = (text or "").strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


def freellmapi_root_url(base_url: str) -> str:
    clean = (base_url or "http://localhost:3001/v1").strip().rstrip("/")
    if clean.lower().endswith("/v1"):
        return clean[:-3]
    return clean


def build_openjarvis_env(settings: NuvosSettings) -> dict[str, str]:
    """Build clean subprocess environment for OpenJarvis."""
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["NO_COLOR"] = "1"
    if settings.freellmapi_api_key and not env.get("OPENAI_API_KEY"):
        root = freellmapi_root_url(settings.freellmapi_base_url)
        env["OPENAI_BASE_URL"] = f"{root}/v1"
        env["OPENAI_API_KEY"] = settings.freellmapi_api_key
    return env


async def default_run_subprocess(
    cmd: list[str],
    env: dict[str, str],
    cwd: Path,
    timeout: float,
) -> tuple[int, str, str]:
    """Execute *cmd* directly without a shell and return (returncode, stdout, stderr)."""
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(cwd),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    return (
        int(proc.returncode or 0),
        strip_ansi(stdout_b.decode("utf-8", errors="replace")),
        strip_ansi(stderr_b.decode("utf-8", errors="replace")),
    )


class OpenJarvisBridge:
    """Discovers and runs OpenJarvis commands while caching lightweight UI status telemetry."""

    def __init__(
        self,
        settings: NuvosSettings,
        *,
        run_subprocess: SubprocessRunner | None = None,
    ) -> None:
        self.settings = settings
        self._runner = run_subprocess or default_run_subprocess
        self._cached_status: dict[str, Any] | None = None
        self._cached_at: float = 0.0

    @property
    def executable_path(self) -> Path | None:
        candidates = [
            self.settings.openjarvis_executable,
            self.settings.root_dir / "vendor" / "OpenJarvis" / ".venv" / "Scripts" / "jarvis.exe",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        which_bin = shutil.which("jarvis")
        return Path(which_bin) if which_bin else None

    @property
    def working_dir(self) -> Path:
        if self.settings.openjarvis_dir.exists():
            return self.settings.openjarvis_dir
        vendor_dir = self.settings.root_dir / "vendor" / "OpenJarvis"
        if vendor_dir.exists():
            return vendor_dir
        return self.settings.root_dir

    @property
    def is_available(self) -> bool:
        return self.executable_path is not None

    async def run_cli(
        self,
        args: list[str],
        *,
        timeout: float = 45.0,
        limit: int = 2400,
    ) -> tuple[int, str]:
        exe = self.executable_path
        if exe is None:
            return 1, f"OpenJarvis executable not found at {self.settings.openjarvis_executable}."
        try:
            rc, out, err = await self._runner(
                [str(exe), *args],
                build_openjarvis_env(self.settings),
                self.working_dir,
                timeout,
            )
        except asyncio.TimeoutError:
            return 1, f"OpenJarvis command timed out after {int(timeout)}s."
        except Exception as exc:
            return 1, f"Failed to run OpenJarvis: {exc}"
        combined = out or err
        if rc != 0 and out and err:
            combined = f"{out}\n{err}"
        return rc, truncate_text(combined or "(no output)", limit=limit)

    def get_status_snapshot(self) -> dict[str, Any]:
        """Return lightweight synchronous OpenJarvis status metadata for UI & web HUD."""
        now = time.monotonic()
        if self._cached_status is not None and (now - self._cached_at) < 30.0:
            return dict(self._cached_status)

        exe = self.executable_path
        available = exe is not None
        version = "offline"
        if available:
            pyproject = self.working_dir / "pyproject.toml"
            version = "ready"
            if pyproject.exists():
                version = "attached"

        snap = {
            "available": available,
            "executable": str(exe) if exe else "",
            "directory": str(self.working_dir),
            "engine": self.settings.openjarvis_engine,
            "model": self.settings.openjarvis_model,
            "repo": "https://github.com/open-jarvis/OpenJarvis",
            "status_label": f"OpenJarvis ({self.settings.openjarvis_engine})" if available else "OpenJarvis Offline",
            "version_hint": version,
        }
        self._cached_status = snap
        self._cached_at = now
        return dict(snap)
