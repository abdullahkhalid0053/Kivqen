"""EarthGlide (Skydive-style) owner-only Windows computer-use tools for NUVOS."""

from __future__ import annotations

import json
from typing import Any

from core.earthglide_bridge import EarthGlideBridge
from tools.registry import ToolDefinition


def build_earthglide_tools(bridge: EarthGlideBridge) -> list[ToolDefinition]:
    """Build the 7 owner-only EarthGlide desktop automation tools."""

    def earthglide_status() -> str:
        return json.dumps(bridge.get_status_snapshot(), indent=2)

    def earthglide_observe(include_screenshot: bool = True, limit: int = 30) -> str:
        obs = bridge.observe_screen(include_screenshot=bool(include_screenshot))
        return json.dumps(
            {
                "window_title": obs.window_title,
                "process_name": obs.process_name,
                "controls_found": len(obs.controls),
                "screenshot_bytes": len(obs.screenshot_bytes) if obs.screenshot_bytes else 0,
                "error": obs.error,
                "controls": obs.format_control_list(max(1, min(int(limit or 30), 60))),
            },
            indent=2,
        )

    def earthglide_do_task(
        task: str,
        mode: str = "act",
        max_steps: int = 6,
        confirmed: bool = False,
    ) -> str:
        res = bridge.run_task(
            task,
            mode=mode,
            max_steps=max_steps,
            confirmed=bool(confirmed),
        )
        return json.dumps(res, indent=2)

    def earthglide_click(
        control_id: int | None = None,
        expected_name: str = "",
        button: str = "left",
        double: bool = False,
        confirmed: bool = False,
    ) -> str:
        res = bridge.click_control(
            control_id=control_id,
            expected_name=expected_name,
            button=button,
            double=bool(double),
            confirmed=bool(confirmed),
        )
        return json.dumps(res, indent=2)

    def earthglide_type(
        text: str,
        control_id: int | None = None,
        press_enter: bool = False,
        confirmed: bool = False,
    ) -> str:
        res = bridge.type_text(
            text,
            control_id=control_id,
            press_enter=bool(press_enter),
            confirmed=bool(confirmed),
        )
        return json.dumps(res, indent=2)

    def earthglide_shortcut(keys: str, confirmed: bool = False) -> str:
        res = bridge.press_shortcut(keys, confirmed=bool(confirmed))
        return json.dumps(res, indent=2)

    def earthglide_stop() -> str:
        return json.dumps({"ok": True, "message": bridge.stop()})

    return [
        ToolDefinition(
            name="earthglide_status",
            description="Check EarthGlide computer-use engine status, mode, and safety settings.",
            parameters={"type": "object", "properties": {}},
            handler=earthglide_status,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_observe",
            description="Observe the active Windows window and return numbered UI Automation controls (#1, #2, ...).",
            parameters={
                "type": "object",
                "properties": {
                    "include_screenshot": {"type": "boolean", "description": "Capture a screen PNG snapshot."},
                    "limit": {"type": "integer", "description": "Max controls to include (1-60)."},
                },
            },
            handler=earthglide_observe,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_do_task",
            description="Run an EarthGlide desktop task in act, preview (plan only), or teach (highlight only) mode.",
            parameters={
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "Natural language desktop task."},
                    "mode": {"type": "string", "enum": ["act", "preview", "teach"]},
                    "max_steps": {"type": "integer", "description": "Max steps (1-12)."},
                    "confirmed": {"type": "boolean", "description": "True only after owner confirmed a risky action."},
                },
                "required": ["task"],
            },
            handler=earthglide_do_task,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_click",
            description="Click a numbered UIA control (#id) with name verification and safety checks.",
            parameters={
                "type": "object",
                "properties": {
                    "control_id": {"type": "integer"},
                    "expected_name": {"type": "string"},
                    "button": {"type": "string", "enum": ["left", "right"]},
                    "double": {"type": "boolean"},
                    "confirmed": {"type": "boolean"},
                },
            },
            handler=earthglide_click,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_type",
            description="Type text into a UIA control or focused box (blocks password fields and secrets; confirms Enter in chat windows).",
            parameters={
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "control_id": {"type": "integer"},
                    "press_enter": {"type": "boolean"},
                    "confirmed": {"type": "boolean"},
                },
                "required": ["text"],
            },
            handler=earthglide_type,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_shortcut",
            description="Press a keyboard shortcut such as ctrl+w, alt+tab, ctrl+shift+t.",
            parameters={
                "type": "object",
                "properties": {
                    "keys": {"type": "string"},
                    "confirmed": {"type": "boolean"},
                },
                "required": ["keys"],
            },
            handler=earthglide_shortcut,
            source="earthglide",
        ),
        ToolDefinition(
            name="earthglide_stop",
            description="Immediately stop any active EarthGlide computer-use action.",
            parameters={"type": "object", "properties": {}},
            handler=earthglide_stop,
            source="earthglide",
        ),
    ]
