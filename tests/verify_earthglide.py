"""Verification suite for NUVOS EarthGlide (Skydive-style) integration."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.settings import get_settings
from core.earthglide_bridge import EarthGlideBridge, EarthGlideObservation
from core.memory import MemoryStore
from core.safety import SafetyGate, SafetyTier
from server.phone_prompts import CallMode, CallSessionContext
from server.twilio_bridge import (
    MOBILE_TOOL_NAMES,
    OWNER_CONTROL_MODES,
    _ActiveCallRecord,
    _owner_control_declarations,
    _public_assistant_declarations,
    execute_phone_tool_async,
)
from tools.earthglide_tools import build_earthglide_tools
from tools.registry import ToolRegistry


def main() -> None:
    cfg = get_settings()
    bridge = EarthGlideBridge(cfg)
    snap = bridge.get_status_snapshot()
    print("STATUS:", json.dumps(snap))
    assert snap["repo_present"] is True, "EarthGlide repo should be cloned in vendor/EarthGlide"
    assert snap["engine"] in {"native-rust", "windows-native-python"}
    assert len(snap["instant_commands"]) >= 14

    # 1. Hard blocks
    d_pwd = bridge.guard_action("type", control_name="Password", is_password=True, text="hello")
    assert d_pwd.blocked and not d_pwd.allowed, f"Expected password block, got {d_pwd}"

    d_sec = bridge.guard_action("type", control_name="Note", text="api key is AIzaSyABCDEF12345678901234567890")
    assert d_sec.blocked and not d_sec.allowed, f"Expected secret block, got {d_sec}"

    d_off = bridge.guard_action("click", window_title="1Password - Vault", process_name="1Password", control_name="Copy")
    assert d_off.blocked and not d_off.allowed, f"Expected off-limits block, got {d_off}"

    d_uac = bridge.guard_action("click", window_title="User Account Control", process_name="consent.exe", control_name="Yes")
    assert d_uac.blocked and not d_uac.allowed, f"Expected UAC block, got {d_uac}"

    d_cap = bridge.guard_action("click", window_title="Browser", control_name="Verify you are human reCAPTCHA")
    assert d_cap.blocked and not d_cap.allowed, f"Expected CAPTCHA block, got {d_cap}"

    # 2. Confirmation gates
    d_chat = bridge.guard_action("type", window_title="WhatsApp", process_name="WhatsApp", text="hi", press_enter=True)
    assert d_chat.needs_confirmation and not d_chat.allowed, f"Expected chat enter confirm, got {d_chat}"

    d_chat_ok = bridge.guard_action(
        "type", window_title="WhatsApp", process_name="WhatsApp", text="hi", press_enter=True, confirmed=True
    )
    assert d_chat_ok.allowed, f"Expected confirmed chat enter allowed, got {d_chat_ok}"

    d_del = bridge.guard_action("click", window_title="Explorer", control_name="Delete File")
    assert d_del.needs_confirmation and not d_del.allowed, f"Expected delete confirm, got {d_del}"

    # 3. Instant command matching
    for phrase, expected in [
        ("scroll down", "scroll_down"),
        ("scroll up", "scroll_up"),
        ("close tab", "close_tab"),
        ("new tab", "new_tab"),
        ("zoom in", "zoom_in"),
        ("zoom out", "zoom_out"),
        ("take a screenshot", "screenshot"),
        ("lock the screen", "lock_screen"),
    ]:
        got = bridge.match_instant_command(phrase)
        assert got == expected, f"Instant command mismatch for '{phrase}': {got} != {expected}"

    # 4. Control mismatch refusal
    fake_obs = EarthGlideObservation(
        window_title="Calculator",
        process_name="CalculatorApp",
        controls=[{"id": 1, "name": "Multiply by", "type": "Button", "x": 100, "y": 100, "is_password": False}],
    )
    mismatch = bridge.click_control(control_id=1, expected_name="Equals", _obs=fake_obs)
    assert not mismatch["ok"] and "mismatch" in mismatch["error"].lower(), f"Expected mismatch refusal, got {mismatch}"

    # 5. Live observe + preview & teach modes (read-only)
    obs = bridge.observe_screen(include_screenshot=False)
    print(f"OBSERVE: title={obs.window_title!r} proc={obs.process_name!r} controls={len(obs.controls)} err={obs.error!r}")

    prev = bridge.run_task("close tab", mode="preview")
    assert prev["ok"] and prev["mode"] == "preview" and prev["instant_command"] == "close_tab"

    teach = bridge.run_task("click multiply", mode="teach")
    assert teach["ok"] and teach["mode"] == "teach" and "guide" in teach

    # 6. Stop signal
    assert "stopped" in bridge.stop().lower()
    assert bridge.get_status_snapshot()["stopped"] is True

    # 7. ToolRegistry & SafetyGate
    reg = ToolRegistry()
    eg_tools = build_earthglide_tools(bridge)
    assert len(eg_tools) == 7
    reg.register_many(eg_tools)
    for t in eg_tools:
        assert t.source == "earthglide"
        assert t.name in reg._TOOL_GROUPS["earthglide"]

    sg = SafetyGate()
    assert sg.classify("earthglide_do_task", {"task": "delete old files", "mode": "preview"}).tier == SafetyTier.SAFE
    assert sg.classify("earthglide_do_task", {"task": "delete old files", "mode": "act"}).tier == SafetyTier.DESTRUCTIVE
    assert sg.classify("earthglide_type", {"text": "hello", "press_enter": True}).tier == SafetyTier.DESTRUCTIVE
    assert sg.classify("earthglide_observe", {}).tier == SafetyTier.SAFE

    # 8. Owner-only isolation on twilio_bridge
    owner_names = {d.name for d in _owner_control_declarations()}
    public_names = {d.name for d in _public_assistant_declarations()}
    for name in ("earthglide_observe", "earthglide_do_task", "earthglide_stop"):
        assert name in owner_names, f"{name} missing from owner declarations"
        assert name in MOBILE_TOOL_NAMES, f"{name} missing from MOBILE_TOOL_NAMES"
        assert name not in public_names, f"LEAK: {name} present in public declarations!"

    with tempfile.TemporaryDirectory() as td:
        mem = MemoryStore(Path(td) / "test.db")
        for blocked_mode in (CallMode.PUBLIC_ASSISTANT, CallMode.INBOUND_BUSY, CallMode.OUTBOUND_OTHER):
            assert blocked_mode not in OWNER_CONTROL_MODES
            ctx = CallSessionContext(mode=blocked_mode, owner_name="Owner")
            res = asyncio.run(
                execute_phone_tool_async(
                    "earthglide_do_task",
                    {"task": "scroll down"},
                    mem,
                    ctx,
                    _ActiveCallRecord(),
                    earthglide_bridge=bridge,
                )
            )
            assert not res["ok"] and "owner" in res.get("error", "").lower(), (
                f"Expected block in {blocked_mode}, got {res}"
            )

        ctx_owner = CallSessionContext(mode=CallMode.OWNER_COMMAND, owner_name="Owner")
        res_owner = asyncio.run(
            execute_phone_tool_async(
                "earthglide_stop",
                {},
                mem,
                ctx_owner,
                _ActiveCallRecord(),
                earthglide_bridge=bridge,
            )
        )
        assert res_owner["ok"] is True

    print("EARTHGLIDE_VERIFY_OK")


if __name__ == "__main__":
    main()
