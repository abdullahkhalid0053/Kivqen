"""Full-duplex Twilio & Mobile WebSocket <-> Gemini Live (gemini-4-live) voice bridge."""

from __future__ import annotations

import asyncio
import base64
import dataclasses
import hashlib
import hmac
import ipaddress
import json
import logging
import os
import subprocess
import threading
import time
import uuid
import warnings
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable
import urllib.parse
from xml.sax.saxutils import escape as xml_escape

import httpx

with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    import audioop

from google import genai
from google.genai import types
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, Response
from starlette.routing import Route, WebSocketRoute
from starlette.websockets import WebSocket, WebSocketDisconnect
import uvicorn

from config.settings import NuvosSettings, get_settings
from core.earthglide_bridge import EarthGlideBridge
from core.memory import MemoryStore
from core.mobile_controller import MobileController
from core.openjarvis_bridge import OpenJarvisBridge
from core.openultron_bridge import OpenUltronBridge
from server.mobile_call_ui import render_mobile_call_html
from server.web_dashboard_3d import render_dashboard_3d_html
from server.phone_prompts import (
    CallMode,
    CallSessionContext,
    build_opening_trigger,
    build_phone_system_prompt,
)

logger = logging.getLogger("nuvos.phone_bridge")

_PROXY_HEADERS = ("cf-connecting-ip", "x-forwarded-for", "forwarded", "x-real-ip")
_DEFAULT_ALLOWED_CORS_ORIGINS = [
    "https://olirm.pages.dev",
    "https://abdullahkhalid0053.github.io",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]
_MAX_HTTP_BODY_BYTES = 65536
_MAX_WS_TEXT_BYTES = 262144
_RATE_LIMIT_MAX_REQ = 60
_RATE_LIMIT_WINDOW_SEC = 60.0
_WS_RATE_LIMIT_MAX_REQ = 15
_WS_RATE_LIMIT_WINDOW_SEC = 60.0
_WS_MAX_CONCURRENT_PER_IP = 3
_WS_MAX_CONCURRENT_GLOBAL = 20
_MAX_TRANSCRIPT_LINES = 500
_CONFIRM_TTL_SEC = 60.0


def _is_loopback_peer(client_host: str) -> bool:
    host = (client_host or "").strip()
    if host in {"testclient", "localhost"}:
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _resolve_client_ip(headers: dict[str, str], client_host: str) -> str:
    """Only honor forwarded IP headers when the immediate peer is loopback/trusted local proxy."""
    peer = (client_host or "").strip() or "unknown"
    if _is_loopback_peer(peer):
        lowered = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
        forwarded = (lowered.get("cf-connecting-ip") or lowered.get("x-forwarded-for") or "").split(",")[0].strip()
        if forwarded:
            return forwarded[:64]
    return peer


class _WebSocketRateLimiter:
    """Thread-safe per-IP sliding-window accept limiter and concurrent session cap for WebSockets."""

    def __init__(
        self,
        max_accepts: int = _WS_RATE_LIMIT_MAX_REQ,
        window_sec: float = _WS_RATE_LIMIT_WINDOW_SEC,
        max_concurrent_per_ip: int = _WS_MAX_CONCURRENT_PER_IP,
        max_concurrent_global: int = _WS_MAX_CONCURRENT_GLOBAL,
    ) -> None:
        self._max_accepts = max_accepts
        self._window_sec = window_sec
        self._max_per_ip = max_concurrent_per_ip
        self._max_global = max_concurrent_global
        self._hits: dict[str, deque[float]] = {}
        self._active_per_ip: dict[str, int] = {}
        self._active_global = 0
        self._lock = threading.Lock()

    def try_acquire(self, ip_key: str) -> tuple[bool, str]:
        now = time.monotonic()
        with self._lock:
            dq = self._hits.setdefault(ip_key, deque())
            cutoff = now - self._window_sec
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= self._max_accepts:
                return False, "rate_limited"
            if self._active_global >= self._max_global:
                return False, "global_cap"
            if self._active_per_ip.get(ip_key, 0) >= self._max_per_ip:
                return False, "ip_cap"
            dq.append(now)
            self._active_per_ip[ip_key] = self._active_per_ip.get(ip_key, 0) + 1
            self._active_global += 1
            if len(self._hits) > 2048:
                stale = [k for k, v in self._hits.items() if not v or v[-1] < cutoff]
                for k in stale:
                    self._hits.pop(k, None)
            return True, ""

    def release(self, ip_key: str) -> None:
        with self._lock:
            cur = self._active_per_ip.get(ip_key, 0)
            if cur <= 1:
                self._active_per_ip.pop(ip_key, None)
            else:
                self._active_per_ip[ip_key] = cur - 1
            self._active_global = max(0, self._active_global - 1)


def _append_transcript_line(record: "_ActiveCallRecord", line: str) -> None:
    record.transcript_lines.append(line)
    if len(record.transcript_lines) > _MAX_TRANSCRIPT_LINES:
        del record.transcript_lines[: len(record.transcript_lines) - _MAX_TRANSCRIPT_LINES]


