"""Verification suite for NUVOS 3D interfaces, OpenJarvis bridge, and Phone-Call Mobile Control."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

os.environ["NUVOS_DISABLE_TOASTS"] = "1"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from google.genai import types
import httpx
from starlette.testclient import TestClient

from config.settings import NuvosSettings
from core.memory import MemoryStore
from core.mobile_controller import MobileController
from core.openjarvis_bridge import OpenJarvisBridge
from core.safety import SafetyGate, SafetyTier
from server.phone_prompts import CallMode, CallSessionContext
from server.twilio_bridge import (
    CallContextStore,
    _ActiveCallRecord,
    _phone_tool_declarations,
    create_app,
    execute_phone_tool_async,
)
from tools.mobile_control_tools import build_mobile_control_tools
from tools.registry import ToolRegistry


class _MobileControlMockGemini:
    """Mock Gemini Live session emitting safe and confirmation-gated mobile tool calls."""

    def __init__(self, captured: dict[str, Any]) -> None:
        self.captured = captured
        self._queue: asyncio.Queue[Any | None] = asyncio.Queue()

    async def send_client_content(self, *, turns: Any = None, turn_complete: bool = True) -> None:
        self.captured["opening"].append(turns)
        # Step 1: non-destructive app launch
        await self._queue.put(
            SimpleNamespace(
                server_content=None,
                tool_call=SimpleNamespace(
                    function_calls=[
                        SimpleNamespace(
                            id="mc-1",
                            name="mobile_open_app",
                            args={"app_name": "youtube"},
                        )
                    ]
                ),
            )
        )

    async def send_realtime_input(self, *, audio: Any = None, **kwargs: Any) -> None:
        if audio is not None and len(self.captured["audio"]) == 0:
            self.captured["audio"].append(audio.data)
            # Step 2: unconfirmed sensitive WhatsApp send -> should trigger confirmation prompt
            await self._queue.put(
                SimpleNamespace(
                    server_content=None,
                    tool_call=SimpleNamespace(
                        function_calls=[
                            SimpleNamespace(
                                id="mc-2",
                                name="mobile_send_whatsapp",
                                args={"recipient": "Hassan", "message": "I am on my way", "confirmed": False},
                            )
                        ]
                    ),
                )
            )
        elif audio is not None:
            self.captured["audio"].append(audio.data)
            # Step 3: owner confirms -> send succeeds
            await self._queue.put(
                SimpleNamespace(
                    server_content=None,
                    tool_call=SimpleNamespace(
                        function_calls=[
                            SimpleNamespace(
                                id="mc-3",
                                name="mobile_send_whatsapp",
                                args={"recipient": "Hassan", "message": "I am on my way", "confirmed": True},
                            )
                        ]
                    ),
                )
            )

    async def send_tool_response(self, *, function_responses: Any) -> None:
        self.captured["responses"].extend(function_responses)
        if len(self.captured["responses"]) >= 3:
            await self._queue.put(None)

    async def receive(self):
        while True:
            item = await self._queue.get()
            if item is None:
                break
            yield item


class _SessionCM:
    def __init__(self, sess: _MobileControlMockGemini) -> None:
        self._sess = sess

    async def __aenter__(self) -> _MobileControlMockGemini:
        return self._sess

    async def __aexit__(self, *_args: Any) -> None:
        return None


async def verify_mobile_control_async() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        db_path = tmp / "mob_test.db"
        mem = MemoryStore(db_path)
        mem.set_contact("Hassan", "+923001112233", relationship="partner")

        # Create a fake adb binary path so find_adb_binary() succeeds cleanly
        fake_adb = tmp / "adb.exe"
        fake_adb.write_text("", encoding="utf-8")

        settings = NuvosSettings(
            memory_db=db_path,
            gemini_api_key="test-key",
            owner_name="Abdullah",
            owner_phone_number="+923009998877",
            adb_executable=str(fake_adb),
            mobile_adb_target="192.168.1.55:5555",
            ntfy_topic="nuvos-test-topic",
        )

        print("=== 1. OpenJarvisBridge & ToolRegistry Mobile Group ===")
        bridge = OpenJarvisBridge(settings)
        oj_snap = bridge.get_status_snapshot()
        assert "engine" in oj_snap and oj_snap["repo"] == "https://github.com/open-jarvis/OpenJarvis"

        adb_calls: list[list[str]] = []

        async def _mock_adb(cmd: list[str], _timeout: float) -> tuple[int, str, str]:
            adb_calls.append(cmd[1:])
            if "devices" in cmd:
                return 0, "List of devices attached\n192.168.1.55:5555\tdevice\n", ""
            return 0, "OK", ""

        ntfy_posts: list[tuple[str, dict[str, str], bytes]] = []

        def _mock_http() -> httpx.AsyncClient:
            def _handler(req: httpx.Request) -> httpx.Response:
                ntfy_posts.append((str(req.url), dict(req.headers), req.content))
                return httpx.Response(200, json={"id": "msg1"})

            return httpx.AsyncClient(transport=httpx.MockTransport(_handler))

        controller = MobileController(
            settings,
            mem,
            adb_runner=_mock_adb,
            http_client_factory=_mock_http,
        )
        registry = ToolRegistry()
        registry.register_many(build_mobile_control_tools(controller))
        assert len(registry.tools) == 7
        pruned = {t["name"] for t in registry.select_schemas_for_query("turn on flashlight on my phone")}
        assert {"mobile_hardware_control", "mobile_open_app", "mobile_get_status"}.issubset(pruned), pruned
        print("OK: OpenJarvisBridge snapshot & Mobile ToolRegistry pruning verified.")

        print("\n=== 2. MobileController Tri-Transport (WS + ADB + ntfy) ===")
        ws_packets: list[dict[str, Any]] = []

        async def _fake_ws_send(pkt: dict[str, Any]) -> None:
            ws_packets.append(pkt)

        controller.register_ws("sess-1", _fake_ws_send, label="test_ws")
        controller.update_telemetry("sess-1", {"battery_pct": 84, "charging": True, "platform": "Android"})
        res_ws = await controller.execute_action("hardware", {"feature": "flashlight", "state": "on"})
        assert res_ws["ok"] is True
        assert "live_call_ws" in res_ws["transports"]
        assert any(t.startswith("adb:") for t in res_ws["transports"])
        assert ws_packets[-1]["type"] == "mobile_command" and ws_packets[-1]["feature"] == "flashlight"
        assert controller.get_status_snapshot()["telemetry"]["battery_pct"] == 84

        # Unregister WS & disable ADB device -> ntfy fallback should fire
        controller.unregister_ws("sess-1")

        async def _no_adb(_cmd: list[str], _timeout: float) -> tuple[int, str, str]:
            return 0, "List of devices attached\n", ""

        ntfy_only = MobileController(settings, mem, adb_runner=_no_adb, http_client_factory=_mock_http)
        res_ntfy = await ntfy_only.execute_action("navigate", {"destination": "FAST NUCES Chiniot"})
        assert res_ntfy["ok"] is True and res_ntfy["transports"] == ["ntfy"]
        assert len(ntfy_posts) == 1 and "maps/dir" in ntfy_posts[0][1].get("click", "")
        print("OK: WS, Wireless ADB, and ntfy fallback transports verified.")

        print("\n=== 3. SafetyGate & Owner-Only Security Isolation ===")
        gate = SafetyGate()
        assert gate.classify("mobile_send_whatsapp", {"recipient": "Hassan", "message": "Hi"}).tier == SafetyTier.DESTRUCTIVE
        assert gate.classify("mobile_dial_or_sms", {"mode": "sms", "recipient": "Hassan"}).tier == SafetyTier.DESTRUCTIVE
        assert gate.classify("mobile_open_app", {"app_name": "youtube"}).tier == SafetyTier.SAFE

        inbound_names = {
            d.name for d in _phone_tool_declarations(CallSessionContext(mode=CallMode.INBOUND_BUSY))
        }
        owner_names = {
            d.name for d in _phone_tool_declarations(CallSessionContext(mode=CallMode.OWNER_COMMAND))
        }
        assert "mobile_open_app" not in inbound_names and "jarvis_ask_live" not in inbound_names
        assert {"mobile_open_app", "mobile_hardware_control", "mobile_send_whatsapp", "jarvis_ask_live"}.issubset(owner_names)

        blocked = await execute_phone_tool_async(
            "mobile_open_app",
            {"app_name": "youtube"},
            mem,
            CallSessionContext(mode=CallMode.INBOUND_BUSY),
            _ActiveCallRecord(),
            mobile_controller=controller,
        )
        assert blocked["ok"] is False

        from server.phone_prompts import build_phone_system_prompt
        public_ctx = CallSessionContext(
            mode=CallMode.PUBLIC_ASSISTANT,
            owner_name="",
            user_location={"city": "Lahore", "country": "Pakistan", "timezone": "Asia/Karachi"},
        )
        public_prompt = build_phone_system_prompt(public_ctx)
        assert "Kivqen" in public_prompt and "Abdullah" not in public_prompt and "Gemini" not in public_prompt
        public_tools = {d.name for d in _phone_tool_declarations(public_ctx)}
        assert {"get_user_location", "get_live_weather", "lookup_live_info"}.issubset(public_tools)
        assert not ({"mobile_open_app", "save_caller_message", "jarvis_ask_live"} & public_tools)
        print("OK: Owner-only tool isolation & SafetyGate rules verified.")

        print("\n=== 4. Live /ws/mobile-call Device Control + Voice Confirm Gate + 3D Web Deck ===")
        captured: dict[str, Any] = {"opening": [], "audio": [], "responses": []}
        app = create_app(
            settings=settings,
            memory=mem,
            context_store=CallContextStore(),
            session_factory=lambda _m, _c: _SessionCM(_MobileControlMockGemini(captured)),
            mobile_controller=controller,
            openjarvis_bridge=bridge,
        )
        with TestClient(app) as client:
            deck_resp = client.get("/")
            assert deck_resp.status_code == 200 and "nuvosReactor3dCanvas" in deck_resp.text
            call_resp = client.get("/call?mode=owner_command")
            assert call_resp.status_code == 200 and "nuvosCall3dCanvas" in call_resp.text
            assert "owner_command" in call_resp.text and "mobile_command" in call_resp.text

            status_resp = client.get("/api/status")
            assert status_resp.status_code == 200 and status_resp.json()["openjarvis"]["repo"].endswith("OpenJarvis")

            oj_exec = client.post("/api/openjarvis/execute", json={"command": "status"})
            assert oj_exec.status_code == 200 and oj_exec.json()["ok"] is True

            # Untrusted forwarded IP must be rejected on HTTP endpoints
            forged = client.post(
                "/api/mobile/command",
                headers={"x-forwarded-for": "8.8.8.8"},
                json={"action": "open_app", "params": {"app_name": "youtube"}},
            )
            assert forged.status_code == 403

            with client.websocket_connect("/ws/mobile-call") as ws:
                ws.send_json({"type": "start", "mode": "owner_command"})
                ready = ws.receive_json()
                assert ready["type"] == "ready" and ready["mode"] == "owner_command"

                cmd1 = ws.receive_json()
                assert cmd1["type"] == "mobile_command" and cmd1["action"] == "open_app"
                ws.send_json({"type": "mobile_telemetry", "battery_pct": 91, "platform": "iOS"})

                # Send first audio chunk -> unconfirmed mobile_send_whatsapp -> mobile_confirm_prompt
                ws.send_bytes(b"\x01\x02" * 160)
                confirm_pkt = ws.receive_json()
                assert confirm_pkt["type"] == "mobile_confirm_prompt"

                # Send second audio chunk -> confirmed=True -> WhatsApp mobile_command
                ws.send_bytes(b"\x03\x04" * 160)
                cmd2 = ws.receive_json()
                assert cmd2["type"] == "mobile_command" and cmd2["action"] == "send_whatsapp"
                assert "wa.me/923001112233" in cmd2["uri"]
                ws.send_json({"type": "stop"})

        assert captured["responses"][0].response["ok"] is True
        assert captured["responses"][1].response.get("needs_confirmation") is True
        assert captured["responses"][2].response["ok"] is True
        print("OK: Live /ws/mobile-call in-call device control, voice confirm gate & 3D Web Deck verified.")
        print("\nALL 4 MOBILE CONTROL & 3D CHECKS PASSED.")


def main() -> None:
    asyncio.run(verify_mobile_control_async())


if __name__ == "__main__":
    main()
