"""Backend OpenUltron bridge for NUVOS (secret redaction, status discovery & local memory/engine helpers)."""

from __future__ import annotations

import logging
from pathlib import Path
import re
import shutil
import time
from typing import Any

from config.settings import NuvosSettings

logger = logging.getLogger("nuvos.openultron_bridge")

_SECRET_TOKEN_RE = re.compile(
    r"(AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z_-]{16,}|nvapi-[0-9A-Za-z_-]{16,}|"
    r"ghp_[0-9A-Za-z]{20,}|github_pat_[0-9A-Za-z_]{20,}|AKIA[0-9A-Z]{16})"
)
_JWT_RE = re.compile(r"eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}")
_KV_SECRET_RE = re.compile(
    r"(?i)(password|passcode|otp|one[- ]time[- ]code|pin code|cvv|secret key|api key|private key|bearer token)"
    r"[ \t]*(?:is|=|:)[ \t]*[^ \t,;]{3,}"
)
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_CARD_RE = re.compile(r"(?i)(card|visa|mastercard|amex|debit|credit|account number)")


def looks_secret(text: str) -> bool:
    """Return True if *text* contains credentials, OTPs, secrets, or payment card numbers."""
    s = str(text or "")
    if not s:
        return False
    if _SECRET_TOKEN_RE.search(s) or _JWT_RE.search(s) or _KV_SECRET_RE.search(s) or _SSN_RE.search(s):
        return True
    digits = re.sub(r"\D+", "", s)
    if 13 <= len(digits) <= 19 and _CARD_RE.search(s):
        return True
    return False


class OpenUltronBridge:
    """Discovers and surfaces OpenUltron local installation & backend capabilities for NUVOS."""

    REPO_URL = "https://github.com/codeWithNitish01/OpenUltron"

    def __init__(self, settings: NuvosSettings) -> None:
        self.settings = settings
        self._cached_status: dict[str, Any] | None = None
        self._cached_at: float = 0.0

    @property
    def working_dir(self) -> Path:
        candidates = [
            self.settings.openultron_dir,
            self.settings.root_dir / "vendor" / "OpenUltron",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return self.settings.openultron_dir

    @property
    def executable_path(self) -> Path | None:
        candidates = [
            self.working_dir / ".venv" / "Scripts" / "ultron.exe",
            self.working_dir / ".venv" / "bin" / "ultron",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        which_bin = shutil.which("ultron")
        return Path(which_bin) if which_bin else None

    @property
    def is_available(self) -> bool:
        base = self.working_dir
        return (base / "src" / "ultron").exists() or self.executable_path is not None

    def get_status_snapshot(self) -> dict[str, Any]:
        """Return lightweight OpenUltron backend attachment status."""
        now = time.monotonic()
        if self._cached_status is not None and (now - self._cached_at) < 30.0:
            return dict(self._cached_status)

        base = self.working_dir
        src_present = (base / "src" / "ultron").exists()
        exe = self.executable_path
        available = src_present or exe is not None
        snap = {
            "available": available,
            "executable": str(exe) if exe else "",
            "directory": str(base),
            "repo": self.REPO_URL,
            "memory_extractor": (base / "src" / "ultron" / "memory" / "extractor.py").exists(),
            "status_label": "OpenUltron Backend Attached" if available else "OpenUltron Offline",
        }
        self._cached_status = snap
        self._cached_at = now
        return dict(snap)
