"""EarthGlide (Skydive-style) Windows computer-use bridge for NUVOS.

Owner-only desktop control engine supporting:
1. Native Rust binary discovery (`earthglide-cli.exe` / `EarthGlide.exe`) if built.
2. Built-in Windows-native Python fallback engine using UI Automation (numbered
   controls `#1`, `#2`, ...), `capture_screen_png_bytes`, `pynput`, and Win32 APIs.

Strictly enforces EarthGlide-style safety guardrails:
- Hard-blocks password fields, credential/secret strings (`looks_secret`),
  off-limits apps (password managers), UAC prompts, and CAPTCHAs.
- Requires explicit owner confirmation for send, delete, pay/purchase, format,
  uninstall, closing apps, and pressing Enter inside chat/messaging windows.
"""

from __future__ import annotations

import ctypes
from dataclasses import dataclass, field
import json
import logging
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
from typing import Any

from config.settings import NuvosSettings
from core.openultron_bridge import looks_secret
from tools.vision_tools import capture_screen_png_bytes

logger = logging.getLogger("nuvos.earthglide_bridge")

_UAC_MARKERS = (
    "user account control",
    "consent.exe",
    "do you want to allow this app to make changes",
    "administrator permission",
)
_CAPTCHA_MARKERS = (
    "captcha",
    "recaptcha",
    "hcaptcha",
    "turnstile",
    "verify you are human",
    "i am not a robot",
    "are you a robot",
)
_CHAT_WINDOW_MARKERS = (
    "whatsapp",
    "telegram",
    "discord",
    "slack",
    "teams",
    "signal",
    "messenger",
    "messages",
    "sms",
    "outlook",
    "gmail",
    "mail",
)
_RISKY_ACTION_RE = re.compile(
    r"(?i)\b("
    r"send|submit|delete|remove|erase|trash|empty recycle|pay|purchase|buy|checkout|"
    r"transfer|wire|format|uninstall|wipe|factory reset|close app|alt\+f4|quit|exit"
    r")\b"
)
_PASSWORD_FIELD_RE = re.compile(r"(?i)\b(password|passcode|pin|otp|cvv|secret|token)\b")

_MOD_MAP = {
    "ctrl": "ctrl",
    "control": "ctrl",
    "alt": "alt",
    "shift": "shift",
    "win": "cmd",
    "windows": "cmd",
    "meta": "cmd",
    "cmd": "cmd",
}

_UIA_OBSERVE_SCRIPT = r"""
$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class EgWin32 {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
"@
$hwnd = [EgWin32]::GetForegroundWindow()
$title = ""
$procName = ""
$controls = @()
if ($hwnd -ne [IntPtr]::Zero) {
    $root = [System.Windows.Automation.AutomationElement]::FromHandle($hwnd)
    if ($root -ne $null) {
        $title = $root.Current.Name
        try {
            $pidVal = $root.Current.ProcessId
            $p = Get-Process -Id $pidVal -ErrorAction SilentlyContinue
            if ($p -ne $null) { $procName = $p.ProcessName }
        } catch {}
        $cond = [System.Windows.Automation.Condition]::TrueCondition
        $items = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond)
        $wanted = @(
            'Button','Edit','Document','MenuItem','Hyperlink','CheckBox',
            'RadioButton','ComboBox','ListItem','TabItem','TreeItem','SplitButton'
        )
        $idx = 1
        foreach ($el in $items) {
            if ($idx -gt 60) { break }
            try {
                if ($el.Current.IsOffscreen) { continue }
                $ct = $el.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''
                if ($wanted -notcontains $ct) { continue }
                $name = ($el.Current.Name -replace '\s+', ' ').Trim()
                $isPwd = [bool]$el.Current.IsPassword
                $rect = $el.Current.BoundingRectangle
                if ($rect.IsEmpty -or $rect.Width -le 0 -or $rect.Height -le 0) { continue }
                $cx = [int]($rect.Left + ($rect.Width / 2))
                $cy = [int]($rect.Top + ($rect.Height / 2))
                $controls += [PSCustomObject]@{
                    id = $idx
                    name = $name
                    type = $ct
                    is_password = $isPwd
                    x = $cx
                    y = $cy
                    left = [int]$rect.Left
                    top = [int]$rect.Top
                    width = [int]$rect.Width
                    height = [int]$rect.Height
                    automation_id = [string]$el.Current.AutomationId
                }
                $idx++
            } catch {}
        }
    }
}
[PSCustomObject]@{
    window_title = [string]$title
    process_name = [string]$procName
    controls = $controls
} | ConvertTo-Json -Depth 4 -Compress
"""