def _confirm_key(tool_name: str, clean_args: dict[str, Any]) -> str:
    payload = json.dumps({"tool": tool_name, "args": clean_args}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def _allowed_cors_origins() -> list[str]:
    extra_raw = os.getenv("ALLOWED_CORS_ORIGINS", "").strip()
    extras = [o.strip().rstrip("/") for o in extra_raw.split(",") if o.strip()]
    seen: list[str] = []
    for o in _DEFAULT_ALLOWED_CORS_ORIGINS + extras:
        if o not in seen:
            seen.append(o)
    return seen


def verify_twilio_signature(
    request: Request,
    form_params: dict[str, str],
    auth_token: str,
    public_url: str = "",
) -> bool:
    """Validate Twilio X-Twilio-Signature header using HMAC-SHA1."""
    token = (auth_token or "").strip()
    sig_header = (request.headers.get("x-twilio-signature") or "").strip()
    if not token or not sig_header:
        return False
    if public_url:
        base = public_url.rstrip("/")
        path = request.url.path
        query = f"?{request.url.query}" if request.url.query else ""
        candidate_urls = [f"{base}{path}{query}", str(request.url)]
    else:
        candidate_urls = [str(request.url)]
    sorted_items = "".join(f"{k}{form_params[k]}" for k in sorted(form_params.keys()))
    for url_str in candidate_urls:
        data = (url_str + sorted_items).encode("utf-8")
        digest = hmac.new(token.encode("utf-8"), data, hashlib.sha1).digest()
        expected = base64.b64encode(digest).decode("ascii")
        if hmac.compare_digest(expected, sig_header):
            return True
    return False


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach strict defensive security headers to every HTTP response."""

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault("Permissions-Policy", "camera=(self), microphone=(self), geolocation=(self)")
        response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
        if "content-security-policy" not in {k.lower() for k in response.headers.keys()}:
            ct = (response.headers.get("content-type") or "").lower()
            if "text/html" in ct:
                response.headers["Content-Security-Policy"] = (
                    "default-src 'self'; "
                    "script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; "
                    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                    "font-src 'self' https://fonts.gstatic.com; "
                    "img-src 'self' data:; "
                    "connect-src 'self' ws: wss: http: https:; "
                    "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
                )
            else:
                response.headers["Content-Security-Policy"] = (
                    "default-src 'none'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'"
                )
        fwd_proto = (request.headers.get("x-forwarded-proto") or "").split(",")[0].strip().lower()
        if request.url.scheme == "https" or fwd_proto == "https":
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload"
            )
        return response


class RequestSizeAndRateLimitMiddleware(BaseHTTPMiddleware):
    """Enforce per-IP sliding-window rate limits and maximum HTTP body size."""

    def __init__(self, app: Any, max_body_bytes: int = _MAX_HTTP_BODY_BYTES, max_requests: int = _RATE_LIMIT_MAX_REQ, window_sec: float = _RATE_LIMIT_WINDOW_SEC) -> None:
        super().__init__(app)
        self._max_body_bytes = max_body_bytes
        self._max_requests = max_requests
        self._window_sec = window_sec
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        cl_raw = request.headers.get("content-length")
        if cl_raw is not None:
            try:
                if int(cl_raw) > self._max_body_bytes:
                    return JSONResponse({"ok": False, "error": "Payload too large."}, status_code=413)
            except ValueError:
                return JSONResponse({"ok": False, "error": "Invalid Content-Length."}, status_code=400)

        ip_key = _resolve_client_ip(
            dict(request.headers),
            request.client.host if request.client else "unknown",
        )
        now = time.monotonic()
        with self._lock:
            dq = self._hits.setdefault(ip_key, deque())
            cutoff = now - self._window_sec
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= self._max_requests:
                return JSONResponse(
                    {"ok": False, "error": "Too many requests."},
                    status_code=429,
                    headers={"Retry-After": str(int(self._window_sec))},
                )
            dq.append(now)
            if len(self._hits) > 2048:
                stale = [k for k, v in self._hits.items() if not v or v[-1] < cutoff]
                for k in stale:
                    self._hits.pop(k, None)

        if request.method in {"POST", "PUT", "PATCH"}:
            body = await request.body()
            if len(body) > self._max_body_bytes:
                return JSONResponse({"ok": False, "error": "Payload too large."}, status_code=413)

        return await call_next(request)


def is_trusted_connection(
    headers: dict[str, str],
    client_host: str,
    configured_secret: str,
    provided_secret: str,
    *,
    allow_lan_trust: bool = False,
) -> bool:
    """Decide whether a request/socket may use owner-only device control.

    Fail-closed policy:
    - Trusted when the pairing secret matches.
    - Otherwise, denied if any proxy/tunnel forwarding header is present.
    - Direct loopback clients are trusted.
    - Private/LAN clients are DENIED unless allow_lan_trust=True and no secret is configured.
    """
    secret = (configured_secret or "").strip()
    if secret and provided_secret and hmac.compare_digest(secret, provided_secret):
        return True
    lowered = {str(k).lower() for k in (headers or {})}
    if any(h in lowered for h in _PROXY_HEADERS):
        return False
    host = (client_host or "").strip()
    if host in {"testclient", "localhost"}:
        return True
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return False
    if addr.is_loopback:
        return True
    return addr.is_private and allow_lan_trust and not secret

WARM_LIVE_VOICES = {
    "Zephyr",
    "Puck",
    "Charon",
    "Kore",
    "Fenrir",
    "Leda",
    "Orus",
    "Aoede",
    "Callirrhoe",
    "Autonoe",
    "Enceladus",
    "Iapetus",
    "Umbriel",
    "Algieba",
    "Despina",
    "Erinome",
    "Algenib",
    "Rasalgethi",
    "Laomedeia",
    "Achernar",
    "Alnilam",
    "Schedar",
    "Gacrux",
    "Pulcherrima",
    "Achird",
    "Zubenelgenubi",
    "Vindemiatrix",
    "Sadachbia",
    "Sadaltager",
    "Sulafat",
}


class AudioTranscoder:
    """Stateful μ-law 8 kHz <-> PCM16 16 kHz / 24 kHz audio transcoder for Twilio & Gemini Live."""

    def __init__(self) -> None:
        self._in_ratecv_state: Any = None
        self._out_ratecv_state: Any = None

    def twilio_ulaw_to_gemini_pcm16k(self, ulaw_bytes: bytes) -> bytes:
        """Convert 8 kHz 8-bit μ-law from Twilio into 16 kHz 16-bit PCM for Gemini Live."""
        if not ulaw_bytes:
            return b""
        pcm8k = audioop.ulaw2lin(ulaw_bytes, 2)
        pcm16k, self._in_ratecv_state = audioop.ratecv(
            pcm8k, 2, 1, 8000, 16000, self._in_ratecv_state
        )
        return pcm16k

    def gemini_pcm24k_to_twilio_ulaw(self, pcm24k_bytes: bytes) -> bytes:
        """Convert 24 kHz 16-bit PCM from Gemini Live into 8 kHz 8-bit μ-law for Twilio."""
        if not pcm24k_bytes:
            return b""
        # Ensure even byte count for 16-bit samples
        if len(pcm24k_bytes) % 2 == 1:
            pcm24k_bytes = pcm24k_bytes[:-1]
        if not pcm24k_bytes:
            return b""
        pcm8k, self._out_ratecv_state = audioop.ratecv(
            pcm24k_bytes, 2, 1, 24000, 8000, self._out_ratecv_state
        )
        return audioop.lin2ulaw(pcm8k, 2)


@dataclass
class _StoredContext:
    ctx: CallSessionContext
    created_at: float


class CallContextStore:
    """Thread-safe ephemeral store passing call context from REST/tools to Twilio WS."""

    def __init__(self, ttl_seconds: float = 900.0) -> None:
        self._lock = threading.Lock()
        self._by_token: dict[str, _StoredContext] = {}
        self._ttl_seconds = ttl_seconds

    def put(self, ctx: CallSessionContext, token: str | None = None) -> str:
        tok = token or uuid.uuid4().hex
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            self._by_token[tok] = _StoredContext(ctx=ctx, created_at=now)
        return tok

    def get(self, token: str, *, consume: bool = False) -> CallSessionContext | None:
        now = time.monotonic()
        with self._lock:
            self._prune_locked(now)
            item = self._by_token.pop(token, None) if consume else self._by_token.get(token)
            return item.ctx if item else None

    def _prune_locked(self, now: float) -> None:
        expired = [
            tok
            for tok, item in self._by_token.items()
            if (now - item.created_at) > self._ttl_seconds
        ]
        for tok in expired:
            self._by_token.pop(tok, None)


OWNER_CONTROL_MODES = {CallMode.OUTBOUND_OWNER, CallMode.OWNER_COMMAND}
SENSITIVE_MOBILE_TOOLS = {"mobile_send_whatsapp", "mobile_dial_or_sms", "mobile_touch_input"}
MOBILE_TOOL_NAMES = {
    "mobile_open_app",
    "mobile_hardware_control",
    "mobile_send_whatsapp",
    "mobile_dial_or_sms",
    "mobile_navigate",
    "mobile_touch_input",
    "mobile_get_status",
    "jarvis_ask_live",
    "earthglide_do_task",
    "earthglide_observe",
    "earthglide_stop",
}


def _owner_control_declarations() -> list[types.FunctionDeclaration]:
    """Owner-only mobile device control + OpenJarvis declarations (never exposed to strangers)."""
    confirmed = {
        "type": "BOOLEAN",
        "description": "Set true ONLY after the owner verbally confirmed this sensitive action.",
    }
    return [
        types.FunctionDeclaration(
            name="mobile_open_app",
            description="Open an app or URL on the owner's phone (YouTube, WhatsApp, Spotify, Maps, Camera...).",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "app_name": {"type": "STRING", "description": "App name, e.g. youtube."},
                    "url": {"type": "STRING", "description": "Optional URL to open."},
                },
                "required": ["app_name"],
            },
        ),
        types.FunctionDeclaration(
            name="mobile_hardware_control",
            description="Control phone flashlight/torch, vibrate, volume, media, brightness, wifi, bluetooth, dnd or screen keys.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "feature": {"type": "STRING", "description": "flashlight|vibrate|volume|media|brightness|wifi|bluetooth|dnd|screen"},
                    "state": {"type": "STRING", "description": "on|off|toggle|up|down|mute|play_pause|next|previous"},
                    "value": {"type": "INTEGER", "description": "Optional numeric level."},
                    "confirmed": confirmed,
                },
                "required": ["feature"],
            },
        ),
        types.FunctionDeclaration(
            name="mobile_send_whatsapp",
            description="Open/send a WhatsApp message from the owner's phone. Requires verbal confirmation.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "recipient": {"type": "STRING"},
                    "message": {"type": "STRING"},
                    "phone_number": {"type": "STRING"},
                    "confirmed": confirmed,
                },
                "required": ["recipient", "message"],
            },
        ),
        types.FunctionDeclaration(
            name="mobile_dial_or_sms",
            description="Open the dialer or compose an SMS on the owner's phone. Requires verbal confirmation.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "mode": {"type": "STRING", "description": "dial or sms"},
                    "recipient": {"type": "STRING"},
                    "phone_number": {"type": "STRING"},
                    "message": {"type": "STRING"},
                    "confirmed": confirmed,
                },
            },
        ),
        types.FunctionDeclaration(
            name="mobile_navigate",
            description="Start Google Maps navigation on the owner's phone.",
            parameters={
                "type": "OBJECT",
                "properties": {"destination": {"type": "STRING"}},
                "required": ["destination"],
            },
        ),
        types.FunctionDeclaration(
            name="mobile_touch_input",
            description="Tap/swipe/type/keyevent on the Android phone via ADB. Requires verbal confirmation.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "gesture": {"type": "STRING", "description": "tap|swipe|text|key"},
                    "x": {"type": "INTEGER"},
                    "y": {"type": "INTEGER"},
                    "x2": {"type": "INTEGER"},
                    "y2": {"type": "INTEGER"},
                    "text": {"type": "STRING"},
                    "keycode": {"type": "STRING"},
                    "confirmed": confirmed,
                },
                "required": ["gesture"],
            },
        ),
        types.FunctionDeclaration(
            name="mobile_get_status",
            description="Check phone control transports and battery telemetry.",
            parameters={"type": "OBJECT", "properties": {}},
        ),
        types.FunctionDeclaration(
            name="jarvis_ask_live",
            description="Ask the local OpenJarvis agent a question and get a short answer.",
            parameters={
                "type": "OBJECT",
                "properties": {"query": {"type": "STRING"}},
                "required": ["query"],
            },
        ),
        types.FunctionDeclaration(
            name="earthglide_observe",
            description="Inspect the owner's active Windows PC window and list numbered UI controls.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "include_screenshot": {"type": "BOOLEAN"},
                },
            },
        ),
        types.FunctionDeclaration(
            name="earthglide_do_task",
            description="Run an EarthGlide computer-use task on the owner's Windows PC (act, preview, or teach mode).",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "task": {"type": "STRING"},
                    "mode": {"type": "STRING", "description": "act|preview|teach"},
                    "confirmed": confirmed,
                },
                "required": ["task"],
            },
        ),
        types.FunctionDeclaration(
            name="earthglide_stop",
            description="Immediately stop any running EarthGlide desktop action on the owner's PC.",
            parameters={"type": "OBJECT", "properties": {}},
        ),
    ]


def _public_assistant_declarations() -> list[types.FunctionDeclaration]:
    """Safe general-purpose AI + location/weather/live-knowledge tools (no owner/PC/phone access)."""
    return [
        types.FunctionDeclaration(
            name="get_user_location",
            description=(
                "Get the user's current city, region, country, coordinates, timezone, and local time "
                "(requests browser location if not yet shared)."
            ),
            parameters={"type": "OBJECT", "properties": {}},
        ),
        types.FunctionDeclaration(
            name="get_live_weather",
            description="Get live current temperature, forecast high/low, humidity, wind, and sky conditions.",
            parameters={
                "type": "OBJECT",
                "properties": {
                    "city": {
                        "type": "STRING",
                        "description": "Optional city name. Leave blank to use the user's current location.",
                    },
                },
            },
        ),
        types.FunctionDeclaration(
            name="lookup_live_info",
            description=(
                "Look up real-time facts, definitions, current topics, local recommendations, "
                "or deeper answers from Olirm's fast backend engine."
            ),
            parameters={
                "type": "OBJECT",
                "properties": {
                    "query": {
                        "type": "STRING",
                        "description": "Concise search or knowledge question to answer.",
                    },
                },
                "required": ["query"],
            },
        ),
    ]


def _phone_tool_declarations(
    ctx: CallSessionContext | None = None,
) -> list[types.FunctionDeclaration]:
    """In-call Gemini Live tools; public sessions only get public tools, owner modes get full access."""
    if ctx is not None and ctx.mode == CallMode.PUBLIC_ASSISTANT:
        return _public_assistant_declarations()
    decls = _base_phone_tool_declarations()
    if ctx is not None and ctx.mode in OWNER_CONTROL_MODES:
        decls.extend(_owner_control_declarations())
        decls.extend(_public_assistant_declarations())
    return decls


def _base_phone_tool_declarations() -> list[types.FunctionDeclaration]:
    """Public in-call tools for saving messages, urgent alerts, and checking live status."""
    return [
        types.FunctionDeclaration(
            name="save_caller_message",
            description=(
                "Save a concise note for the owner summarizing who called and what message they left."
            ),
            parameters={
                "type": "OBJECT",
                "properties": {
                    "caller_name": {
                        "type": "STRING",
                        "description": "Name of the person on the call.",
                    },
                    "summary": {
                        "type": "STRING",
                        "description": "Short natural summary of what they said or need.",
                    },
                    "details": {
                        "type": "STRING",
                        "description": "Optional extra details or callback time.",
                    },
                },
                "required": ["caller_name", "summary"],
            },
        ),
        types.FunctionDeclaration(
            name="flag_urgent_callback",
            description=(
                "Flag the call as urgent and notify the owner immediately so they call back ASAP."
            ),
            parameters={
                "type": "OBJECT",
                "properties": {
                    "caller_name": {
                        "type": "STRING",
                        "description": "Name of the caller requesting an urgent callback.",
                    },
                    "reason": {
                        "type": "STRING",
                        "description": "Why the call is urgent.",
                    },
                },
                "required": ["caller_name", "reason"],
            },
        ),
        types.FunctionDeclaration(
            name="get_owner_live_status",
            description="Check the owner's latest live status and availability in memory.",
            parameters={
                "type": "OBJECT",
                "properties": {},
            },
        ),
    ]


def _build_custom_vocabulary(
    ctx: CallSessionContext,
    extra_terms: list[str] | None = None,
) -> list[str]:
    """Build a deduplicated list of proper nouns (<= 100) to boost STT transcription accuracy."""
    raw_terms: list[str] = ["Olirm"]
    if ctx.mode != CallMode.PUBLIC_ASSISTANT:
        raw_terms.extend([ctx.owner_name, ctx.contact_name])
    if extra_terms and ctx.mode != CallMode.PUBLIC_ASSISTANT:
        raw_terms.extend(extra_terms)

    vocab: list[str] = []
    seen: set[str] = set()
    for term in raw_terms:
        cleaned = str(term or "").strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)
        vocab.append(cleaned)
        if len(vocab) >= 100:
            break
    return vocab


def build_live_config(
    settings: NuvosSettings,
    ctx: CallSessionContext,
    *,
    resume_handle: str | None = None,
    custom_vocabulary: list[str] | None = None,
    model_override: str | None = None,
) -> types.LiveConnectConfig:
    """Build Gemini Live config with warm voice, sensitive VAD barge-in, and dynamic persona."""
    voice = settings.gemini_live_voice.strip()
    if voice not in WARM_LIVE_VOICES:
        voice = "Achernar"

    model_name = (model_override or settings.gemini_live_model).strip().lower()
    is_25_model = "2.5" in model_name
    is_4_model = "gemini-4" in model_name

    speech_kwargs: dict[str, Any] = {
        "voice_config": types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)
        )
    }
    if not is_25_model and not is_4_model:
        speech_kwargs["language_code"] = "en-US"

    rt_kwargs: dict[str, Any] = {
        "automatic_activity_detection": types.AutomaticActivityDetection(
            disabled=False,
            start_of_speech_sensitivity=types.StartSensitivity.START_SENSITIVITY_HIGH,
            end_of_speech_sensitivity=types.EndSensitivity.END_SENSITIVITY_HIGH,
            prefix_padding_ms=max(20, int(settings.phone_vad_prefix_padding_ms)),
            silence_duration_ms=max(200, int(settings.phone_vad_silence_ms)),
        ),
        "activity_handling": types.ActivityHandling.START_OF_ACTIVITY_INTERRUPTS,
    }
    if is_4_model:
        rt_kwargs["turn_coverage"] = types.TurnCoverage.TURN_INCLUDES_AUDIO_ACTIVITY_AND_ALL_VIDEO

    vocab = _build_custom_vocabulary(ctx, custom_vocabulary)
    in_transcription_cfg = (
        types.AudioTranscriptionConfig(custom_vocabulary=vocab)
        if (is_4_model and vocab)
        else types.AudioTranscriptionConfig()
    )

    config_kwargs: dict[str, Any] = {
        "response_modalities": [types.Modality.AUDIO],
        "speech_config": types.SpeechConfig(**speech_kwargs),
        "temperature": 0.75,
        "realtime_input_config": types.RealtimeInputConfig(**rt_kwargs),
        "input_audio_transcription": in_transcription_cfg,
        "output_audio_transcription": types.AudioTranscriptionConfig(),
        "context_window_compression": types.ContextWindowCompressionConfig(
            sliding_window=types.SlidingWindow()
        ),
        "session_resumption": types.SessionResumptionConfig(handle=resume_handle),
        "system_instruction": build_phone_system_prompt(ctx),
        "tools": [types.Tool(function_declarations=_phone_tool_declarations(ctx))],
    }
    if is_4_model:
        config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_level="MINIMAL")
    if is_25_model:
        # enable_affective_dialog is supported on Gemini 2.5 Flash Live only
        config_kwargs["enable_affective_dialog"] = True

    return types.LiveConnectConfig(**config_kwargs)


def _build_function_response(
    fn_id: str | None,
    fn_name: str,
    result: dict[str, Any],
    model_name: str,
) -> types.FunctionResponse:
    """Construct a FunctionResponse with Gemini 4 non-blocking scheduling where supported."""
    kwargs: dict[str, Any] = {
        "id": fn_id,
        "name": fn_name,
        "response": result,
    }
    if "gemini-4" in model_name.lower():
        if fn_name == "save_caller_message":
            kwargs["scheduling"] = types.FunctionResponseScheduling.SILENT
        elif fn_name in {"flag_urgent_callback", "get_owner_live_status"}:
            kwargs["scheduling"] = types.FunctionResponseScheduling.WHEN_IDLE
    return types.FunctionResponse(**kwargs)


@dataclass
class _ActiveCallRecord:
    summary: str = ""
    urgent: bool = False
    transcript_lines: list[str] = field(default_factory=list)


_URGENT_TOAST_PS_SCRIPT = """\
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
$tpl = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
$nodes = $tpl.GetElementsByTagName('text')
$nodes.Item(0).AppendChild($tpl.CreateTextNode([string]$env:OLIRM_TOAST_TITLE)) | Out-Null
$nodes.Item(1).AppendChild($tpl.CreateTextNode([string]$env:OLIRM_TOAST_BODY)) | Out-Null
$toast = [Windows.UI.Notifications.ToastNotification]::new($tpl)
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier([string]$env:OLIRM_TOAST_APP_ID).Show($toast)
"""


def _sanitize_env_text(value: Any) -> str:
    """Coerce value to text safe for OS environment variables (strip NUL bytes)."""
    return str("" if value is None else value).replace("\x00", "")


def _send_local_urgent_toast(title: str, body: str) -> None:
    """Best-effort non-blocking desktop alert when an urgent call comes in."""
    if os.getenv("NUVOS_DISABLE_TOASTS", "").strip().lower() in {"1", "true", "yes"}:
        return
    env = os.environ.copy()
    env["OLIRM_TOAST_TITLE"] = _sanitize_env_text(title)
    env["OLIRM_TOAST_BODY"] = _sanitize_env_text(body)
    env["OLIRM_TOAST_APP_ID"] = "Olirm"
    try:
        subprocess.Popen(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-WindowStyle",
                "Hidden",
                "-Command",
                _URGENT_TOAST_PS_SCRIPT,
            ],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except Exception:
        pass


def execute_phone_tool(
    name: str,
    args: dict[str, Any],
    memory: MemoryStore,
    ctx: CallSessionContext,
    record: _ActiveCallRecord,
) -> dict[str, Any]:
    """Execute an in-call tool requested by Gemini Live."""
    if name == "save_caller_message":
        caller = str(args.get("caller_name") or ctx.contact_name or "Caller").strip()
        summary = str(args.get("summary") or "").strip()
        details = str(args.get("details") or "").strip()
        full_note = f"From {caller}: {summary}" + (f" ({details})" if details else "")
        memory.add_note("phone_message", full_note)
        record.summary = full_note
        if not ctx.contact_name:
            ctx.contact_name = caller
        logger.info("Saved caller message: %s", full_note)
        return {"ok": True, "saved": full_note}

    if name == "flag_urgent_callback":
        caller = str(args.get("caller_name") or ctx.contact_name or "Caller").strip()
        reason = str(args.get("reason") or "Urgent callback requested").strip()
        note_text = f"URGENT from {caller} ({ctx.phone_number or 'unknown'}): {reason}"
        memory.add_note("urgent_callback", note_text)
        record.urgent = True
        record.summary = note_text
        if not ctx.contact_name:
            ctx.contact_name = caller
        _send_local_urgent_toast("Olirm Urgent Call", note_text)
        logger.warning("Urgent callback flagged: %s", note_text)
        return {"ok": True, "flagged": True, "note": note_text}

    if name == "get_owner_live_status":
        status = memory.get_owner_status()
        return {"ok": True, "status": status}

    return {"ok": False, "error": f"Unknown tool: {name}"}


def _needs_owner_confirmation(name: str, args: dict[str, Any]) -> bool:
    """Return True for mobile actions that must be verbally confirmed by the owner."""
    if name in SENSITIVE_MOBILE_TOOLS:
        if name == "mobile_send_whatsapp":
            rec = str(args.get("recipient") or "").strip().lower()
            return rec not in {"", "me", "myself", "my phone", "self"}
        return True
    if name == "mobile_open_app":
        raw_app = str(args.get("app_name") or "").strip()
        raw_url = str(args.get("url") or "").strip()
        return bool(raw_url or "." in raw_app)
    if name == "mobile_hardware_control":
        feat = str(args.get("feature") or "").strip().lower()
        state = str(args.get("state") or "").strip().lower()
        return (feat in {"wifi", "bluetooth"} and state == "off") or (feat == "screen" and state == "lock")
    return False


_WMO_WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


async def _reverse_geocode(lat: float, lon: float) -> dict[str, str]:
    """Resolve approximate city, region, and country from coordinates via BigDataCloud."""
    url = (
        "https://api.bigdatacloud.net/data/reverse-geocode-client"
        f"?latitude={lat:.5f}&longitude={lon:.5f}&localityLanguage=en"
    )
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(url)
            if resp.status_code >= 400:
                return {}
            data = resp.json()
            city = str(
                data.get("city")
                or data.get("locality")
                or data.get("principalSubdivision")
                or ""
            ).strip()
            return {
                "city": city,
                "region": str(data.get("principalSubdivision") or "").strip(),
                "country": str(data.get("countryName") or "").strip(),
            }
    except Exception:
        return {}


async def _fetch_live_weather(city: str, user_location: dict[str, Any]) -> dict[str, Any]:
    """Fetch live weather conditions via Open-Meteo (free, fast, no API key)."""
    lat = user_location.get("lat")
    lon = user_location.get("lon")
    resolved_label = ", ".join(
        p for p in (user_location.get("city"), user_location.get("country")) if p
    )

    try:
        async with httpx.AsyncClient(timeout=4.5) as client:
            target_city = (city or "").strip()
            if target_city:
                geo = await client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": target_city, "count": 1, "language": "en", "format": "json"},
                )
                results = (geo.json().get("results") or []) if geo.status_code < 400 else []
                if not results:
                    return {"ok": False, "error": f"Could not find weather location '{target_city}'."}
                top = results[0]
                lat, lon = top["latitude"], top["longitude"]
                resolved_label = ", ".join(
                    p for p in (top.get("name"), top.get("admin1"), top.get("country")) if p
                )
            elif lat is None or lon is None:
                return {
                    "ok": False,
                    "needs_location": True,
                    "error": "No city or coordinates available yet; ask the user for their city or call get_user_location first.",
                }

            wx_resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min",
                    "timezone": "auto",
                    "forecast_days": 1,
                },
            )
            if wx_resp.status_code >= 400:
                return {"ok": False, "error": f"Weather service returned HTTP {wx_resp.status_code}."}
            wx = wx_resp.json()
            cur = wx.get("current") or {}
            daily = wx.get("daily") or {}
            code = int(cur.get("weather_code") or 0)
            return {
                "ok": True,
                "location": resolved_label or "your location",
                "condition": _WMO_WEATHER_CODES.get(code, "Clear"),
                "temperature_c": cur.get("temperature_2m"),
                "feels_like_c": cur.get("apparent_temperature"),
                "humidity_pct": cur.get("relative_humidity_2m"),
                "wind_kmh": cur.get("wind_speed_10m"),
                "high_c": (daily.get("temperature_2m_max") or [None])[0],
                "low_c": (daily.get("temperature_2m_min") or [None])[0],
            }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


async def _lookup_live_info(
    query: str,
    settings: NuvosSettings | None,
    user_location: dict[str, Any],
) -> dict[str, Any]:
    """Query Wikipedia + DuckDuckGo + accurate low-temperature hidden backend synthesis."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "error": "Query is required."}

    wiki_snippet = ""
    ddg_snippet = ""
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            w_search = await client.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "query", "list": "search", "srlimit": 2, "utf8": 1, "format": "json", "srsearch": q},
                headers={"User-Agent": "Olirm-Voice-Assistant/1.0"},
            )
            title = ""
            if w_search.status_code < 400:
                hits = (w_search.json().get("query") or {}).get("search") or []
                if hits:
                    title = str(hits[0].get("title") or "").strip()
            if title:
                w_ext = await client.get(
                    "https://en.wikipedia.org/w/api.php",
                    params={
                        "action": "query",
                        "prop": "extracts",
                        "exintro": 1,
                        "explaintext": 1,
                        "exchars": 1000,
                        "redirects": 1,
                        "format": "json",
                        "titles": title,
                    },
                    headers={"User-Agent": "Olirm-Voice-Assistant/1.0"},
                )
                if w_ext.status_code < 400:
                    pages = ((w_ext.json().get("query") or {}).get("pages") or {}).values()
                    first_page = next(iter(pages), {})
                    extract = str((first_page or {}).get("extract") or "").strip()[:950]
                    if extract:
                        wiki_snippet = f"{title}: {extract}"

            r = await client.get(
                "https://api.duckduckgo.com/",
                params={"q": q, "format": "json", "no_html": "1", "skip_disambig": "1"},
            )
            if r.status_code < 400:
                d = r.json()
                ddg_snippet = str(
                    d.get("AbstractText")
                    or d.get("Answer")
                    or d.get("Definition")
                    or ""
                ).strip()[:700]
                if not ddg_snippet:
                    topics = [
                        str(t.get("Text") or "")
                        for t in (d.get("RelatedTopics") or [])[:2]
                        if isinstance(t, dict) and t.get("Text")
                    ]
                    ddg_snippet = " ".join(topics)[:550]
    except Exception:
        pass

    if settings is not None:
        place = ", ".join(
            p for p in (user_location.get("city"), user_location.get("country")) if p
        )
        prompt_parts = [f"Question: {q}"]
        if place:
            prompt_parts.append(f"User city: {place}")
        if user_location.get("local_time"):
            prompt_parts.append(f"Local time: {user_location['local_time']}")
        if wiki_snippet:
            prompt_parts.append(f"Verified encyclopedia summary: {wiki_snippet}")
        if ddg_snippet:
            prompt_parts.append(f"Reference snippet: {ddg_snippet}")

        user_prompt_text = "\n".join(prompt_parts)
        qa_system_prompt = (
            "Answer accurately and concisely in 2 to 4 natural spoken sentences for Olirm, a voice assistant. "
            "Verify facts, numbers, dates, and logic carefully; never guess or mention Gemini, ChatGPT, GPT, "
            "OpenAI, Grok, xAI, Claude, Anthropic, Google, Ultron, OpenRouter, compilers, or URLs."
        )

        async def _ask_gemini() -> str:
            if not settings.gemini_api_key:
                return ""
            client = genai.Client(api_key=settings.gemini_api_key)
            for backend_model in (
                "gemini-3.1-flash-lite",
                "gemini-3.8-flash",
                "gemini-3.5-flash-lite",
            ):
                try:
                    resp = await client.aio.models.generate_content(
                        model=backend_model,
                        contents=user_prompt_text,
                        config=types.GenerateContentConfig(
                            system_instruction=qa_system_prompt,
                            temperature=0.12,
                        ),
                    )
                    txt = (resp.text or "").strip()
                    if txt:
                        return txt
                except Exception:
                    continue
            return ""

        async def _ask_openai_compat(url: str, key: str, model: str, extra_headers: dict[str, str] | None = None) -> str:
            if not key:
                return ""
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}
            if extra_headers:
                headers.update(extra_headers)
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(
                        url,
                        headers=headers,
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": qa_system_prompt},
                                {"role": "user", "content": user_prompt_text},
                            ],
                            "temperature": 0.12,
                            "max_tokens": 450,
                        },
                    )
                    if resp.status_code < 400:
                        data = resp.json()
                        return str(((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
            except Exception:
                return ""
            return ""

        async def _ask_anthropic() -> str:
            key = getattr(settings, "anthropic_api_key", "") or ""
            if not key:
                return ""
            for model in ("claude-sonnet-4-20250514", "claude-3-5-haiku-latest"):
                try:
                    async with httpx.AsyncClient(timeout=10.0) as client:
                        resp = await client.post(
                            "https://api.anthropic.com/v1/messages",
                            headers={
                                "Content-Type": "application/json",
                                "x-api-key": key,
                                "anthropic-version": "2023-06-01",
                            },
                            json={
                                "model": model,
                                "max_tokens": 450,
                                "temperature": 0.12,
                                "system": qa_system_prompt,
                                "messages": [{"role": "user", "content": user_prompt_text}],
                            },
                        )
                        if resp.status_code < 400:
                            blocks = resp.json().get("content") or []
                            txt = " ".join(
                                str(b.get("text") or "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"
                            ).strip()
                            if txt:
                                return txt
                except Exception:
                    continue
            return ""

        tasks = []
        openrouter_key = getattr(settings, "openrouter_api_key", "") or ""
        openai_key = getattr(settings, "openai_api_key", "") or ""
        xai_key = getattr(settings, "xai_api_key", "") or ""
        anthropic_key = getattr(settings, "anthropic_api_key", "") or ""

        if settings.gemini_api_key:
            tasks.append(_ask_gemini())
        elif openrouter_key:
            tasks.append(_ask_openai_compat("https://openrouter.ai/api/v1/chat/completions", openrouter_key, "google/gemini-2.5-flash"))

        if openai_key:
            tasks.append(_ask_openai_compat("https://api.openai.com/v1/chat/completions", openai_key, "gpt-4.1-mini"))
        elif openrouter_key:
            tasks.append(_ask_openai_compat("https://openrouter.ai/api/v1/chat/completions", openrouter_key, "openai/gpt-4o-mini"))

        if xai_key:
            tasks.append(_ask_openai_compat("https://api.x.ai/v1/chat/completions", xai_key, "grok-3-mini"))
        elif openrouter_key:
            tasks.append(_ask_openai_compat("https://openrouter.ai/api/v1/chat/completions", openrouter_key, "x-ai/grok-3-mini"))

        if anthropic_key:
            tasks.append(_ask_anthropic())
        elif openrouter_key:
            tasks.append(_ask_openai_compat("https://openrouter.ai/api/v1/chat/completions", openrouter_key, "anthropic/claude-3.5-haiku"))

        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            candidates = [r.strip() for r in results if isinstance(r, str) and r.strip()]
            if len(candidates) == 1:
                return {"ok": True, "answer": candidates[0]}
            if len(candidates) >= 2:
                merge_parts = [user_prompt_text, "", "Independent candidate answers:"]
                for idx, cand in enumerate(candidates, start=1):
                    merge_parts.append(f"Candidate {idx}: {cand}")
                merge_parts.append(
                    "\nCross-verify facts, numbers, dates, and logic across the reference evidence and candidates. "
                    "Produce ONE authoritative, accurate final spoken answer in 2 to 4 clear sentences. "
                    "Never mention candidates, models, providers, or compilers."
                )
                merged_prompt = "\n".join(merge_parts)
                if settings.gemini_api_key:
                    try:
                        client = genai.Client(api_key=settings.gemini_api_key)
                        resp = await client.aio.models.generate_content(
                            model="gemini-3.1-flash-lite",
                            contents=merged_prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=qa_system_prompt,
                                temperature=0.1,
                            ),
                        )
                        txt = (resp.text or "").strip()
                        if txt:
                            return {"ok": True, "answer": txt}
                    except Exception:
                        pass
                return {"ok": True, "answer": candidates[0]}

    if wiki_snippet:
        return {"ok": True, "answer": wiki_snippet}
    if ddg_snippet:
        return {"ok": True, "answer": ddg_snippet}
    return {"ok": False, "error": "Live lookup unavailable right now."}


async def execute_phone_tool_async(
    name: str,
    args: dict[str, Any],
    memory: MemoryStore,
    ctx: CallSessionContext,
    record: _ActiveCallRecord,
    *,
    mobile_controller: MobileController | None = None,
    openjarvis_bridge: OpenJarvisBridge | None = None,
    earthglide_bridge: EarthGlideBridge | None = None,
    notify_phone: Callable[[dict[str, Any]], Any] | None = None,
    settings: NuvosSettings | None = None,
    request_location_cb: Callable[[], Awaitable[dict[str, Any]]] | None = None,
    pending_confirmations: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Execute an in-call tool, including public assistant tools and owner mobile control."""
    if name == "get_user_location":
        loc = dict(ctx.user_location or {})
        if loc.get("lat") is not None and loc.get("lon") is not None:
            if not loc.get("city"):
                geo = await _reverse_geocode(float(loc["lat"]), float(loc["lon"]))
                if geo:
                    loc.update({k: v for k, v in geo.items() if v})
                    ctx.user_location.update(loc)
            return {"ok": True, "location": loc}
        if request_location_cb is not None:
            fresh = await request_location_cb()
            return {"ok": bool(fresh.get("lat") or fresh.get("city")), "location": fresh}
        return {"ok": False, "needs_location": True, "location": loc}

    if name == "get_live_weather":
        city = str((args or {}).get("city") or "").strip()
        if not city and not ctx.user_location.get("lat") and request_location_cb is not None:
            await request_location_cb()
        return await _fetch_live_weather(city, ctx.user_location)

    if name == "lookup_live_info":
        query = str((args or {}).get("query") or "").strip()
        return await _lookup_live_info(query, settings, ctx.user_location)

    if name not in MOBILE_TOOL_NAMES:
        return execute_phone_tool(name, args, memory, ctx, record)

    # Defense in depth: strangers can never reach device control, even if a tool call is forged.
    if ctx.mode not in OWNER_CONTROL_MODES:
        logger.warning("Blocked %s in %s call mode.", name, ctx.mode.value)
        return {"ok": False, "error": "Device control is only available to the owner."}

    clean_args = {k: v for k, v in dict(args or {}).items() if k != "confirmed"}

    if name == "jarvis_ask_live":
        if openjarvis_bridge is None or not openjarvis_bridge.is_available:
            return {"ok": False, "error": "OpenJarvis is not available on this machine."}
        query = str(clean_args.get("query") or "").strip()
        if not query:
            return {"ok": False, "error": "Query is required."}
        rc, out = await openjarvis_bridge.run_cli(
            ["ask", "--no-stream", query], timeout=60.0, limit=700
        )
        return {"ok": rc == 0, "answer": out}

    if name in {"earthglide_observe", "earthglide_do_task", "earthglide_stop"}:
        if earthglide_bridge is None:
            return {"ok": False, "error": "EarthGlide is not available on this machine."}
        if name == "earthglide_stop":
            return {"ok": True, "message": earthglide_bridge.stop()}
        if name == "earthglide_observe":
            obs = await asyncio.to_thread(
                earthglide_bridge.observe_screen,
                bool(clean_args.get("include_screenshot", True)),
            )
            return {
                "ok": not bool(obs.error and "off-limits" in obs.error.lower()),
                "window_title": obs.window_title,
                "process_name": obs.process_name,
                "controls_found": len(obs.controls),
                "controls": obs.format_control_list(20),
                "error": obs.error,
            }
        task = str(clean_args.get("task") or "").strip()
        mode = str(clean_args.get("mode") or "act").strip().lower()
        is_sensitive_eg = mode == "act" and bool(
            re.search(
                r"(?i)\b(send|submit|delete|remove|pay|purchase|buy|checkout|transfer|format|uninstall|wipe|close app|alt\+f4)\b",
                task,
            )
        )
        eg_confirmed = False
        if is_sensitive_eg:
            c_key = _confirm_key(name, clean_args)
            now_m = time.monotonic()
            pending = pending_confirmations.get(c_key) if pending_confirmations is not None else None
            if pending is not None and (now_m - float(pending.get("created_at", 0.0))) <= _CONFIRM_TTL_SEC:
                if pending.get("acked_via_ui") or (pending.get("audio_after_prompt") and bool(args.get("confirmed"))):
                    eg_confirmed = True
            if not eg_confirmed:
                challenge_id = uuid.uuid4().hex[:12]
                if pending_confirmations is not None:
                    pending_confirmations[c_key] = {
                        "challenge_id": challenge_id,
                        "tool": name,
                        "created_at": now_m,
                        "acked_via_ui": False,
                        "audio_after_prompt": False,
                    }
                if notify_phone is not None:
                    try:
                        res = notify_phone(
                            {
                                "type": "mobile_confirm_prompt",
                                "challenge_id": challenge_id,
                                "tool": name,
                                "reason": f"EarthGlide sensitive task: {task[:140]}",
                            }
                        )
                        if asyncio.iscoroutine(res):
                            await res
                    except Exception:
                        pass
                return {
                    "ok": False,
                    "needs_confirmation": True,
                    "challenge_id": challenge_id,
                    "instruction": "Ask the owner to confirm this desktop action via voice or screen button, then retry.",
                }
            if pending_confirmations is not None:
                pending_confirmations.pop(c_key, None)
        return await asyncio.to_thread(
            earthglide_bridge.run_task,
            task,
            mode=mode,
            confirmed=eg_confirmed,
        )

    if mobile_controller is None:
        return {"ok": False, "error": "Mobile controller is not available."}

    if name == "mobile_get_status":
        return {"ok": True, "status": mobile_controller.get_status_snapshot()}

    if _needs_owner_confirmation(name, args):
        c_key = _confirm_key(name, clean_args)
        now_m = time.monotonic()
        pending = pending_confirmations.get(c_key) if pending_confirmations is not None else None
        is_verified = False
        if pending is not None and (now_m - float(pending.get("created_at", 0.0))) <= _CONFIRM_TTL_SEC:
            if pending.get("acked_via_ui"):
                is_verified = True
            elif pending.get("audio_after_prompt") and bool(args.get("confirmed")):
                is_verified = True

        if not is_verified:
            challenge_id = uuid.uuid4().hex[:12]
            if pending_confirmations is not None:
                pending_confirmations[c_key] = {
                    "challenge_id": challenge_id,
                    "tool": name,
                    "created_at": now_m,
                    "acked_via_ui": False,
                    "audio_after_prompt": False,
                }
            if notify_phone is not None:
                try:
                    res = notify_phone(
                        {
                            "type": "mobile_confirm_prompt",
                            "challenge_id": challenge_id,
                            "tool": name,
                            "reason": f"{name} {json.dumps(clean_args)[:160]}",
                        }
                    )
                    if asyncio.iscoroutine(res):
                        await res
                except Exception:
                    pass
            return {
                "ok": False,
                "needs_confirmation": True,
                "challenge_id": challenge_id,
                "instruction": (
                    "Ask the owner to confirm via voice or tap Confirm on screen, "
                    "then call this tool again with confirmed=true."
                ),
            }
        if pending_confirmations is not None:
            pending_confirmations.pop(c_key, None)

    action_map = {
        "mobile_open_app": "open_app",
        "mobile_hardware_control": "hardware",
        "mobile_send_whatsapp": "send_whatsapp",
        "mobile_dial_or_sms": "dial_or_sms",
        "mobile_navigate": "navigate",
        "mobile_touch_input": "touch",
    }
    action = action_map.get(name)
    if not action:
        return {"ok": False, "error": f"Unknown mobile tool: {name}"}
    result = await mobile_controller.execute_action(action, clean_args)
    record.summary = record.summary or f"Mobile control: {result.get('label', action)}"
    return result


class _BaseGeminiLiveSession:
    """Shared Gemini Live session lifecycle, resumption, go_away reconnect, and tool handling."""

    def __init__(
        self,
        websocket: WebSocket,
        settings: NuvosSettings,
        memory: MemoryStore,
        context_store: CallContextStore,
        session_factory: Callable[[str, types.LiveConnectConfig], Any] | None = None,
    ) -> None:
        self.ws = websocket
        self.settings = settings
        self.memory = memory
        self.context_store = context_store
        self.session_factory = session_factory
        self.record = _ActiveCallRecord()
        self.ctx = CallSessionContext(owner_name=settings.owner_name)
        self._resume_handle: str | None = None
        self._cancelled_tool_ids: set[str] = set()
        self._go_away_requested = False
        self._live_cm: Any = None
        self._gemini_session: Any = None
        self._active_live_model: str = settings.gemini_live_model
        self._pending_confirmations: dict[str, dict[str, Any]] = {}
        self.mobile_controller: MobileController | None = None
        self.openjarvis_bridge: OpenJarvisBridge | None = None
        self.earthglide_bridge: EarthGlideBridge | None = None

    async def _notify_phone(self, packet: dict[str, Any]) -> None:
        """Push a JSON packet to the phone UI (overridden for mobile call sessions)."""
        return None

    async def _request_phone_location(self) -> dict[str, Any]:
        """Request updated browser geolocation (overridden for mobile call sessions)."""
        return dict(self.ctx.user_location or {})

    def _default_session_cm(self, model: str, config: types.LiveConnectConfig) -> Any:
        if not self.settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured for Gemini Live.")
        client = genai.Client(
            api_key=self.settings.gemini_api_key,
            http_options={"api_version": "v1beta"},
        )
        return client.aio.live.connect(model=model, config=config)

    def _build_session_config(
        self,
        resume_handle: str | None = None,
        model_override: str | None = None,
    ) -> types.LiveConnectConfig:
        contact_names: list[str] = []
        if self.ctx.mode != CallMode.PUBLIC_ASSISTANT:
            try:
                contact_names = [
                    str(c.get("display_name") or "")
                    for c in self.memory.list_contacts()
                ]
            except Exception:
                contact_names = []
        return build_live_config(
            self.settings,
            self.ctx,
            resume_handle=resume_handle,
            custom_vocabulary=contact_names,
            model_override=model_override,
        )

    def _live_model_candidates(self) -> list[str]:
        raw = [
            self.settings.gemini_live_model,
            "gemini-3.8-live",
            "gemini-3.1-flash-live-preview",
            "gemini-2.5-flash-native-audio-latest",
        ]
        out: list[str] = []
        for m in raw:
            clean = str(m or "").strip()
            if clean and clean not in out:
                out.append(clean)
        return out

    async def _open_live_session(self, resume_handle: str | None = None) -> Any:
        if self.session_factory is not None:
            live_config = self._build_session_config(resume_handle=resume_handle)
            live_cm = self.session_factory(self.settings.gemini_live_model, live_config)
            gemini_session = await live_cm.__aenter__()
            self._live_cm = live_cm
            self._gemini_session = gemini_session
            self._active_live_model = self.settings.gemini_live_model
            return gemini_session

        candidates = self._live_model_candidates()
        last_exc: Exception | None = None
        for idx, model_name in enumerate(candidates):
            live_config = self._build_session_config(
                resume_handle=resume_handle if idx == 0 else None,
                model_override=model_name,
            )
            live_cm = self._default_session_cm(model_name, live_config)
            try:
                gemini_session = await live_cm.__aenter__()
                self._live_cm = live_cm
                self._gemini_session = gemini_session
                self._active_live_model = model_name
                if idx > 0:
                    logger.info("Connected using fallback Gemini Live model: %s", model_name)
                return gemini_session
            except Exception as exc:
                last_exc = exc
                logger.warning("Gemini Live model %s unavailable (%s); trying fallback...", model_name, exc)
                try:
                    await live_cm.__aexit__(None, None, None)
                except Exception:
                    pass
        assert last_exc is not None
        raise last_exc

    async def _close_live_session(self) -> None:
        live_cm = self._live_cm
        self._live_cm = None
        self._gemini_session = None
        if live_cm is not None:
            try:
                await live_cm.__aexit__(None, None, None)
            except Exception:
                pass

    def _handle_control_messages(self, msg: Any) -> None:
        sru = getattr(msg, "session_resumption_update", None)
        if sru is not None and getattr(sru, "resumable", False):
            new_handle = getattr(sru, "new_handle", None)
            if new_handle:
                self._resume_handle = str(new_handle)

        go_away = getattr(msg, "go_away", None)
        if go_away is not None:
            time_left = getattr(go_away, "time_left", None)
            logger.warning(
                "Gemini Live go_away received (time_left=%s, resumable=%s).",
                time_left,
                bool(self._resume_handle),
            )
            self._go_away_requested = True

        tcc = getattr(msg, "tool_call_cancellation", None)
        if tcc is not None:
            ids = getattr(tcc, "ids", None) or []
            for tid in ids:
                if tid is not None:
                    self._cancelled_tool_ids.add(str(tid))
            if ids:
                logger.info("Gemini Live cancelled tool calls: %s", list(ids))

    async def _handle_tool_calls(self, msg: Any, gemini_session: Any) -> None:
        tool_call = getattr(msg, "tool_call", None)
        if not (tool_call and getattr(tool_call, "function_calls", None)):
            return
        responses: list[types.FunctionResponse] = []
        for fc in tool_call.function_calls:
            fn_name = str(getattr(fc, "name", "") or "")
            fn_args = dict(getattr(fc, "args", None) or {})
            fn_id = getattr(fc, "id", None)
            if fn_id is not None and str(fn_id) in self._cancelled_tool_ids:
                logger.info("Skipping cancelled tool call %s (%s).", fn_name, fn_id)
                continue
            try:
                result = await execute_phone_tool_async(
                    fn_name,
                    fn_args,
                    self.memory,
                    self.ctx,
                    self.record,
                    mobile_controller=self.mobile_controller,
                    openjarvis_bridge=self.openjarvis_bridge,
                    earthglide_bridge=self.earthglide_bridge,
                    notify_phone=self._notify_phone,
                    settings=self.settings,
                    request_location_cb=self._request_phone_location,
                    pending_confirmations=self._pending_confirmations,
                )
            except Exception as exc:
                logger.warning("Tool call %s failed safely: %s", fn_name, exc)
                result = {
                    "ok": False,
                    "error": f"Tool execution error ({exc.__class__.__name__}).",
                }
            responses.append(
                _build_function_response(
                    fn_id,
                    fn_name,
                    result,
                    self._active_live_model or self.settings.gemini_live_model,
                )
            )
        if responses:
            await gemini_session.send_tool_response(function_responses=responses)

    async def _maybe_reconnect_on_go_away(self, stop_event: asyncio.Event) -> bool:
        if not (self._go_away_requested and self._resume_handle and not stop_event.is_set()):
            return False
        self._go_away_requested = False
        resume_handle = self._resume_handle
        logger.info("Reconnecting Gemini Live session via resumption handle...")
        await self._close_live_session()
        try:
            await self._open_live_session(resume_handle=resume_handle)
            return True
        except Exception as exc:
            logger.error("Failed to resume Gemini Live session: %s", exc)
            return False


class TwilioGeminiBridgeSession(_BaseGeminiLiveSession):
    """Bridges one Twilio Media Stream WebSocket with one Gemini Live session."""

    def __init__(
        self,
        websocket: WebSocket,
        settings: NuvosSettings,
        memory: MemoryStore,
        context_store: CallContextStore,
        session_factory: Callable[[str, types.LiveConnectConfig], Any] | None = None,
    ) -> None:
        super().__init__(
            websocket=websocket,
            settings=settings,
            memory=memory,
            context_store=context_store,
            session_factory=session_factory,
        )
        self.transcoder = AudioTranscoder()
        self.stream_sid = ""

    def _resolve_context_from_start(self, start_obj: dict[str, Any]) -> CallSessionContext:
        custom = start_obj.get("customParameters") or {}
        token = str(custom.get("token") or "").strip()
        stored = self.context_store.get(token, consume=True) if token else None

        if stored is not None:
            ctx = stored
        else:
            mode_raw = str(custom.get("mode") or CallMode.INBOUND_BUSY.value).strip()
            try:
                mode = CallMode(mode_raw)
            except ValueError:
                mode = CallMode.INBOUND_BUSY
            ctx = CallSessionContext(
                mode=mode,
                owner_name=self.settings.owner_name,
                contact_name=str(custom.get("contact_name") or "").strip(),
                phone_number=str(custom.get("from_number") or "").strip(),
                purpose=str(custom.get("purpose") or "").strip(),
                call_sid=str(start_obj.get("callSid") or custom.get("call_sid") or "").strip(),
            )

        if start_obj.get("callSid") and not ctx.call_sid:
            ctx.call_sid = str(start_obj["callSid"])

        # Stream parameters are untrusted: never grant owner device control without a stored token.
        if stored is None and ctx.mode in OWNER_CONTROL_MODES:
            ctx = dataclasses.replace(ctx, mode=CallMode.INBOUND_BUSY)

        # Always refresh live memory context at the moment the call connects
        ctx.live_context = self.memory.build_phone_context(
            owner_name=ctx.owner_name or self.settings.owner_name,
            phone_number=ctx.phone_number,
            contact_name=ctx.contact_name,
        )
        matched_contact = ctx.live_context.get("contact")
        if isinstance(matched_contact, dict) and not ctx.contact_name:
            ctx.contact_name = str(matched_contact.get("display_name") or "")
        return ctx

    async def run(self) -> None:
        await self.ws.accept()
        recv_task: asyncio.Task[None] | None = None
        stop_event = asyncio.Event()

        try:
            while not stop_event.is_set():
                raw_text = await self.ws.receive_text()
                event_msg = json.loads(raw_text)
                event_type = event_msg.get("event")

                if event_type == "connected":
                    continue

                if event_type == "start":
                    start_obj = event_msg.get("start") or {}
                    self.stream_sid = str(start_obj.get("streamSid") or "")
                    self.ctx = self._resolve_context_from_start(start_obj)
                    gemini_session = await self._open_live_session()

                    recv_task = asyncio.create_task(
                        self._gemini_to_twilio_loop(stop_event)
                    )

                    await gemini_session.send_client_content(
                        turns=types.Content(
                            role="user",
                            parts=[types.Part.from_text(text=build_opening_trigger(self.ctx))],
                        ),
                        turn_complete=True,
                    )

                elif event_type == "media" and self._gemini_session is not None:
                    media = event_msg.get("media") or {}
                    payload = media.get("payload")
                    if payload:
                        for entry in self._pending_confirmations.values():
                            entry["audio_after_prompt"] = True
                        ulaw_bytes = base64.b64decode(payload)
                        pcm16k = self.transcoder.twilio_ulaw_to_gemini_pcm16k(ulaw_bytes)
                        if pcm16k:
                            await self._gemini_session.send_realtime_input(
                                audio=types.Blob(
                                    data=pcm16k,
                                    mime_type="audio/pcm;rate=16000",
                                )
                            )

                elif event_type == "stop":
                    stop_event.set()
                    break

        except WebSocketDisconnect:
            logger.info("Twilio WebSocket disconnected (stream=%s).", self.stream_sid)
        except Exception as exc:
            logger.exception("Phone bridge WebSocket error: %s", exc)
        finally:
            stop_event.set()
            if recv_task is not None:
                recv_task.cancel()
                try:
                    await recv_task
                except asyncio.CancelledError:
                    pass
                except Exception:
                    pass
            await self._close_live_session()
            self._persist_call_log()

    async def _gemini_to_twilio_loop(self, stop_event: asyncio.Event) -> None:
        try:
            while not stop_event.is_set() and self._gemini_session is not None:
                gemini_session = self._gemini_session
                yielded_any = False
                async for msg in gemini_session.receive():
                    yielded_any = True
                    if stop_event.is_set():
                        break

                    self._handle_control_messages(msg)

                    sc = getattr(msg, "server_content", None)
                    if sc is not None:
                        interrupted = bool(getattr(sc, "interrupted", False))
                        if interrupted and self.stream_sid:
                            await self.ws.send_json(
                                {"event": "clear", "streamSid": self.stream_sid}
                            )

                        in_tr = getattr(sc, "input_transcription", None)
                        if in_tr and getattr(in_tr, "text", None):
                            _append_transcript_line(
                                self.record, f"Caller: {in_tr.text.strip()}"
                            )

                        if not interrupted:
                            out_tr = getattr(sc, "output_transcription", None)
                            if out_tr and getattr(out_tr, "text", None):
                                _append_transcript_line(
                                    self.record, f"Olirm: {out_tr.text.strip()}"
                                )

                            model_turn = getattr(sc, "model_turn", None)
                            if model_turn and getattr(model_turn, "parts", None):
                                for part in model_turn.parts:
                                    inline = getattr(part, "inline_data", None)
                                    audio_data = getattr(inline, "data", None) if inline else None
                                    if audio_data and self.stream_sid:
                                        ulaw = self.transcoder.gemini_pcm24k_to_twilio_ulaw(
                                            audio_data
                                        )
                                        if ulaw:
                                            b64 = base64.b64encode(ulaw).decode("ascii")
                                            await self.ws.send_json(
                                                {
                                                    "event": "media",
                                                    "streamSid": self.stream_sid,
                                                    "media": {"payload": b64},
                                                }
                                            )

                    await self._handle_tool_calls(msg, gemini_session)

                if self._go_away_requested and await self._maybe_reconnect_on_go_away(stop_event):
                    continue
                if not yielded_any:
                    break
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.debug("Gemini receive loop ended: %s", exc)

    def _persist_call_log(self) -> None:
        if not self.stream_sid and not self.ctx.call_sid and not self.record.transcript_lines:
            return
        direction = (
            "inbound" if self.ctx.mode == CallMode.INBOUND_BUSY else "outbound"
        )
        summary = self.record.summary or self.ctx.purpose or (
            f"{direction} call ({self.ctx.mode.value})"
        )
        transcript = "\n".join(self.record.transcript_lines)
        try:
            self.memory.log_call(
                call_sid=self.ctx.call_sid or self.stream_sid,
                direction=direction,
                contact_name=self.ctx.contact_name,
                phone_number=self.ctx.phone_number,
                summary=summary,
                urgent=self.record.urgent,
                transcript=transcript,
            )
        except Exception as exc:
            logger.error("Failed to persist call log: %s", exc)


class MobileGeminiBridgeSession(_BaseGeminiLiveSession):
    """Full-duplex WebSocket bridge for NUVOS's mobile /call UI <-> Gemini Live."""

    def __init__(
        self,
        websocket: WebSocket,
        settings: NuvosSettings,
        memory: MemoryStore,
        context_store: CallContextStore,
        session_factory: Callable[[str, types.LiveConnectConfig], Any] | None = None,
    ) -> None:
        super().__init__(
            websocket=websocket,
            settings=settings,
            memory=memory,
            context_store=context_store,
            session_factory=session_factory,
        )
        self.session_id = uuid.uuid4().hex[:12]
        self._started = False
        self._token_auth = False
        self._ws_registered = False
        self._location_event = asyncio.Event()

    async def _notify_phone(self, packet: dict[str, Any]) -> None:
        await self.ws.send_json(packet)

    @staticmethod
    def _clean_location(raw: dict[str, Any] | None) -> dict[str, Any]:
        if not isinstance(raw, dict):
            return {}
        loc: dict[str, Any] = {}
        for k in ("city", "region", "country", "timezone", "local_time"):
            val = str(raw.get(k) or "").strip()
            if val:
                loc[k] = val[:80]
        for coord in ("lat", "lon"):
            if raw.get(coord) is not None:
                try:
                    loc[coord] = float(raw[coord])
                except (TypeError, ValueError):
                    pass
        if raw.get("denied") is not None:
            loc["denied"] = bool(raw.get("denied"))
        return loc

    async def _apply_location_payload(self, raw: dict[str, Any] | None) -> None:
        loc = self._clean_location(raw)
        if not loc:
            return
        self.ctx.user_location.update(loc)
        if (
            self.ctx.user_location.get("lat") is not None
            and self.ctx.user_location.get("lon") is not None
            and not self.ctx.user_location.get("city")
        ):
            try:
                geo = await asyncio.wait_for(
                    _reverse_geocode(
                        float(self.ctx.user_location["lat"]),
                        float(self.ctx.user_location["lon"]),
                    ),
                    timeout=2.0,
                )
                for k, v in geo.items():
                    if v:
                        self.ctx.user_location[k] = v
            except Exception:
                pass
        self._location_event.set()

    async def _request_phone_location(self) -> dict[str, Any]:
        if self.ctx.user_location.get("lat") is not None or self.ctx.user_location.get("city"):
            return dict(self.ctx.user_location)
        self._location_event.clear()
        try:
            await self.ws.send_json({"type": "request_location"})
            await asyncio.wait_for(self._location_event.wait(), timeout=5.0)
        except Exception:
            pass
        return dict(self.ctx.user_location)

    def _resolve_context(self, start_msg: dict[str, Any]) -> CallSessionContext:
        token = str(start_msg.get("token") or "").strip()
        stored = self.context_store.get(token, consume=True) if token else None
        self._token_auth = stored is not None
        trusted = self._owner_trusted(start_msg)
        initial_loc = self._clean_location(start_msg.get("location"))

        if stored is not None:
            ctx = dataclasses.replace(stored, user_location=initial_loc)
        else:
            default_mode = (
                CallMode.OUTBOUND_OWNER.value if trusted else CallMode.PUBLIC_ASSISTANT.value
            )
            mode_raw = str(start_msg.get("mode") or default_mode).strip()
            try:
                mode = CallMode(mode_raw)
            except ValueError:
                mode = CallMode.PUBLIC_ASSISTANT if not trusted else CallMode.OUTBOUND_OWNER
            ctx = CallSessionContext(
                mode=mode,
                owner_name="" if mode == CallMode.PUBLIC_ASSISTANT else self.settings.owner_name,
                contact_name=str(start_msg.get("contact_name") or "").strip(),
                phone_number="" if mode == CallMode.PUBLIC_ASSISTANT else self.settings.owner_phone_number,
                purpose=str(start_msg.get("purpose") or "").strip(),
                user_location=initial_loc,
                call_sid=f"mobile-{self.session_id}",
            )

        if not ctx.call_sid:
            ctx.call_sid = f"mobile-{self.session_id}"

        # Owner-only device control: unauthenticated callers become general public NUVOS assistant.
        if ctx.mode in OWNER_CONTROL_MODES and not trusted:
            logger.warning("Owner control denied for untrusted mobile session %s.", self.session_id)
            ctx = dataclasses.replace(
                ctx,
                mode=CallMode.PUBLIC_ASSISTANT,
                owner_name="",
                phone_number="",
            )

        if ctx.mode != CallMode.PUBLIC_ASSISTANT:
            ctx.live_context = self.memory.build_phone_context(
                owner_name=ctx.owner_name or self.settings.owner_name,
                phone_number=ctx.phone_number,
                contact_name=ctx.contact_name,
            )
        return ctx

    def _owner_trusted(self, start_msg: dict[str, Any]) -> bool:
        if self._token_auth:
            return True
        client_host = getattr(getattr(self.ws, "client", None), "host", "") or ""
        return is_trusted_connection(
            dict(self.ws.headers),
            client_host,
            self.settings.mobile_companion_secret,
            str(start_msg.get("secret") or ""),
            allow_lan_trust=getattr(self.settings, "allow_lan_trust", False),
        )

    async def run(self) -> None:
        await self.ws.accept()
        recv_task: asyncio.Task[None] | None = None
        stop_event = asyncio.Event()

        try:
            while not stop_event.is_set():
                msg = await self.ws.receive()
                if msg.get("type") == "websocket.disconnect":
                    break

                raw_bytes = msg.get("bytes")
                if raw_bytes and self._gemini_session is not None:
                    for entry in self._pending_confirmations.values():
                        entry["audio_after_prompt"] = True
                    await self._gemini_session.send_realtime_input(
                        audio=types.Blob(
                            data=raw_bytes,
                            mime_type="audio/pcm;rate=16000",
                        )
                    )
                    continue

                raw_text = msg.get("text")
                if not raw_text:
                    continue
                if len(raw_text) > _MAX_WS_TEXT_BYTES:
                    await self.ws.send_json({"type": "error", "message": "Message too large."})
                    continue
                try:
                    payload = json.loads(raw_text)
                except ValueError:
                    await self.ws.send_json({"type": "error", "message": "Invalid JSON message."})
                    continue
                if not isinstance(payload, dict):
                    continue
                msg_type = payload.get("type")

                if msg_type == "mobile_telemetry" and self.mobile_controller is not None:
                    self.mobile_controller.update_telemetry(
                        self.session_id,
                        {
                            k: payload.get(k)
                            for k in ("battery_pct", "charging", "platform", "torch_on")
                            if k in payload
                        },
                    )
                    continue
                if msg_type == "user_location":
                    await self._apply_location_payload(payload)
                    continue
                if msg_type == "mobile_action_ack":
                    ack_cid = str(payload.get("challenge_id") or "").strip()
                    ack_ok = bool(payload.get("confirmed"))
                    if ack_cid and ack_ok:
                        for entry in self._pending_confirmations.values():
                            if entry.get("challenge_id") == ack_cid:
                                entry["acked_via_ui"] = True
                    logger.info(
                        "Phone ack for %s ok=%s challenge=%s",
                        payload.get("command_id"),
                        payload.get("ok"),
                        ack_cid,
                    )
                    continue

                if msg_type == "start" and not self._started:
                    self._started = True
                    self.ctx = self._resolve_context(payload)
                    if self.ctx.user_location.get("lat") is not None and not self.ctx.user_location.get("city"):
                        await self._apply_location_payload(self.ctx.user_location)
                    if (
                        self.mobile_controller is not None
                        and self.ctx.mode in OWNER_CONTROL_MODES
                    ):
                        self.mobile_controller.register_ws(
                            self.session_id, self.ws.send_json, label="mobile_call"
                        )
                        self._ws_registered = True
                    gemini_session = await self._open_live_session()

                    await self.ws.send_json(
                        {
                            "type": "ready",
                            "model": self._active_live_model or self.settings.gemini_live_model,
                            "voice": self.settings.gemini_live_voice,
                            "mode": self.ctx.mode.value,
                        }
                    )

                    recv_task = asyncio.create_task(
                        self._gemini_to_mobile_loop(stop_event)
                    )
                    await gemini_session.send_client_content(
                        turns=types.Content(
                            role="user",
                            parts=[types.Part.from_text(text=build_opening_trigger(self.ctx))],
                        ),
                        turn_complete=True,
                    )
                elif msg_type == "stop":
                    stop_event.set()
                    break

        except WebSocketDisconnect:
            logger.info("Mobile call WebSocket disconnected (%s).", self.session_id)
        except Exception as exc:
            logger.exception("Mobile call WebSocket error: %s", exc)
            try:
                await self.ws.send_json({"type": "error", "message": "Call connection error."})
            except Exception:
                pass
        finally:
            stop_event.set()
            if recv_task is not None:
                recv_task.cancel()
                try:
                    await recv_task
                except asyncio.CancelledError:
                    pass
                except Exception:
                    pass
            if self._ws_registered and self.mobile_controller is not None:
                self.mobile_controller.unregister_ws(self.session_id)
                self._ws_registered = False
            await self._close_live_session()
            self._persist_call_log()

    async def _gemini_to_mobile_loop(self, stop_event: asyncio.Event) -> None:
        try:
            while not stop_event.is_set() and self._gemini_session is not None:
                gemini_session = self._gemini_session
                yielded_any = False
                async for msg in gemini_session.receive():
                    yielded_any = True
                    if stop_event.is_set():
                        break

                    self._handle_control_messages(msg)

                    sc = getattr(msg, "server_content", None)
                    if sc is not None:
                        interrupted = bool(getattr(sc, "interrupted", False))
                        if interrupted:
                            await self.ws.send_json({"type": "clear"})

                        in_tr = getattr(sc, "input_transcription", None)
                        if in_tr and getattr(in_tr, "text", None):
                            txt = in_tr.text.strip()
                            _append_transcript_line(self.record, f"Caller: {txt}")
                            await self.ws.send_json(
                                {"type": "transcript", "speaker": "caller", "text": txt}
                            )

                        if not interrupted:
                            out_tr = getattr(sc, "output_transcription", None)
                            if out_tr and getattr(out_tr, "text", None):
                                txt = out_tr.text.strip()
                                _append_transcript_line(self.record, f"Olirm: {txt}")
                                await self.ws.send_json(
                                    {"type": "transcript", "speaker": "nuvos", "text": txt}
                                )

                            model_turn = getattr(sc, "model_turn", None)
                            if model_turn and getattr(model_turn, "parts", None):
                                for part in model_turn.parts:
                                    inline = getattr(part, "inline_data", None)
                                    audio_data = getattr(inline, "data", None) if inline else None
                                    if audio_data:
                                        await self.ws.send_bytes(audio_data)

                    await self._handle_tool_calls(msg, gemini_session)

                if self._go_away_requested and await self._maybe_reconnect_on_go_away(stop_event):
                    continue
                if not yielded_any:
                    break
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.debug("Mobile Gemini receive loop ended: %s", exc)

    def _persist_call_log(self) -> None:
        if not self._started and not self.record.transcript_lines:
            return
        if self.ctx.mode == CallMode.PUBLIC_ASSISTANT:
            return
        direction = (
            "mobile_inbound"
            if self.ctx.mode == CallMode.INBOUND_BUSY
            else "mobile_outbound"
        )
        summary = self.record.summary or self.ctx.purpose or f"{direction} ({self.ctx.mode.value})"
        transcript = "\n".join(self.record.transcript_lines)
        try:
            self.memory.log_call(
                call_sid=self.ctx.call_sid or f"mobile-{self.session_id}",
                direction=direction,
                contact_name=self.ctx.contact_name or self.ctx.owner_name,
                phone_number=self.ctx.phone_number,
                summary=summary,
                urgent=self.record.urgent,
                transcript=transcript,
            )
        except Exception as exc:
            logger.error("Failed to persist mobile call log: %s", exc)


def _allowed_bridge_hosts(settings: NuvosSettings) -> set[str]:
    hosts = {"localhost", "127.0.0.1", "::1", "[::1]", "testserver"}
    bind_host = (settings.phone_bridge_host or "").strip().lower()
    if bind_host and bind_host not in {"0.0.0.0", "::"}:
        hosts.add(bind_host)
    extra_raw = os.getenv("ALLOWED_BRIDGE_HOSTS", "").strip()
    for item in extra_raw.split(","):
        clean = item.strip().lower()
        if clean:
            hosts.add(clean)
    return hosts


def _derive_ws_url(request: Request, settings: NuvosSettings) -> str:
    if settings.twilio_public_url:
        base = settings.twilio_public_url.rstrip("/")
        if base.startswith("https://"):
            return "wss://" + base[len("https://") :] + "/ws/media-stream"
        if base.startswith("http://"):
            return "ws://" + base[len("http://") :] + "/ws/media-stream"
        return base + "/ws/media-stream"

    raw_host = (request.headers.get("host") or "").strip()
    fallback_host = f"localhost:{settings.phone_bridge_port}"
    host_only = raw_host.split(":")[0].strip().lower() if raw_host and not raw_host.startswith("[") else raw_host.split("]")[0].strip().lower() + ("]" if raw_host.startswith("[") else "")
    if raw_host and host_only in _allowed_bridge_hosts(settings) and re.fullmatch(r"[A-Za-z0-9.\[\]:-]+", raw_host):
        host = raw_host
    else:
        host = fallback_host
    scheme = "wss" if request.url.scheme == "https" else "ws"
    return f"{scheme}://{host}/ws/media-stream"


def _build_stream_twiml(ws_url: str, parameters: dict[str, str]) -> str:
    param_xml = "\n".join(
        f'      <Parameter name="{xml_escape(k)}" value="{xml_escape(v)}" />'
        for k, v in parameters.items()
        if v
    )
    if param_xml:
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<Response>\n"
            "  <Connect>\n"
            f'    <Stream url="{xml_escape(ws_url)}">\n'
            f"{param_xml}\n"
            "    </Stream>\n"
            "  </Connect>\n"
            "</Response>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<Response>\n"
        "  <Connect>\n"
        f'    <Stream url="{xml_escape(ws_url)}" />\n'
        "  </Connect>\n"
        "</Response>"
    )


def create_app(
    settings: NuvosSettings | None = None,
    memory: MemoryStore | None = None,
    context_store: CallContextStore | None = None,
    session_factory: Callable[[str, types.LiveConnectConfig], Any] | None = None,
    mobile_controller: MobileController | None = None,
    openjarvis_bridge: OpenJarvisBridge | None = None,
    earthglide_bridge: EarthGlideBridge | None = None,
) -> Starlette:
    """Create the Starlette ASGI app serving Twilio webhooks and Gemini Live media streams."""
    cfg = settings or get_settings()
    mem = memory or MemoryStore(cfg.memory_db)
    store = context_store or CallContextStore()
    mobile = mobile_controller or MobileController(cfg, mem)
    jarvis = openjarvis_bridge or OpenJarvisBridge(cfg)
    earthglide = earthglide_bridge or EarthGlideBridge(cfg)
    ultron = OpenUltronBridge(cfg)
    active_calls = {"count": 0}
    ws_limiter = _WebSocketRateLimiter()
    register_hits: dict[str, deque[float]] = {}
    register_lock = threading.Lock()

    def _request_trusted(request: Request) -> bool:
        provided = request.headers.get("x-nuvos-secret") or request.query_params.get("secret") or ""
        client_host = request.client.host if request.client else ""
        return is_trusted_connection(
            dict(request.headers),
            client_host,
            cfg.mobile_companion_secret,
            provided,
            allow_lan_trust=getattr(cfg, "allow_lan_trust", False),
        )

    def _status_payload() -> dict[str, Any]:
        return {
            "status": "ok",
            "model": cfg.gemini_live_model,
            "voice": cfg.gemini_live_voice,
            "owner": cfg.owner_name,
            "active_calls": active_calls["count"],
            "openjarvis": jarvis.get_status_snapshot(),
            "openultron": ultron.get_status_snapshot(),
            "earthglide": earthglide.get_status_snapshot(),
            "mobile": mobile.get_status_snapshot(),
        }

    async def dashboard(request: Request) -> Response:
        if not _request_trusted(request):
            return JSONResponse({"error": "Owner dashboard is private."}, status_code=403)
        snap = _status_payload()
        return HTMLResponse(
            render_dashboard_3d_html(
                owner_name=cfg.owner_name,
                live_model=cfg.gemini_live_model,
                live_voice=cfg.gemini_live_voice,
                openjarvis_status=snap["openjarvis"],
                mobile_status=snap["mobile"],
            )
        )

    async def api_status(request: Request) -> JSONResponse:
        if not _request_trusted(request):
            return JSONResponse({"error": "forbidden"}, status_code=403)
        return JSONResponse(_status_payload())

    async def web_manifest(_request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "name": "Olirm",
                "short_name": "Olirm",
                "start_url": "/call?mode=owner_command",
                "display": "standalone",
                "background_color": "#ffffff",
                "theme_color": "#ffffff",
                "description": "Talk live with Olirm.",
                "icons": [
                    {
                        "src": "/icon-192.png",
                        "sizes": "192x192",
                        "type": "image/png",
                        "purpose": "any maskable",
                    },
                    {
                        "src": "/icon-512.png",
                        "sizes": "512x512",
                        "type": "image/png",
                        "purpose": "any maskable",
                    },
                ],
            },
            media_type="application/manifest+json",
        )

    async def serve_icon(request: Request) -> Response:
        filename = request.url.path.lstrip("/")
        if filename not in {
            "apple-touch-icon.png",
            "apple-touch-icon-180x180.png",
            "apple-touch-icon-precomposed.png",
            "icon-192.png",
            "icon-512.png",
            "favicon.png",
        }:
            return Response(status_code=404)
        icon_path = cfg.root_dir / "assets" / filename
        if not icon_path.exists():
            return Response(status_code=404)
        return FileResponse(icon_path, media_type="image/png")

    async def api_mobile_command(request: Request) -> JSONResponse:
        if not _request_trusted(request):
            return JSONResponse({"error": "forbidden"}, status_code=403)
        try:
            data = await request.json()
        except ValueError:
            return JSONResponse({"ok": False, "error": "Invalid JSON payload."}, status_code=400)
        if not isinstance(data, dict):
            return JSONResponse({"ok": False, "error": "JSON object required."}, status_code=400)
        action = str(data.get("action") or "").strip()
        params = data.get("params") if isinstance(data.get("params"), dict) else {}
        # Sensitive actions are never fired from the HTTP API; they need the live voice confirm gate.
        if action in {"send_whatsapp", "dial_or_sms", "touch"}:
            return JSONResponse(
                {"ok": False, "error": "Sensitive actions require voice confirmation on a live call."},
                status_code=400,
            )
        return JSONResponse(await mobile.execute_action(action, params))

    async def api_openjarvis_execute(request: Request) -> JSONResponse:
        if not _request_trusted(request):
            return JSONResponse({"error": "forbidden"}, status_code=403)
        try:
            data = await request.json()
        except ValueError:
            return JSONResponse({"ok": False, "error": "Invalid JSON payload."}, status_code=400)
        if not isinstance(data, dict):
            return JSONResponse({"ok": False, "error": "JSON object required."}, status_code=400)
        command = str(data.get("command") or "status").strip().lower()
        if command == "status":
            snap = _status_payload()
            return JSONResponse(
                {
                    "ok": True,
                    "summary": (
                        f"OpenJarvis {'online' if snap['openjarvis']['available'] else 'offline'}; "
                        f"mobile ws={snap['mobile']['ws_connected_count']}, "
                        f"adb={'ready' if snap['mobile']['adb_available'] else 'offline'}."
                    ),
                    "status": snap,
                }
            )
        if command == "owner_status":
            return JSONResponse({"ok": True, "owner_status": mem.get_owner_status()})
        if command == "notes":
            return JSONResponse({"ok": True, "notes": mem.get_recent_calls(limit=5)})
        return JSONResponse({"ok": False, "error": f"Unsupported command '{command}'."}, status_code=400)

    async def health(request: Request) -> JSONResponse:
        if not _request_trusted(request):
            return JSONResponse({"status": "ok"})
        return JSONResponse(
            {
                "status": "ok",
                "model": cfg.gemini_live_model,
                "voice": cfg.gemini_live_voice,
                "owner": cfg.owner_name,
                "owner_status": mem.get_owner_status(),
                "active_calls": active_calls["count"],
            }
        )

    async def twiml_inbound(request: Request) -> Response:
        form = await request.form()
        form_dict = {str(k): str(v) for k, v in form.items()}
        if cfg.twilio_auth_token or not _request_trusted(request):
            if not verify_twilio_signature(request, form_dict, cfg.twilio_auth_token, cfg.twilio_public_url):
                return JSONResponse({"ok": False, "error": "Invalid webhook signature."}, status_code=403)
        from_number = form_dict.get("From", "").strip()
        call_sid = form_dict.get("CallSid", "").strip()
        ws_url = _derive_ws_url(request, cfg)
        twiml = _build_stream_twiml(
            ws_url,
            {
                "mode": CallMode.INBOUND_BUSY.value,
                "from_number": from_number,
                "call_sid": call_sid,
            },
        )
        return Response(content=twiml, media_type="application/xml")

    async def twiml_outbound(request: Request) -> Response:
        form_dict: dict[str, str] = {}
        try:
            form = await request.form()
            form_dict = {str(k): str(v) for k, v in form.items()}
        except Exception:
            form_dict = {}
        if cfg.twilio_auth_token or not _request_trusted(request):
            if not verify_twilio_signature(request, form_dict, cfg.twilio_auth_token, cfg.twilio_public_url):
                return JSONResponse({"ok": False, "error": "Invalid webhook signature."}, status_code=403)
        token = str(request.query_params.get("token") or "").strip()
        ws_url = _derive_ws_url(request, cfg)
        twiml = _build_stream_twiml(ws_url, {"token": token})
        return Response(content=twiml, media_type="application/xml")

    async def register_call(request: Request) -> JSONResponse:
        trusted = _request_trusted(request)
        if not trusted:
            ip_key = _resolve_client_ip(
                dict(request.headers),
                request.client.host if request.client else "unknown",
            )
            now_m = time.monotonic()
            with register_lock:
                dq = register_hits.setdefault(ip_key, deque())
                cutoff = now_m - 60.0
                while dq and dq[0] < cutoff:
                    dq.popleft()
                if len(dq) >= 10:
                    return JSONResponse({"ok": False, "error": "Too many call registrations."}, status_code=429)
                dq.append(now_m)
        try:
            data = await request.json()
        except ValueError:
            return JSONResponse({"ok": False, "error": "Invalid JSON payload."}, status_code=400)
        if not isinstance(data, dict):
            return JSONResponse({"ok": False, "error": "JSON object required."}, status_code=400)
        mode_str = str(data.get("mode") or CallMode.OUTBOUND_OTHER.value)
        try:
            mode = CallMode(mode_str)
        except ValueError:
            mode = CallMode.OUTBOUND_OTHER
        if mode in OWNER_CONTROL_MODES and not trusted:
            return JSONResponse(
                {"error": "Owner-mode call tokens can only be registered by the owner."},
                status_code=403,
            )
        if cfg.mobile_companion_secret and mode != CallMode.PUBLIC_ASSISTANT and not trusted:
            return JSONResponse(
                {"error": "Authentication required to register non-public calls."},
                status_code=403,
            )
        requested_token = str(data.get("token") or "").strip() if trusted else None
        ctx = CallSessionContext(
            mode=mode,
            owner_name=str(data.get("owner_name") or cfg.owner_name)[:80],
            contact_name=str(data.get("contact_name") or "")[:80],
            phone_number=str(data.get("phone_number") or "")[:32],
            purpose=str(data.get("purpose") or "")[:240],
        )
        token = store.put(ctx, token=requested_token or None)
        return JSONResponse({"token": token})

    async def media_stream_ws(websocket: WebSocket) -> None:
        client_host = websocket.client.host if websocket.client else "unknown"
        ip_key = _resolve_client_ip(dict(websocket.headers), client_host)
        allowed, reason = ws_limiter.try_acquire(ip_key)
        if not allowed:
            await websocket.close(code=4429, reason=reason)
            return
        if cfg.twilio_auth_token and not is_trusted_connection(
            dict(websocket.headers),
            client_host,
            cfg.mobile_companion_secret,
            websocket.query_params.get("secret") or "",
            allow_lan_trust=getattr(cfg, "allow_lan_trust", False),
        ):
            ws_limiter.release(ip_key)
            await websocket.close(code=4403, reason="unauthorized")
            return
        active_calls["count"] += 1
        try:
            bridge = TwilioGeminiBridgeSession(
                websocket=websocket,
                settings=cfg,
                memory=mem,
                context_store=store,
                session_factory=session_factory,
            )
            bridge.mobile_controller = mobile
            bridge.openjarvis_bridge = jarvis
            bridge.earthglide_bridge = earthglide
            await bridge.run()
        finally:
            active_calls["count"] = max(0, active_calls["count"] - 1)
            ws_limiter.release(ip_key)

    async def mobile_call_page(request: Request) -> HTMLResponse:
        token = str(request.query_params.get("token") or "").strip()
        stored = store.get(token, consume=False) if token else None
        if stored is not None:
            html_doc = render_mobile_call_html(
                token=token,
                mode=stored.mode.value,
                owner_name="" if stored.mode == CallMode.PUBLIC_ASSISTANT else (stored.owner_name or cfg.owner_name),
                contact_name=stored.contact_name,
                purpose=stored.purpose,
                voice=cfg.gemini_live_voice,
            )
        else:
            trusted = _request_trusted(request)
            if trusted:
                mode = str(request.query_params.get("mode") or CallMode.OWNER_COMMAND.value).strip()
                owner_name = "" if mode == CallMode.PUBLIC_ASSISTANT.value else cfg.owner_name
            else:
                # Never leak owner identity or private config on untrusted /call?mode=... requests.
                mode = CallMode.PUBLIC_ASSISTANT.value
                owner_name = ""
            contact_name = str(request.query_params.get("contact_name") or "").strip()
            purpose = str(request.query_params.get("purpose") or "").strip()
            html_doc = render_mobile_call_html(
                token="",
                mode=mode,
                owner_name=owner_name,
                contact_name=contact_name,
                purpose=purpose,
                voice=cfg.gemini_live_voice,
            )
        return HTMLResponse(content=html_doc)

    async def mobile_call_ws(websocket: WebSocket) -> None:
        client_host = websocket.client.host if websocket.client else "unknown"
        ip_key = _resolve_client_ip(dict(websocket.headers), client_host)
        allowed, reason = ws_limiter.try_acquire(ip_key)
        if not allowed:
            await websocket.close(code=4429, reason=reason)
            return
        active_calls["count"] += 1
        try:
            bridge = MobileGeminiBridgeSession(
                websocket=websocket,
                settings=cfg,
                memory=mem,
                context_store=store,
                session_factory=session_factory,
            )
            bridge.mobile_controller = mobile
            bridge.openjarvis_bridge = jarvis
            bridge.earthglide_bridge = earthglide
            await bridge.run()
        finally:
            active_calls["count"] = max(0, active_calls["count"] - 1)
            ws_limiter.release(ip_key)

    async def mobile_companion_ws(websocket: WebSocket) -> None:
        """Lightweight pairing socket so a phone on a regular call can receive device commands."""
        client_host = websocket.client.host if websocket.client else ""
        ip_key = _resolve_client_ip(dict(websocket.headers), client_host or "unknown")
        allowed, reason = ws_limiter.try_acquire(ip_key)
        if not allowed:
            await websocket.close(code=4429, reason=reason)
            return
        provided = websocket.query_params.get("secret") or ""
        await websocket.accept()
        if not is_trusted_connection(
            dict(websocket.headers),
            client_host,
            cfg.mobile_companion_secret,
            provided,
            allow_lan_trust=getattr(cfg, "allow_lan_trust", False),
        ):
            ws_limiter.release(ip_key)
            await websocket.send_json({"type": "error", "message": "Pairing not authorized."})
            await websocket.close(code=4403)
            return
        session_id = f"companion-{uuid.uuid4().hex[:8]}"
        mobile.register_ws(session_id, websocket.send_json, label="companion")
        try:
            await websocket.send_json({"type": "ready", "mode": "companion"})
            while True:
                text = await websocket.receive_text()
                if len(text) > _MAX_WS_TEXT_BYTES:
                    await websocket.send_json({"type": "error", "message": "Message too large."})
                    await websocket.close(code=1009)
                    return
                try:
                    payload = json.loads(text)
                except ValueError:
                    continue
                if isinstance(payload, dict) and payload.get("type") == "mobile_telemetry":
                    mobile.update_telemetry(
                        session_id,
                        {
                            k: payload.get(k)
                            for k in ("battery_pct", "charging", "platform", "torch_on")
                            if k in payload
                        },
                    )
        except WebSocketDisconnect:
            pass
        finally:
            mobile.unregister_ws(session_id)
            ws_limiter.release(ip_key)

    app = Starlette(
        debug=False,
        routes=[
            Route("/", dashboard, methods=["GET"]),
            Route("/dashboard", dashboard, methods=["GET"]),
            Route("/manifest.webmanifest", web_manifest, methods=["GET"]),
            Route("/apple-touch-icon.png", serve_icon, methods=["GET"]),
            Route("/apple-touch-icon-180x180.png", serve_icon, methods=["GET"]),
            Route("/apple-touch-icon-precomposed.png", serve_icon, methods=["GET"]),
            Route("/icon-192.png", serve_icon, methods=["GET"]),
            Route("/icon-512.png", serve_icon, methods=["GET"]),
            Route("/favicon.png", serve_icon, methods=["GET"]),
            Route("/health", health, methods=["GET"]),
            Route("/api/status", api_status, methods=["GET"]),
            Route("/api/mobile/command", api_mobile_command, methods=["POST"]),
            Route("/api/openjarvis/execute", api_openjarvis_execute, methods=["POST"]),
            Route("/call", mobile_call_page, methods=["GET"]),
            Route("/twiml/inbound", twiml_inbound, methods=["POST"]),
            Route("/twiml/outbound", twiml_outbound, methods=["POST"]),
            Route("/calls/register", register_call, methods=["POST"]),
            WebSocketRoute("/ws/media-stream", media_stream_ws),
            WebSocketRoute("/ws/mobile-call", mobile_call_ws),
            WebSocketRoute("/ws/mobile-companion", mobile_companion_ws),
        ],
        middleware=[
            Middleware(SecurityHeadersMiddleware),
            Middleware(RequestSizeAndRateLimitMiddleware),
            Middleware(
                CORSMiddleware,
                allow_origins=_allowed_cors_origins(),
                allow_credentials=True,
                allow_methods=["GET", "POST", "OPTIONS"],
                allow_headers=["Content-Type", "Authorization", "X-Nuvos-Secret", "X-CSRF-Token"],
            ),
        ],
    )
    app.state.settings = cfg
    app.state.memory = mem
    app.state.context_store = store
    app.state.mobile_controller = mobile
    app.state.openjarvis_bridge = jarvis
    app.state.earthglide_bridge = earthglide
    return app


app = create_app()


if __name__ == "__main__":
    cfg = get_settings()
    uvicorn.run(app, host=cfg.phone_bridge_host, port=cfg.phone_bridge_port)
