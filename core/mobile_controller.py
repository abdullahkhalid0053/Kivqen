"""Tri-transport mobile device controller for NUVOS (Live Call WebSocket, Wireless ADB, and ntfy push)."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import logging
import os
from pathlib import Path
import re
import shutil
import threading
import time
import urllib.parse
import uuid
from typing import Any, Awaitable, Callable

import httpx

from config.settings import NuvosSettings
from core.memory import MemoryStore
from tools.whatsapp_tools import normalize_whatsapp_digits

logger = logging.getLogger("nuvos.mobile_controller")

AdbRunner = Callable[[list[str], float], Awaitable[tuple[int, str, str]]]
WsSender = Callable[[dict[str, Any]], Awaitable[None]]

_ADB_UNSAFE_RE = re.compile(r"[\x00-\x1f\x7f;&|$`'\"\\<>()\[\]{}*?~!]")
_SAFE_PKG_RE = re.compile(r"^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+$")
_SAFE_ADB_TEXT_RE = re.compile(r"^[A-Za-z0-9 .,:@/_+-]{1,240}$")
_SAFE_URL_SCHEMES = {"http", "https", "tel", "sms", "smsto", "mailto", "geo", "google.navigation"}
_MAX_SMS_BODY_LEN = 500
_MAX_COORD = 10000


def _sanitize_adb_url(url: str) -> str | None:
    clean = (url or "").strip()
    if not clean or any(ch.isspace() for ch in clean) or _ADB_UNSAFE_RE.search(clean):
        return None
    parsed = urllib.parse.urlparse(clean)
    if (parsed.scheme or "").lower() not in _SAFE_URL_SCHEMES:
        return None
    return clean


def _sanitize_adb_package(pkg: str) -> str | None:
    clean = (pkg or "").strip()
    if not _SAFE_PKG_RE.fullmatch(clean):
        return None
    return clean


def _sanitize_adb_text(raw: Any) -> str | None:
    clean = str(raw if raw is not None else "").strip()
    if not clean or _ADB_UNSAFE_RE.search(clean) or not _SAFE_ADB_TEXT_RE.fullmatch(clean):
        return None
    return clean.replace(" ", "%s")


def _sanitize_sms_body(raw: str) -> str | None:
    clean = (raw or "").strip()
    if len(clean) > _MAX_SMS_BODY_LEN:
        return None
    if _ADB_UNSAFE_RE.search(clean):
        return None
    return clean


def _redact_uri_query(uri: str) -> str:
    """Strip sensitive query parameters (SMS/WhatsApp text, tokens) before logging or ntfy."""
    raw = (uri or "").strip()
    if not raw or "?" not in raw:
        return raw
    parts = urllib.parse.urlsplit(raw)
    if not parts.query:
        return raw
    # Preserve destination coordinates for maps navigation, strip message/text/token bodies.
    qs = urllib.parse.parse_qsl(parts.query, keep_blank_values=False)
    safe_qs = [(k, v) for k, v in qs if k.lower() not in {"text", "body", "token", "secret", "message"}]
    return urllib.parse.urlunsplit(
        parts._replace(query=urllib.parse.urlencode(safe_qs))
    )

APP_PACKAGES: dict[str, dict[str, str]] = {
    "whatsapp": {"pkg": "com.whatsapp", "uri": "whatsapp://"},
    "youtube": {"pkg": "com.google.android.youtube", "uri": "https://m.youtube.com"},
    "spotify": {"pkg": "com.spotify.music", "uri": "spotify://"},
    "instagram": {"pkg": "com.instagram.android", "uri": "https://instagram.com"},
    "maps": {"pkg": "com.google.android.apps.maps", "uri": "https://maps.google.com"},
    "google maps": {"pkg": "com.google.android.apps.maps", "uri": "https://maps.google.com"},
    "gmail": {"pkg": "com.google.android.gm", "uri": "mailto:"},
    "chrome": {"pkg": "com.android.chrome", "uri": "https://google.com"},
    "camera": {"action": "android.media.action.IMAGE_CAPTURE", "uri": ""},
    "settings": {"action": "android.settings.SETTINGS", "uri": ""},
    "telegram": {"pkg": "org.telegram.messenger", "uri": "tg://"},
    "tiktok": {"pkg": "com.zhiliaoapp.musically", "uri": "https://www.tiktok.com"},
    "phone": {"action": "android.intent.action.DIAL", "uri": "tel:"},
    "dialer": {"action": "android.intent.action.DIAL", "uri": "tel:"},
    "messages": {"pkg": "com.google.android.apps.messaging", "uri": "sms:"},
    "sms": {"pkg": "com.google.android.apps.messaging", "uri": "sms:"},
    "calendar": {"pkg": "com.google.android.calendar", "uri": "https://calendar.google.com"},
    "clock": {"pkg": "com.google.android.deskclock", "uri": ""},
    "calculator": {"pkg": "com.google.android.calculator", "uri": ""},
    "gallery": {"pkg": "com.google.android.apps.photos", "uri": ""},
    "photos": {"pkg": "com.google.android.apps.photos", "uri": "https://photos.google.com"},
    "files": {"pkg": "com.google.android.documentsui", "uri": ""},
    "notes": {"pkg": "com.google.android.keep", "uri": "https://keep.google.com"},
    "keep": {"pkg": "com.google.android.keep", "uri": "https://keep.google.com"},
    "facebook": {"pkg": "com.facebook.katana", "uri": "https://facebook.com"},
    "x": {"pkg": "com.twitter.android", "uri": "https://x.com"},
    "twitter": {"pkg": "com.twitter.android", "uri": "https://x.com"},
    "linkedin": {"pkg": "com.linkedin.android", "uri": "https://linkedin.com"},
}

KEYCODE_MAP: dict[str, int] = {
    "home": 3,
    "back": 4,
    "call": 5,
    "endcall": 6,
    "volume_up": 24,
    "volume_down": 25,
    "power": 26,
    "enter": 66,
    "delete": 67,
    "media_play_pause": 85,
    "media_next": 87,
    "media_previous": 88,
    "mute": 164,
    "recents": 187,
    "sleep": 223,
    "wakeup": 224,
}


async def _default_adb_runner(cmd: list[str], timeout: float = 12.0) -> tuple[int, str, str]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out_b, err_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    return (
        int(proc.returncode or 0),
        out_b.decode("utf-8", errors="replace").strip(),
        err_b.decode("utf-8", errors="replace").strip(),
    )


@dataclass
class _MobileSession:
    session_id: str
    send_json: WsSender
    label: str = "mobile"
    telemetry: dict[str, Any] = field(default_factory=dict)
    connected_at: float = field(default_factory=time.time)


class MobileController:
    """Executes mobile actions across Live Call WebSocket, Wireless/USB ADB, and ntfy push."""

    def __init__(
        self,
        settings: NuvosSettings,
        memory: MemoryStore,
        *,
        adb_runner: AdbRunner | None = None,
        http_client_factory: Callable[[], httpx.AsyncClient] | None = None,
    ) -> None:
        self.settings = settings
        self.memory = memory
        self._adb_runner = adb_runner or _default_adb_runner
        self._http_factory = http_client_factory
        self._lock = threading.Lock()
        self._sessions: dict[str, _MobileSession] = {}
        self._recent_commands: list[dict[str, Any]] = []
        self._latest_telemetry: dict[str, Any] = {}

    def register_ws(self, session_id: str, send_json: WsSender, label: str = "mobile_call") -> None:
        with self._lock:
            self._sessions[session_id] = _MobileSession(
                session_id=session_id,
                send_json=send_json,
                label=label,
            )

    def unregister_ws(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

    def update_telemetry(self, session_id: str, data: dict[str, Any]) -> None:
        clean = dict(data or {})
        clean["updated_at"] = round(time.time(), 2)
        with self._lock:
            self._latest_telemetry.update(clean)
            if session_id in self._sessions:
                self._sessions[session_id].telemetry.update(clean)

    def find_adb_binary(self) -> str:
        explicit = (self.settings.adb_executable or "").strip()
        if explicit and Path(explicit).exists():
            return explicit
        which_adb = shutil.which("adb")
        if which_adb:
            return which_adb
        local_app = os.getenv("LOCALAPPDATA", "")
        if local_app:
            sdk_adb = Path(local_app) / "Android" / "Sdk" / "platform-tools" / "adb.exe"
            if sdk_adb.exists():
                return str(sdk_adb)
        return ""

    async def _run_adb(self, args: list[str], timeout: float = 12.0) -> tuple[bool, str]:
        adb_bin = self.find_adb_binary()
        if not adb_bin:
            return False, "ADB executable not installed on host."
        try:
            rc, out, err = await self._adb_runner([adb_bin, *args], timeout)
        except Exception as exc:
            return False, f"ADB error: {exc}"
        combined = (out or err or "").strip()
        return rc == 0, combined

    async def _ensure_adb_device(self) -> tuple[bool, str]:
        adb_bin = self.find_adb_binary()
        if not adb_bin:
            return False, ""
        target = (self.settings.mobile_adb_target or "").strip()
        if target:
            await self._run_adb(["connect", target], timeout=8.0)
        ok, out = await self._run_adb(["devices"], timeout=8.0)
        if not ok:
            return False, ""
        devices: list[str] = []
        for line in out.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == "device":
                devices.append(parts[0])
        return (bool(devices), devices[0] if devices else "")

    async def _push_ws_packet(self, packet: dict[str, Any]) -> int:
        with self._lock:
            sessions = list(self._sessions.values())
        sent = 0
        for sess in sessions:
            try:
                await sess.send_json(packet)
                sent += 1
            except Exception as exc:
                logger.debug("WebSocket mobile push skipped for %s: %s", sess.session_id, exc)
        return sent

    async def _send_ntfy_action(self, title: str, message: str, click_url: str = "") -> tuple[bool, str]:
        topic = (self.settings.ntfy_topic or "").strip()
        if not topic:
            return False, "NTFY_TOPIC not configured."
        endpoint = f"{self.settings.ntfy_server.rstrip('/')}/{topic}"
        headers: dict[str, str] = {
            "Title": title[:120],
            "Priority": "high",
            "Tags": "iphone,zap",
        }
        ntfy_token = (getattr(self.settings, "ntfy_token", "") or "").strip()
        if ntfy_token:
            headers["Authorization"] = f"Bearer {ntfy_token}"
        if click_url:
            safe_url = _redact_uri_query(click_url)
            headers["Click"] = safe_url
            headers["Actions"] = f"view, Open on Phone, {safe_url}, clear=true"
        client_cm = (
            self._http_factory()
            if self._http_factory is not None
            else httpx.AsyncClient(timeout=8.0)
        )
        try:
            async with client_cm as client:
                resp = await client.post(endpoint, content=message.encode("utf-8"), headers=headers)
            if resp.status_code < 400:
                return True, endpoint
            return False, f"HTTP {resp.status_code}"
        except Exception as exc:
            return False, str(exc)

    def _resolve_contact(self, recipient: str, phone_number: str = "") -> tuple[str, str]:
        explicit = (phone_number or "").strip()
        rec = (recipient or "").strip()
        if explicit:
            return rec or explicit, explicit
        if rec.lower() in {"me", "myself", "my phone", "own"}:
            return self.settings.owner_name or "Owner", self.settings.owner_phone_number
        if rec:
            contact = self.memory.get_contact_by_name(rec)
            if contact:
                return str(contact.get("display_name") or rec), str(contact.get("phone") or "")
        return rec, ""

    def _record_command(self, record: dict[str, Any]) -> None:
        with self._lock:
            self._recent_commands.append(record)
            if len(self._recent_commands) > 25:
                self._recent_commands = self._recent_commands[-25:]

    def get_status_snapshot(self) -> dict[str, Any]:
        with self._lock:
            ws_count = len(self._sessions)
            telemetry = dict(self._latest_telemetry)
            recent = list(self._recent_commands[-5:])
        adb_bin = self.find_adb_binary()
        return {
            "ws_connected_count": ws_count,
            "adb_available": bool(adb_bin),
            "adb_target": self.settings.mobile_adb_target or "",
            "ntfy_configured": bool((self.settings.ntfy_topic or "").strip()),
            "telemetry": telemetry,
            "recent_commands": recent,
        }

    async def execute_action(self, action: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Dispatch a mobile control action across available transports and return structured status."""
        act = (action or "").strip().lower()
        args = dict(params or {})
        cmd_id = uuid.uuid4().hex[:10]
        deep_link = ""
        summary_label = act
        adb_cmds: list[list[str]] = []
        ws_packet: dict[str, Any] = {
            "type": "mobile_command",
            "command_id": cmd_id,
            "action": act,
            "payload": args,
        }

        if act == "open_app":
            raw_app = str(args.get("app_name") or args.get("app") or "").strip()
            url = str(args.get("url") or "").strip()
            app_key = raw_app.lower()
            spec = APP_PACKAGES.get(app_key, {})
            if url:
                safe_url = _sanitize_adb_url(url)
                if safe_url is None:
                    return {"ok": False, "error": "invalid parameters: unsafe or unsupported URL"}
                deep_link = safe_url
                adb_cmds.append(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", safe_url])
                summary_label = f"Open URL {safe_url}"
            elif spec.get("pkg"):
                deep_link = spec.get("uri") or ""
                adb_cmds.append(
                    ["shell", "monkey", "-p", spec["pkg"], "-c", "android.intent.category.LAUNCHER", "1"]
                )
                summary_label = f"Open {raw_app.title()}"
            elif spec.get("action"):
                deep_link = spec.get("uri") or ""
                adb_cmds.append(["shell", "am", "start", "-a", spec["action"]])
                summary_label = f"Open {raw_app.title()}"
            elif "." in raw_app:
                safe_pkg = _sanitize_adb_package(raw_app)
                if safe_pkg is None:
                    return {"ok": False, "error": "invalid parameters: invalid Android package name"}
                adb_cmds.append(
                    ["shell", "monkey", "-p", safe_pkg, "-c", "android.intent.category.LAUNCHER", "1"]
                )
                summary_label = f"Open {safe_pkg}"
            else:
                search_url = f"https://www.google.com/search?q={urllib.parse.quote(raw_app)}"
                deep_link = search_url
                adb_cmds.append(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", search_url])
                summary_label = f"Open {raw_app or 'browser'}"
            ws_packet.update({"label": summary_label, "uri": deep_link, "app_name": raw_app})

        elif act == "send_whatsapp":
            rec = str(args.get("recipient") or "").strip()
            msg = str(args.get("message") or "").strip()
            phone_in = str(args.get("phone_number") or "").strip()
            label, phone = self._resolve_contact(rec, phone_in)
            digits = normalize_whatsapp_digits(phone)
            if not digits:
                return {"ok": False, "error": f"No phone number found for WhatsApp contact '{label or rec}'."}
            deep_link = f"https://wa.me/{digits}" + (f"?text={urllib.parse.quote(msg)}" if msg else "")
            adb_cmds.append(["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", deep_link])
            summary_label = f"WhatsApp -> {label}"
            ws_packet.update({"label": summary_label, "uri": deep_link, "recipient": label, "message": msg})

        elif act in {"dial_or_sms", "dial", "sms"}:
            mode = str(args.get("mode") or ("sms" if act == "sms" else "dial")).strip().lower()
            rec = str(args.get("recipient") or "").strip()
            phone_in = str(args.get("phone_number") or "").strip()
            msg = str(args.get("message") or "").strip()
            label, phone = self._resolve_contact(rec, phone_in)
            clean_phone = re_clean_tel(phone)
            if not clean_phone:
                return {"ok": False, "error": f"No phone number found for '{label or rec}'."}
            if mode == "sms":
                safe_sms = _sanitize_sms_body(msg) if msg else ""
                if msg and safe_sms is None:
                    return {"ok": False, "error": "invalid parameters: unsafe characters in SMS body"}
                deep_link = f"sms:{clean_phone}" + (f"?body={urllib.parse.quote(msg)}" if msg else "")
                adb_cmds.append(
                    ["shell", "am", "start", "-a", "android.intent.action.SENDTO", "-d", f"smsto:{clean_phone}", "--es", "sms_body", safe_sms]
                )
                summary_label = f"SMS -> {label}"
            else:
                deep_link = f"tel:{clean_phone}"
                adb_cmds.append(["shell", "am", "start", "-a", "android.intent.action.DIAL", "-d", f"tel:{clean_phone}"])
                summary_label = f"Dial {label}"
            ws_packet.update({"label": summary_label, "uri": deep_link, "mode": mode, "recipient": label})

        elif act == "navigate":
            dest = str(args.get("destination") or "").strip()
            if not dest:
                return {"ok": False, "error": "Destination is required for mobile_navigate."}
            deep_link = f"https://www.google.com/maps/dir/?api=1&destination={urllib.parse.quote(dest)}"
            adb_cmds.append(
                ["shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", f"google.navigation:q={urllib.parse.quote(dest)}"]
            )
            summary_label = f"Navigate -> {dest}"
            ws_packet.update({"label": summary_label, "uri": deep_link, "destination": dest})

        elif act == "hardware":
            feature = str(args.get("feature") or "").strip().lower()
            state = str(args.get("state") or "toggle").strip().lower()
            value = args.get("value")
            summary_label = f"Mobile {feature} ({state})"
            ws_packet.update({"label": summary_label, "feature": feature, "state": state, "value": value})

            if feature in {"flashlight", "torch"}:
                adb_cmds.append(["shell", "cmd", "statusbar", "click-tile", "flashlight"])
            elif feature == "vibrate":
                adb_cmds.append(["shell", "cmd", "vibrator", "vibrate", "300", "kivqen"])
            elif feature == "volume":
                if state in {"mute", "off"}:
                    adb_cmds.append(["shell", "input", "keyevent", "164"])
                elif state in {"down", "lower"}:
                    adb_cmds.append(["shell", "input", "keyevent", "25"])
                else:
                    adb_cmds.append(["shell", "input", "keyevent", "24"])
            elif feature == "media":
                key_id = "87" if state == "next" else ("88" if state == "previous" else "85")
                adb_cmds.append(["shell", "input", "keyevent", key_id])
            elif feature == "brightness" and value is not None:
                try:
                    lvl = max(10, min(255, int(value)))
                except (TypeError, ValueError):
                    return {"ok": False, "error": "invalid parameters"}
                adb_cmds.append(["shell", "settings", "put", "system", "screen_brightness", str(lvl)])
            elif feature == "wifi":
                sub = "disable" if state == "off" else "enable"
                adb_cmds.append(["shell", "svc", "wifi", sub])
            elif feature == "bluetooth":
                sub = "disable" if state == "off" else "enable"
                adb_cmds.append(["shell", "svc", "bluetooth", sub])
            elif feature == "dnd":
                sub = "off" if state == "off" else "priority"
                adb_cmds.append(["shell", "cmd", "notification", "set_dnd", sub])
            elif feature == "screen":
                code = str(KEYCODE_MAP.get(state or "wakeup", 224))
                adb_cmds.append(["shell", "input", "keyevent", code])

        elif act == "touch":
            gesture = str(args.get("gesture") or "tap").strip().lower()
            summary_label = f"Mobile {gesture}"
            if gesture == "tap":
                try:
                    tx = max(0, min(_MAX_COORD, int(args.get("x", 500))))
                    ty = max(0, min(_MAX_COORD, int(args.get("y", 500))))
                except (TypeError, ValueError):
                    return {"ok": False, "error": "invalid parameters"}
                adb_cmds.append(["shell", "input", "tap", str(tx), str(ty)])
            elif gesture == "swipe":
                try:
                    sx = max(0, min(_MAX_COORD, int(args.get("x", 500))))
                    sy = max(0, min(_MAX_COORD, int(args.get("y", 1400))))
                    sx2 = max(0, min(_MAX_COORD, int(args.get("x2", 500))))
                    sy2 = max(0, min(_MAX_COORD, int(args.get("y2", 400))))
                except (TypeError, ValueError):
                    return {"ok": False, "error": "invalid parameters"}
                adb_cmds.append([
                    "shell", "input", "swipe",
                    str(sx), str(sy),
                    str(sx2), str(sy2),
                    "250",
                ])
            elif gesture == "text":
                txt = _sanitize_adb_text(args.get("text"))
                if txt is None:
                    return {"ok": False, "error": "invalid parameters: unsafe characters in text"}
                adb_cmds.append(["shell", "input", "text", txt])
            elif gesture == "key":
                kc = str(args.get("keycode") or "home").strip().lower()
                code = str(KEYCODE_MAP.get(kc, kc if kc.isdigit() else "3"))
                adb_cmds.append(["shell", "input", "keyevent", code])
            ws_packet.update({"label": summary_label, "gesture": gesture})

        else:
            return {"ok": False, "error": f"Unknown mobile action '{action}'."}

        # Dispatch across available transports
        transports_used: list[str] = []
        details: list[str] = []

        # 1) Live Call WebSocket (instant in-call mobile execution)
        ws_sent = await self._push_ws_packet(ws_packet)
        if ws_sent > 0:
            transports_used.append("live_call_ws")
            details.append(f"pushed live to {ws_sent} phone session(s)")

        # 2) ADB wireless/USB transport
        has_device, device_id = await self._ensure_adb_device()
        if has_device and adb_cmds:
            adb_ok = True
            last_out = ""
            for cmd in adb_cmds:
                ok_step, out_step = await self._run_adb(["-s", device_id, *cmd])
                if not ok_step:
                    adb_ok = False
                if out_step:
                    last_out = out_step
            if adb_ok:
                transports_used.append(f"adb:{device_id}")
                details.append(f"executed via ADB ({device_id})" + (f": {last_out}" if last_out else ""))

        # 3) ntfy push notification action fallback if neither WS nor ADB delivered
        if not transports_used and (self.settings.ntfy_topic or "").strip():
            ntfy_ok, ntfy_detail = await self._send_ntfy_action(
                title=f"NUVOS Mobile Action: {summary_label}",
                message=f"Tap to execute: {summary_label}",
                click_url=deep_link,
            )
            if ntfy_ok:
                transports_used.append("ntfy")
                details.append(f"sent actionable phone alert via ntfy ({ntfy_detail})")

        self._record_command(
            {
                "command_id": cmd_id,
                "action": act,
                "label": summary_label,
                "uri": _redact_uri_query(deep_link),
                "transports": transports_used,
                "ts": round(time.time(), 2),
            }
        )

        if not transports_used:
            return {
                "ok": False,
                "queued": True,
                "command_id": cmd_id,
                "label": summary_label,
                "uri": deep_link,
                "transports": [],
                "message": (
                    f"Prepared mobile action '{summary_label}', but no active phone session, "
                    "ADB device, or ntfy topic is connected yet. Open /call on your phone or set MOBILE_ADB_TARGET in .env."
                ),
            }

        return {
            "ok": True,
            "command_id": cmd_id,
            "label": summary_label,
            "uri": deep_link,
            "transports": transports_used,
            "message": f"{summary_label} — {'; '.join(details)}.",
        }


def re_clean_tel(phone: str) -> str:
    raw = (phone or "").strip()
    if not raw:
        return ""
    plus = "+" if raw.startswith("+") else ""
    digits = "".join(ch for ch in raw if ch.isdigit())
    return f"{plus}{digits}" if digits else ""