@dataclass(frozen=True)
class GuardDecision:
    """Result of EarthGlide safety guardrail evaluation."""

    allowed: bool
    blocked: bool = False
    needs_confirmation: bool = False
    reason: str = ""
    category: str = "safe"


@dataclass
class EarthGlideObservation:
    """Snapshot of the active Windows window and numbered UIA controls."""

    window_title: str = ""
    process_name: str = ""
    controls: list[dict[str, Any]] = field(default_factory=list)
    screenshot_bytes: bytes | None = None
    observed_at: float = 0.0
    error: str = ""

    def format_control_list(self, limit: int = 30) -> str:
        lines: list[str] = []
        for ctrl in self.controls[:limit]:
            cid = ctrl.get("id")
            cname = (ctrl.get("name") or "").strip() or "(unlabelled)"
            ctype = ctrl.get("type") or "Control"
            pwd_tag = " [PASSWORD]" if ctrl.get("is_password") else ""
            lines.append(f"#{cid} {cname} ({ctype}){pwd_tag}")
        return "\n".join(lines)


class EarthGlideBridge:
    """Owner-only EarthGlide / Skydive desktop automation bridge."""

    REPO_URL = "https://github.com/shandilyaswagat/EarthGlide"

    _INSTANT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
        ("scroll_down", re.compile(r"(?i)\b(scroll\s+down|page\s+down|go\s+down|down\s+a\s+bit)\b")),
        ("scroll_up", re.compile(r"(?i)\b(scroll\s+up|page\s+up|go\s+up|up\s+a\s+bit)\b")),
        ("close_tab", re.compile(r"(?i)\bclose\s+(this\s+)?tab\b")),
        ("new_tab", re.compile(r"(?i)\b(new|open)\s+tab\b")),
        ("next_tab", re.compile(r"(?i)\bnext\s+tab\b")),
        ("prev_tab", re.compile(r"(?i)\b(previous|prev)\s+tab\b")),
        ("zoom_in", re.compile(r"(?i)\bzoom\s+in\b")),
        ("zoom_out", re.compile(r"(?i)\bzoom\s+out\b")),
        ("zoom_reset", re.compile(r"(?i)\b(reset\s+zoom|actual\s+size)\b")),
        ("go_back", re.compile(r"(?i)\b(go\s+back|navigate\s+back)\b")),
        ("refresh", re.compile(r"(?i)\b(refresh|reload)(\s+page)?\b")),
        ("copy", re.compile(r"(?i)^copy(\s+that|\s+this|\s+selection)?$")),
        ("paste", re.compile(r"(?i)^paste(\s+that|\s+this|\s+it)?$")),
        ("screenshot", re.compile(r"(?i)\b(take\s+a?\s*screenshot|screenshot)\b")),
        ("lock_screen", re.compile(r"(?i)\block\s+(the\s+)?(screen|pc|computer|laptop)\b")),
    )

    def __init__(self, settings: NuvosSettings) -> None:
        self.settings = settings
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._last_observation: EarthGlideObservation | None = None
        self._last_task: str = ""
        self._last_mode: str = "act"
        self._last_run_at: float = 0.0
        self._tasks_run: int = 0
        self._blocked_count: int = 0
        self._native_cli: Path | None = None
        self._native_gui: Path | None = None
        self._refresh_binary_discovery()

    @property
    def repo_dir(self) -> Path:
        return self.settings.earthglide_dir

    @property
    def repo_present(self) -> bool:
        return self.repo_dir.exists() and (self.repo_dir / "README.md").exists()

    def _refresh_binary_discovery(self) -> None:
        candidates_cli = [
            shutil.which("earthglide-cli"),
            shutil.which("earthglide-cli.exe"),
            str(self.repo_dir / "app" / "src-tauri" / "target" / "release" / "earthglide-cli.exe"),
            str(self.repo_dir / "target" / "release" / "earthglide-cli.exe"),
        ]
        self._native_cli = next(
            (Path(c) for c in candidates_cli if c and Path(c).exists()), None
        )
        candidates_gui = [
            shutil.which("EarthGlide.exe"),
            str(self.repo_dir / "app" / "src-tauri" / "target" / "release" / "EarthGlide.exe"),
            str(Path.home() / "AppData" / "Local" / "EarthGlide" / "EarthGlide.exe"),
        ]
        self._native_gui = next(
            (Path(c) for c in candidates_gui if c and Path(c).exists()), None
        )

    @property
    def engine_mode(self) -> str:
        self._refresh_binary_discovery()
        if self._native_cli is not None or self._native_gui is not None:
            return "native-rust"
        return "windows-native-python"

    def get_status_snapshot(self) -> dict[str, Any]:
        mode = self.engine_mode
        return {
            "ok": True,
            "repo_url": self.REPO_URL,
            "repo_present": self.repo_present,
            "repo_dir": str(self.repo_dir),
            "engine": mode,
            "native_cli": str(self._native_cli) if self._native_cli else "",
            "native_gui": str(self._native_gui) if self._native_gui else "",
            "stopped": self._stop_event.is_set(),
            "off_limits_apps": list(self.settings.earthglide_off_limits_apps),
            "modes": ["act", "preview", "teach"],
            "instant_commands": [name for name, _ in self._INSTANT_PATTERNS],
            "tasks_run": self._tasks_run,
            "blocked_actions": self._blocked_count,
            "last_task": self._last_task,
            "last_mode": self._last_mode,
        }

    def stop(self) -> str:
        """Immediately signal any active EarthGlide task to halt."""
        self._stop_event.set()
        logger.info("EarthGlide stop requested.")
        return "EarthGlide stopped."

    def _reset_stop(self) -> None:
        self._stop_event.clear()

    def _is_off_limits_app(self, window_title: str, process_name: str) -> str | None:
        hay = f"{window_title} {process_name}".lower()
        for app_name in self.settings.earthglide_off_limits_apps:
            token = app_name.strip().lower()
            if token and token in hay:
                return app_name
        return None

    @staticmethod
    def _is_chat_window(window_title: str, process_name: str) -> bool:
        hay = f"{window_title} {process_name}".lower()
        return any(m in hay for m in _CHAT_WINDOW_MARKERS)

    def guard_action(
        self,
        action_kind: str,
        *,
        window_title: str = "",
        process_name: str = "",
        control_name: str = "",
        is_password: bool = False,
        text: str = "",
        keys: str = "",
        press_enter: bool = False,
        confirmed: bool = False,
    ) -> GuardDecision:
        """Apply EarthGlide hard-blocks and confirmation gates before any UI action."""
        hay_win = f"{window_title} {process_name}".lower()
        hay_all = f"{window_title} {process_name} {control_name} {text} {keys}".lower()

        # 1. Hard-block off-limits apps (password managers, etc.)
        off_limits = self._is_off_limits_app(window_title, process_name)
        if off_limits:
            self._blocked_count += 1
            return GuardDecision(
                allowed=False,
                blocked=True,
                category="off_limits_app",
                reason=f"Blocked: '{off_limits}' is in EarthGlide off-limits apps.",
            )

        # 2. Hard-block UAC / admin consent dialogs
        if any(marker in hay_win for marker in _UAC_MARKERS):
            self._blocked_count += 1
            return GuardDecision(
                allowed=False,
                blocked=True,
                category="uac_prompt",
                reason="Blocked: EarthGlide will not interact with Windows UAC/admin prompts.",
            )

        # 3. Hard-block CAPTCHAs / anti-bot gates
        if any(marker in hay_all for marker in _CAPTCHA_MARKERS):
            self._blocked_count += 1
            return GuardDecision(
                allowed=False,
                blocked=True,
                category="captcha",
                reason="Blocked: EarthGlide will not solve or bypass CAPTCHAs.",
            )

        # 4. Hard-block password fields or secret/card/credential strings
        if is_password or (
            action_kind == "type" and _PASSWORD_FIELD_RE.search(control_name or "")
        ):
            self._blocked_count += 1
            return GuardDecision(
                allowed=False,
                blocked=True,
                category="password_field",
                reason="Blocked: EarthGlide never types into password or OTP fields.",
            )

        if text and looks_secret(text):
            self._blocked_count += 1
            return GuardDecision(
                allowed=False,
                blocked=True,
                category="secret_text",
                reason="Blocked: EarthGlide detected sensitive credentials, OTP, or card data.",
            )

        # 5. Confirmation gate for Enter inside chat/messaging windows
        is_enter = press_enter or (
            action_kind == "shortcut" and "enter" in (keys or "").lower()
        )
        if is_enter and self._is_chat_window(window_title, process_name):
            if not confirmed:
                return GuardDecision(
                    allowed=False,
                    needs_confirmation=True,
                    category="chat_enter",
                    reason=(
                        f"Pressing Enter in '{window_title or process_name}' may send a message. "
                        "Ask the owner to confirm first."
                    ),
                )

        # 6. Confirmation gate for risky actions (send, delete, pay, format, uninstall, close app)
        action_target = f"{control_name} {keys}".strip()
        if action_kind in {"click", "shortcut"} and _RISKY_ACTION_RE.search(action_target):
            if not confirmed:
                return GuardDecision(
                    allowed=False,
                    needs_confirmation=True,
                    category="risky_action",
                    reason=(
                        f"Risky action '{action_target}' in '{window_title or 'active window'}' "
                        "requires owner confirmation."
                    ),
                )

        return GuardDecision(allowed=True, category="safe", reason="Allowed.")

    def observe_screen(self, include_screenshot: bool = True) -> EarthGlideObservation:
        """Inspect active Windows window controls via UI Automation + optional screenshot."""
        obs = EarthGlideObservation(observed_at=time.time())
        if sys.platform == "win32":
            try:
                proc = subprocess.run(
                    ["powershell", "-NoProfile", "-NonInteractive", "-Command", _UIA_OBSERVE_SCRIPT],
                    capture_output=True,
                    text=True,
                    timeout=8,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                raw = (proc.stdout or "").strip()
                if raw:
                    data = json.loads(raw)
                    obs.window_title = str(data.get("window_title") or "")
                    obs.process_name = str(data.get("process_name") or "")
                    ctrls = data.get("controls") or []
                    if isinstance(ctrls, dict):
                        ctrls = [ctrls]
                    obs.controls = [c for c in ctrls if isinstance(c, dict)]
            except Exception as exc:
                obs.error = str(exc)
                logger.debug("EarthGlide UIA observe warning: %s", exc)
        else:
            obs.error = "UI Automation observation is only available on Windows."

        off_limits = self._is_off_limits_app(obs.window_title, obs.process_name)
        if off_limits:
            obs.controls = []
            obs.screenshot_bytes = None
            obs.error = f"Screen redacted: off-limits app '{off_limits}' is active."
            with self._lock:
                self._last_observation = obs
            return obs

        if include_screenshot:
            try:
                obs.screenshot_bytes = capture_screen_png_bytes(max_width=1280)
            except Exception as exc:
                logger.debug("EarthGlide screenshot warning: %s", exc)

        with self._lock:
            self._last_observation = obs
        return obs

    def match_instant_command(self, task: str) -> str | None:
        """Return the instant command name if *task* matches a zero-latency action."""
        clean = (task or "").strip()
        if not clean:
            return None
        for name, pattern in self._INSTANT_PATTERNS:
            if pattern.search(clean):
                return name
        return None

    def _run_instant_command(self, cmd_name: str, obs: EarthGlideObservation) -> dict[str, Any]:
        if cmd_name == "lock_screen":
            if sys.platform == "win32":
                ctypes.windll.user32.LockWorkStation()
                return {"ok": True, "command": cmd_name, "message": "Locked the screen."}
            return {"ok": False, "command": cmd_name, "message": "Lock screen is Windows-only."}

        if cmd_name == "screenshot":
            img = obs.screenshot_bytes or capture_screen_png_bytes(max_width=1600)
            return {
                "ok": bool(img),
                "command": cmd_name,
                "bytes": len(img) if img else 0,
                "message": f"Captured screenshot ({len(img)} bytes)." if img else "Screenshot failed.",
            }

        shortcut_map = {
            "close_tab": "ctrl+w",
            "new_tab": "ctrl+t",
            "next_tab": "ctrl+tab",
            "prev_tab": "ctrl+shift+tab",
            "zoom_in": "ctrl+equal",
            "zoom_out": "ctrl+minus",
            "zoom_reset": "ctrl+0",
            "go_back": "alt+left",
            "refresh": "ctrl+r",
            "copy": "ctrl+c",
            "paste": "ctrl+v",
        }
        if cmd_name in shortcut_map:
            return self.press_shortcut(shortcut_map[cmd_name], confirmed=True, _obs=obs)

        if cmd_name in {"scroll_down", "scroll_up"}:
            try:
                from pynput.mouse import Controller as MouseController

                mouse = MouseController()
                delta = -5 if cmd_name == "scroll_down" else 5
                mouse.scroll(0, delta)
                return {
                    "ok": True,
                    "command": cmd_name,
                    "message": "Scrolled down." if delta < 0 else "Scrolled up.",
                }
            except Exception as exc:
                return {"ok": False, "command": cmd_name, "error": str(exc)}

        return {"ok": False, "command": cmd_name, "error": "Unsupported instant command."}

    def click_control(
        self,
        control_id: int | None = None,
        expected_name: str = "",
        *,
        button: str = "left",
        double: bool = False,
        confirmed: bool = False,
        _obs: EarthGlideObservation | None = None,
    ) -> dict[str, Any]:
        """Click a numbered UIA control after verifying its name and safety rules."""
        obs = _obs or self.observe_screen(include_screenshot=False)
        if not obs.controls:
            return {"ok": False, "error": obs.error or "No visible UI controls found."}

        target: dict[str, Any] | None = None
        if control_id is not None:
            for c in obs.controls:
                if int(c.get("id", -1)) == int(control_id):
                    target = c
                    break
            if target is None:
                return {"ok": False, "error": f"Control #{control_id} not found on current screen."}
            if expected_name:
                actual = str(target.get("name") or "").strip().lower()
                exp = expected_name.strip().lower()
                if exp not in actual and actual not in exp:
                    return {
                        "ok": False,
                        "error": (
                            f"Control mismatch for #{control_id}: expected '{expected_name}', "
                            f"saw '{target.get('name')}'. Re-observe before clicking."
                        ),
                    }
        elif expected_name:
            exp = expected_name.strip().lower()
            for c in obs.controls:
                if exp in str(c.get("name") or "").strip().lower():
                    target = c
                    break
            if target is None:
                return {"ok": False, "error": f"No control matching '{expected_name}' found."}
        else:
            return {"ok": False, "error": "Provide either control_id or expected_name."}

        decision = self.guard_action(
            "click",
            window_title=obs.window_title,
            process_name=obs.process_name,
            control_name=str(target.get("name") or ""),
            is_password=bool(target.get("is_password")),
            confirmed=confirmed,
        )
        if not decision.allowed:
            return {
                "ok": False,
                "blocked": decision.blocked,
                "needs_confirmation": decision.needs_confirmation,
                "category": decision.category,
                "error": decision.reason,
            }

        x = int(target.get("x", 0))
        y = int(target.get("y", 0))
        try:
            from pynput.mouse import Button, Controller as MouseController

            mouse = MouseController()
            mouse.position = (x, y)
            btn = Button.right if button.lower() == "right" else Button.left
            mouse.click(btn, 2 if double else 1)
            return {
                "ok": True,
                "control_id": target.get("id"),
                "name": target.get("name"),
                "x": x,
                "y": y,
                "window": obs.window_title,
            }
        except Exception as exc:
            return {"ok": False, "error": f"Click failed: {exc}"}

    def type_text(
        self,
        text: str,
        *,
        control_id: int | None = None,
        press_enter: bool = False,
        confirmed: bool = False,
        _obs: EarthGlideObservation | None = None,
    ) -> dict[str, Any]:
        """Type text after checking password fields, secrets, and chat-window Enter."""
        obs = _obs or self.observe_screen(include_screenshot=False)
        target_name = ""
        is_pwd = False
        target_ctrl: dict[str, Any] | None = None
        if control_id is not None:
            for c in obs.controls:
                if int(c.get("id", -1)) == int(control_id):
                    target_ctrl = c
                    target_name = str(c.get("name") or "")
                    is_pwd = bool(c.get("is_password"))
                    break

        decision = self.guard_action(
            "type",
            window_title=obs.window_title,
            process_name=obs.process_name,
            control_name=target_name,
            is_password=is_pwd,
            text=text,
            press_enter=press_enter,
            confirmed=confirmed,
        )
        if not decision.allowed:
            return {
                "ok": False,
                "blocked": decision.blocked,
                "needs_confirmation": decision.needs_confirmation,
                "category": decision.category,
                "error": decision.reason,
            }

        try:
            if target_ctrl is not None:
                self.click_control(
                    control_id=int(target_ctrl["id"]),
                    confirmed=True,
                    _obs=obs,
                )
            from pynput.keyboard import Controller as KeyController, Key

            kb = KeyController()
            kb.type(text)
            if press_enter:
                kb.press(Key.enter)
                kb.release(Key.enter)
            return {
                "ok": True,
                "typed_chars": len(text),
                "pressed_enter": press_enter,
                "window": obs.window_title,
            }
        except Exception as exc:
            return {"ok": False, "error": f"Typing failed: {exc}"}

    def press_shortcut(
        self,
        keys: str,
        *,
        confirmed: bool = False,
        _obs: EarthGlideObservation | None = None,
    ) -> dict[str, Any]:
        """Press a keyboard shortcut such as `ctrl+w`, `alt+tab`, or `ctrl+shift+t`."""
        obs = _obs or self.observe_screen(include_screenshot=False)
        clean_keys = (keys or "").strip().lower()
        if not clean_keys:
            return {"ok": False, "error": "Shortcut keys are required."}

        decision = self.guard_action(
            "shortcut",
            window_title=obs.window_title,
            process_name=obs.process_name,
            keys=clean_keys,
            confirmed=confirmed,
        )
        if not decision.allowed:
            return {
                "ok": False,
                "blocked": decision.blocked,
                "needs_confirmation": decision.needs_confirmation,
                "category": decision.category,
                "error": decision.reason,
            }

        parts = [p.strip() for p in re.split(r"[+\s]+", clean_keys) if p.strip()]
        try:
            from pynput.keyboard import Controller as KeyController, Key

            special = {
                "ctrl": Key.ctrl,
                "control": Key.ctrl,
                "alt": Key.alt,
                "shift": Key.shift,
                "win": Key.cmd,
                "windows": Key.cmd,
                "cmd": Key.cmd,
                "enter": Key.enter,
                "return": Key.enter,
                "tab": Key.tab,
                "esc": Key.esc,
                "escape": Key.esc,
                "space": Key.space,
                "backspace": Key.backspace,
                "delete": Key.delete,
                "left": Key.left,
                "right": Key.right,
                "up": Key.up,
                "down": Key.down,
                "equal": "=",
                "minus": "-",
            }
            kb = KeyController()
            resolved = [special.get(p, p) for p in parts]
            for k in resolved:
                kb.press(k)
            for k in reversed(resolved):
                kb.release(k)
            return {"ok": True, "shortcut": clean_keys, "window": obs.window_title}
        except Exception as exc:
            return {"ok": False, "error": f"Shortcut failed: {exc}"}

    def run_task(
        self,
        task: str,
        *,
        mode: str = "act",
        max_steps: int = 6,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        """Execute an EarthGlide desktop task in `act`, `preview`, or `teach` mode."""
        clean_task = (task or "").strip()
        if not clean_task:
            return {"ok": False, "error": "Task description is required."}

        clean_mode = (mode or "act").strip().lower()
        if clean_mode not in {"act", "preview", "teach"}:
            clean_mode = "act"

        self._reset_stop()
        with self._lock:
            self._last_task = clean_task
            self._last_mode = clean_mode
            self._last_run_at = time.time()
            self._tasks_run += 1

        if self._stop_event.is_set():
            return {"ok": False, "stopped": True, "error": "EarthGlide task stopped."}

        # Observe current active window first (fast UIA + redaction check)
        obs = self.observe_screen(include_screenshot=(clean_mode != "act" or True))
        if self._stop_event.is_set():
            return {"ok": False, "stopped": True, "error": "EarthGlide task stopped."}

        if obs.error and "off-limits" in obs.error.lower():
            return {"ok": False, "blocked": True, "error": obs.error}

        # Check task-level guardrails (e.g. secret text or CAPTCHA mention)
        task_guard = self.guard_action(
            "click",
            window_title=obs.window_title,
            process_name=obs.process_name,
            control_name=clean_task,
            text=clean_task,
            confirmed=confirmed,
        )
        if task_guard.blocked:
            return {
                "ok": False,
                "blocked": True,
                "category": task_guard.category,
                "error": task_guard.reason,
            }

        instant_cmd = self.match_instant_command(clean_task)

        # Preview & Teach modes NEVER execute mutations — they return plan / guidance.
        if clean_mode == "preview":
            plan_steps: list[str] = []
            if instant_cmd:
                plan_steps.append(f"Execute instant command '{instant_cmd}' on '{obs.window_title or 'active window'}'.")
            else:
                plan_steps.append(f"Inspect '{obs.window_title or 'active window'}' ({len(obs.controls)} UI controls detected).")
                plan_steps.append(f"Match target control for task: {clean_task}")
                plan_steps.append("Apply EarthGlide safety checks and execute step-by-step (max " + str(max(1, min(int(max_steps), 12))) + " steps).")
            return {
                "ok": True,
                "mode": "preview",
                "engine": self.engine_mode,
                "window": obs.window_title,
                "controls_found": len(obs.controls),
                "instant_command": instant_cmd or "",
                "needs_confirmation": task_guard.needs_confirmation,
                "plan": plan_steps,
                "controls_preview": obs.format_control_list(15),
            }

        if clean_mode == "teach":
            matched = self._find_best_control_for_text(clean_task, obs.controls)
            if matched:
                guide = (
                    f"Look at control #{matched['id']} '{matched['name']}' ({matched['type']}) "
                    f"at ({matched['x']}, {matched['y']}) in '{obs.window_title}'."
                )
            elif instant_cmd:
                guide = f"You can trigger '{instant_cmd}' directly with its Windows shortcut."
            else:
                guide = (
                    f"In '{obs.window_title or 'the active window'}', review the numbered controls "
                    f"below and click the one matching '{clean_task}'."
                )
            return {
                "ok": True,
                "mode": "teach",
                "engine": self.engine_mode,
                "window": obs.window_title,
                "guide": guide,
                "highlighted_control": matched,
                "controls_preview": obs.format_control_list(15),
            }

        # Act mode: check risky confirmation gate before executing
        if task_guard.needs_confirmation and not confirmed:
            return {
                "ok": False,
                "needs_confirmation": True,
                "category": task_guard.category,
                "error": task_guard.reason,
            }

        # Instant command fast path (zero LLM round-trip)
        if instant_cmd:
            res = self._run_instant_command(instant_cmd, obs)
            res["mode"] = "act"
            res["engine"] = self.engine_mode
            res["window"] = obs.window_title
            return res

        # If native Rust CLI binary is present, delegate cleanly
        if self._native_cli is not None:
            try:
                proc = subprocess.run(
                    [str(self._native_cli), "run", clean_task],
                    capture_output=True,
                    text=True,
                    timeout=45,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                return {
                    "ok": proc.returncode == 0,
                    "mode": "act",
                    "engine": "native-rust",
                    "output": (proc.stdout or proc.stderr or "").strip()[:1200],
                }
            except Exception as exc:
                return {"ok": False, "engine": "native-rust", "error": str(exc)}

        # Windows-native Python fallback: match a labelled UIA control if clearly referenced
        matched = self._find_best_control_for_text(clean_task, obs.controls)
        if matched and re.search(r"(?i)\b(click|press|tap|select|toggle|open|hit)\b", clean_task):
            res = self.click_control(
                control_id=int(matched["id"]),
                expected_name=str(matched.get("name") or ""),
                confirmed=confirmed,
                _obs=obs,
            )
            res["mode"] = "act"
            res["engine"] = self.engine_mode
            return res

        return {
            "ok": True,
            "mode": "act",
            "engine": self.engine_mode,
            "window": obs.window_title,
            "controls_found": len(obs.controls),
            "needs_step_selection": True,
            "controls_preview": obs.format_control_list(20),
            "message": (
                f"Observed '{obs.window_title or 'active window'}' with {len(obs.controls)} UI controls. "
                "Use earthglide_click, earthglide_type, or earthglide_shortcut to execute the exact step."
            ),
        }

    @staticmethod
    def _find_best_control_for_text(
        task: str, controls: list[dict[str, Any]]
    ) -> dict[str, Any] | None:
        clean = re.sub(r"[^a-z0-9\s]", " ", (task or "").lower())
        stop_words = {
            "click", "press", "tap", "the", "button", "on", "in", "to", "a", "an",
            "please", "for", "me", "and", "select", "open", "hit", "toggle",
        }
        tokens = [t for t in clean.split() if len(t) >= 2 and t not in stop_words]
        if not tokens:
            return None
        best: dict[str, Any] | None = None
        best_score = 0
        for ctrl in controls:
            name = str(ctrl.get("name") or "").strip().lower()
            if not name:
                continue
            score = sum(2 if t == name else (1 if t in name else 0) for t in tokens)
            if score > best_score:
                best_score = score
                best = ctrl
        return best if best_score > 0 else None
