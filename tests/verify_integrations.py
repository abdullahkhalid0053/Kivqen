"""Verification suite for FreeLLMAPI and OpenJarvis integrations inside NUVOS."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["NUVOS_DISABLE_TOASTS"] = "1"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import httpx

from config.settings import NuvosSettings, reload_settings
from core.events import EventBus
from core.fast_path import match_fast_path
from core.llm_router import LLMRouter
from core.unified_runtime import UnifiedRuntime
from core.wake_word import extract_wake_command
from tools.macros import MacroEngine
from tools.openjarvis_tools import build_openjarvis_tools
from tools.registry import ToolRegistry


async def verify_integrations_async() -> None:
    print("=== 1. Settings & .env Integration Fields ===")
    settings = reload_settings()
    assert settings.freellmapi_base_url.startswith("http://localhost:3001")
    assert settings.freellmapi_api_key.startswith("freellmapi-"), "FREELLMAPI_API_KEY missing in .env"
    assert settings.freellmapi_fallback is True
    assert settings.openjarvis_executable.exists(), f"Missing {settings.openjarvis_executable}"
    assert settings.openjarvis_config_path.exists(), f"Missing {settings.openjarvis_config_path}"
    mcp_json_path = settings.openjarvis_config_path.parent / "mcp_servers.json"
    assert mcp_json_path.exists(), f"Missing {mcp_json_path}"
    runtime = UnifiedRuntime(settings)
    assert runtime.openjarvis_ready() is True
    print(
        f"OK: provider={settings.llm_provider}, freellmapi_fallback={settings.freellmapi_fallback}, "
        f"openjarvis_exe={settings.openjarvis_executable.name}, openjarvis_ready={runtime.openjarvis_ready()}"
    )

    print("\n=== 2. LLMRouter FreeLLMAPI Serialization, Routing, Fallback & Vision ===")
    test_settings = NuvosSettings(
        llm_provider="freellmapi",
        gemini_api_key="fake-gemini-key",
        freellmapi_base_url="http://localhost:3001/v1",
        freellmapi_api_key="freellmapi-test-token",
        freellmapi_model="auto",
        freellmapi_fallback=True,
    )
    router = LLMRouter(test_settings)

    sample_schemas = [
        {
            "name": "jarvis_doctor",
            "description": "Check OpenJarvis health.",
            "parameters": {"type": "object", "properties": {}},
        }
    ]
    openai_tools = LLMRouter.build_openai_tools(sample_schemas)
    assert len(openai_tools) == 1 and openai_tools[0]["function"]["name"] == "jarvis_doctor"

    openai_msgs = LLMRouter._to_openai_messages(
        "System test",
        [
            {"role": "user", "content": "Run doctor"},
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [{"id": "call_1", "name": "jarvis_doctor", "arguments": {}}],
            },
            {
                "role": "tool_results",
                "results": [{"id": "call_1", "name": "jarvis_doctor", "output": "4 passed"}],
            },
        ],
    )
    assert [m["role"] for m in openai_msgs] == ["system", "user", "assistant", "tool"]
    assert openai_msgs[3]["tool_call_id"] == "call_1"

    captured_payloads: list[dict] = []

    async def _mock_post(payload: dict) -> tuple[dict, str]:
        captured_payloads.append(payload)
        if len(captured_payloads) == 1:
            router.active_freellmapi_model = "kilo/kilo-auto/free"
            return (
                {
                    "model": "auto",
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": "",
                                "tool_calls": [
                                    {
                                        "id": "call_free_1",
                                        "type": "function",
                                        "function": {
                                            "name": "jarvis_doctor",
                                            "arguments": json.dumps({}),
                                        },
                                    }
                                ],
                            }
                        }
                    ],
                },
                "kilo/kilo-auto/free",
            )
        router.active_freellmapi_model = "kilo/kilo-auto/free"
        return (
            {
                "model": "auto",
                "choices": [{"message": {"role": "assistant", "content": "All systems ready."}}],
            },
            "kilo/kilo-auto/free",
        )

    router._post_freellmapi = _mock_post  # type: ignore[method-assign]
    streamed_chunks: list[str] = []
    resp_tc = await router.chat_turn(
        "System",
        [{"role": "user", "content": "Check Jarvis"}],
        sample_schemas,
        on_text_chunk=streamed_chunks.append,
    )
    assert len(resp_tc.tool_calls) == 1 and resp_tc.tool_calls[0].name == "jarvis_doctor"
    assert router.active_freellmapi_model == "kilo/kilo-auto/free"

    # Gemini -> FreeLLMAPI automatic fallback on 429
    router.set_provider("gemini")

    async def _failing_gemini(*_args: object, **_kwargs: object) -> object:
        raise RuntimeError("429 RESOURCE_EXHAUSTED: quota exceeded")

    router._chat_gemini = _failing_gemini  # type: ignore[method-assign]
    fallback_chunks: list[str] = []
    resp_fb = await router.chat_turn(
        "System",
        [{"role": "user", "content": "Hello"}],
        sample_schemas,
        on_text_chunk=fallback_chunks.append,
    )
    assert resp_fb.text == "All systems ready." and fallback_chunks == ["All systems ready."]

    # FreeLLMAPI vision fallback / direct payload
    router.set_provider("freellmapi")
    vision_txt = await router.analyze_image(b"\x89PNG\r\n\x1a\nFAKE", "What is this?")
    assert vision_txt == "All systems ready."
    assert captured_payloads[-1]["messages"][-1]["content"][1]["image_url"]["url"].startswith(
        "data:image/png;base64,"
    )

    # OpenJarvis provider routing (mocked subprocess) + shared FreeLLMAPI vision
    router.set_provider("openjarvis")

    class _FakeSubproc:
        returncode = 0

        async def communicate(self) -> tuple[bytes, bytes]:
            return (b"OpenJarvis unified reply.", b"")

        def kill(self) -> None:
            pass

        async def wait(self) -> int:
            return 0

    async def _fake_exec(*_args: object, **_kwargs: object) -> _FakeSubproc:
        return _FakeSubproc()

    oj_chunks: list[str] = []
    with patch("asyncio.create_subprocess_exec", side_effect=_fake_exec):
        resp_oj = await router.chat_turn(
            "System",
            [{"role": "user", "content": "Hello Jarvis"}],
            sample_schemas,
            on_text_chunk=oj_chunks.append,
        )
    assert resp_oj.text == "OpenJarvis unified reply." and oj_chunks == ["OpenJarvis unified reply."]
    oj_vision = await router.analyze_image(b"\x89PNG\r\n\x1a\nFAKE", "What is this?")
    assert oj_vision == "All systems ready."
    print("OK: FreeLLMAPI + OpenJarvis routing, tool parsing, Gemini fallback, and vision payload verified.")

    print("\n=== 3. ToolRegistry Smart Pruning & Schema Parity ===")
    registry = ToolRegistry()
    registry.register_many(build_openjarvis_tools(settings))
    all_schemas = registry.export_schemas()
    assert len(all_schemas) == 9, len(all_schemas)
    assert (
        len(LLMRouter.build_gemini_declarations(all_schemas))
        == len(LLMRouter.build_openai_tools(all_schemas))
        == len(LLMRouter.build_ollama_tools(all_schemas))
        == 9
    )
    for prompt in ("run jarvis doctor", "check freellmapi status", "ask jarvis about local AI", "list jarvis skills"):
        pruned_names = {t["name"] for t in registry.select_schemas_for_query(prompt)}
        assert {"jarvis_ask", "jarvis_doctor", "jarvis_skills", "jarvis_telemetry", "freellmapi_status"}.issubset(pruned_names), (
            prompt,
            pruned_names,
        )
    print("OK: ToolRegistry pruning and Gemini/OpenAI/Ollama schema parity verified.")

    # Dual wake words & OpenJarvis/FreeLLMAPI fast-path checks
    matched_j, cmd_j = extract_wake_command("Hey Jarvis, check battery", phrase="nuvos")
    assert matched_j is True and cmd_j == "check battery", (matched_j, cmd_j)
    macros = MacroEngine(settings.macros_file)
    assert match_fast_path("ask jarvis explain RAG", "Abdullah", registry, macros).tool_calls == [  # type: ignore[union-attr]
        ("jarvis_ask", {"query": "explain RAG"})
    ]
    assert match_fast_path("deep research local AI", "Abdullah", registry, macros).tool_calls == [  # type: ignore[union-attr]
        ("jarvis_ask", {"query": "local AI", "research": True})
    ]
    assert match_fast_path("jarvis doctor", "Abdullah", registry, macros).tool_calls == [  # type: ignore[union-attr]
        ("jarvis_doctor", {})
    ]
    assert match_fast_path("open jarvis gui", "Abdullah", registry, macros).tool_calls == [  # type: ignore[union-attr]
        ("jarvis_launch_gui", {})
    ]
    assert match_fast_path("check freellmapi", "Abdullah", registry, macros).tool_calls == [  # type: ignore[union-attr]
        ("freellmapi_status", {"auto_start": True})
    ]
    print("OK: Dual wake word ('Hey Jarvis') & OpenJarvis/FreeLLMAPI fast-paths verified.")

    print("\n=== 4. Live OpenJarvis CLI Execution (doctor, memory list, skills, telemetry & agent templates) ===")
    tools_by_name = {t.name: t for t in registry.tools}
    doc_out = await tools_by_name["jarvis_doctor"].handler()
    assert "1.0.5" in doc_out and "passed" in doc_out.lower(), doc_out
    mem_out = await tools_by_name["jarvis_memory"].handler(action="list")
    assert "failed" not in mem_out.lower() and "traceback" not in mem_out.lower(), mem_out
    skills_out = await tools_by_name["jarvis_skills"].handler(action="list")
    assert "failed" not in skills_out.lower() and "traceback" not in skills_out.lower(), skills_out
    tel_out = await tools_by_name["jarvis_telemetry"].handler(action="stats")
    assert "failed" not in tel_out.lower() and "traceback" not in tel_out.lower(), tel_out
    tmpl_out = await tools_by_name["jarvis_agents"].handler(action="templates")
    assert "code_reviewer" in tmpl_out, tmpl_out

    # Mocked HTTP status check for freellmapi_status
    def _mock_http() -> httpx.AsyncClient:
        handler = lambda request: httpx.Response(200, json={"data": [{"id": "auto"}, {"id": "kilo"}]})
        return httpx.AsyncClient(transport=httpx.MockTransport(handler))

    mocked_tools = {
        t.name: t for t in build_openjarvis_tools(settings, http_client_factory=_mock_http)
    }
    status_out = await mocked_tools["freellmapi_status"].handler(auto_start=False)
    assert "online" in status_out.lower() and "2 available model" in status_out.lower(), status_out
    print(f"OK: jarvis_doctor -> {doc_out}")

    print("\n=== 5. Headless Qt UI Brain Switcher & Tray Menu ===")
    from PyQt6.QtWidgets import QApplication
    from ui.command_center import NuvosCommandCenter
    from ui.hud import NuvosHUD

    app = QApplication.instance() or QApplication(sys.argv)
    events = EventBus()
    switched: list[str] = []
    live_provider = {"name": "gemini"}

    def _on_switch(prov: str) -> None:
        switched.append(prov)
        live_provider["name"] = prov

    center = NuvosCommandCenter(
        events=events,
        on_mic_click=lambda: None,
        on_stop_click=lambda: None,
        on_submit_text=lambda t: None,
        on_toggle_wake=lambda: False,
        on_switch_llm=_on_switch,
        on_set_status=lambda a, m: {"activity": a, "busy": False},
        on_resolve_confirm=lambda ok: None,
        on_switch_to_pill=lambda: None,
        get_dashboard_info=lambda: {
            "mcp_connected": True,
            "mcp_tool_count": 21,
            "openjarvis_ready": True,
            "provider": live_provider["name"],
            "model": "auto",
        },
        initial_provider="gemini",
    )
    center._refresh_telemetry()
    assert center.jarvis_chip.text() == "● OpenJarvis (Ready)"
    assert center.brain_btn.text() == "Brain: Gemini"
    center._handle_toggle_brain()
    assert center.brain_btn.text() == "Brain: FreeLLMAPI"
    center._handle_toggle_brain()
    assert center.brain_btn.text() == "Brain: OpenJarvis"
    center._handle_toggle_brain()
    assert center.brain_btn.text() == "Brain: Ollama (Local)"
    center._handle_toggle_brain()
    assert center.brain_btn.text() == "Brain: Gemini"
    assert switched == ["freellmapi", "openjarvis", "ollama", "gemini"], switched

    hud = NuvosHUD(
        events=events,
        on_mic_click=lambda: None,
        on_stop_click=lambda: None,
        on_toggle_wake=lambda: False,
        on_switch_llm=switched.append,
        on_submit_text=lambda t: None,
        on_quit=lambda: None,
        on_open_center=lambda: None,
        is_center_visible=lambda: False,
        initial_provider="openjarvis",
    )
    assert hud.act_openjarvis.isChecked() and not hud.act_gemini.isChecked()
    hud.close()
    center.allow_close()
    center.close()
    app.processEvents()
    print("OK: UI 4-way Brain button cycling, OpenJarvis chip & tray menu verified.")
    print("\nALL 5 INTEGRATION CHECKS PASSED.")


if __name__ == "__main__":
    asyncio.run(verify_integrations_async())
