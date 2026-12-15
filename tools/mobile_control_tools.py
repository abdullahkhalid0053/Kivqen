"""Unified Mobile Device Control tools for NUVOS (works both via desktop voice and live phone calls)."""

from __future__ import annotations

from typing import Any

from core.mobile_controller import MobileController
from tools.registry import ToolDefinition


def build_mobile_control_tools(controller: MobileController) -> list[ToolDefinition]:
    """Build NUVOS ToolDefinitions for controlling the user's mobile phone."""

    async def mobile_open_app(app_name: str, url: str = "") -> str:
        res = await controller.execute_action(
            "open_app", {"app_name": app_name, "url": url}
        )
        return str(res.get("message") or res.get("error") or "Done.")

    async def mobile_hardware_control(
        feature: str,
        state: str = "toggle",
        value: int = 0,
    ) -> str:
        params: dict[str, Any] = {"feature": feature, "state": state}
        if value:
            params["value"] = value
        res = await controller.execute_action("hardware", params)
        return str(res.get("message") or res.get("error") or "Done.")

    async def mobile_send_whatsapp(
        recipient: str,
        message: str,
        phone_number: str = "",
    ) -> str:
        res = await controller.execute_action(
            "send_whatsapp",
            {
                "recipient": recipient,
                "message": message,
                "phone_number": phone_number,
            },
        )
        return str(res.get("message") or res.get("error") or "Done.")

    async def mobile_dial_or_sms(
        mode: str = "dial",
        recipient: str = "",
        phone_number: str = "",
        message: str = "",
    ) -> str:
        res = await controller.execute_action(
            "dial_or_sms",
            {
                "mode": mode,
                "recipient": recipient,
                "phone_number": phone_number,
                "message": message,
            },
        )
        return str(res.get("message") or res.get("error") or "Done.")

    async def mobile_navigate(destination: str) -> str:
        res = await controller.execute_action("navigate", {"destination": destination})
        return str(res.get("message") or res.get("error") or "Done.")

    async def mobile_touch_input(
        gesture: str = "tap",
        x: int = 0,
        y: int = 0,
        x2: int = 0,
        y2: int = 0,
        text: str = "",
        keycode: str = "",
    ) -> str:
        res = await controller.execute_action(
            "touch",
            {
                "gesture": gesture,
                "x": x,
                "y": y,
                "x2": x2,
                "y2": y2,
                "text": text,
                "keycode": keycode,
            },
        )
        return str(res.get("message") or res.get("error") or "Done.")

    def mobile_get_status() -> str:
        snap = controller.get_status_snapshot()
        tel = snap.get("telemetry") or {}
        parts = [
            f"live_call_ws={snap.get('ws_connected_count', 0)}",
            f"adb={'ready' if snap.get('adb_available') else 'offline'}",
            f"ntfy={'ready' if snap.get('ntfy_configured') else 'unset'}",
        ]
        if tel.get("battery_pct") is not None:
            parts.append(f"battery={tel['battery_pct']}%")
        if tel.get("platform"):
            parts.append(f"platform={tel['platform']}")
        return "Mobile Control Status: " + ", ".join(parts)

    return [
        ToolDefinition(
            name="mobile_open_app",
            description="Open an app or URL directly on the owner's mobile phone (e.g. YouTube, WhatsApp, Spotify, Instagram, Maps, Camera, Settings).",
            parameters={
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "Mobile app name or package name."},
                    "url": {"type": "string", "description": "Optional website/deep-link URL to open on the phone."},
                },
                "required": ["app_name"],
            },
            handler=mobile_open_app,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_hardware_control",
            description="Control mobile phone hardware/settings: flashlight/torch, vibrate/ring, volume, media playback, brightness, wifi, bluetooth, dnd, or screen wake/lock/home/back.",
            parameters={
                "type": "object",
                "properties": {
                    "feature": {
                        "type": "string",
                        "enum": ["flashlight", "torch", "vibrate", "volume", "media", "brightness", "wifi", "bluetooth", "dnd", "screen"],
                        "description": "Phone hardware feature to control.",
                    },
                    "state": {
                        "type": "string",
                        "description": "Target state (on/off/toggle/up/down/mute/play_pause/next/previous/home/back/wake/lock).",
                    },
                    "value": {
                        "type": "integer",
                        "description": "Optional numeric level (e.g. brightness 10-255).",
                    },
                },
                "required": ["feature"],
            },
            handler=mobile_hardware_control,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_send_whatsapp",
            description="Open or send a WhatsApp message from the owner's mobile phone.",
            parameters={
                "type": "object",
                "properties": {
                    "recipient": {"type": "string", "description": "Contact name or 'me'."},
                    "message": {"type": "string", "description": "Message text to send."},
                    "phone_number": {"type": "string", "description": "Optional phone number if contact isn't saved."},
                },
                "required": ["recipient", "message"],
            },
            handler=mobile_send_whatsapp,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_dial_or_sms",
            description="Open the mobile dialer or compose/send an SMS on the owner's phone.",
            parameters={
                "type": "object",
                "properties": {
                    "mode": {"type": "string", "enum": ["dial", "sms"], "description": "'dial' or 'sms'."},
                    "recipient": {"type": "string", "description": "Contact name or number."},
                    "phone_number": {"type": "string", "description": "Optional phone number."},
                    "message": {"type": "string", "description": "SMS body text when mode='sms'."},
                },
            },
            handler=mobile_dial_or_sms,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_navigate",
            description="Launch Google Maps turn-by-turn navigation to a destination on the owner's phone.",
            parameters={
                "type": "object",
                "properties": {
                    "destination": {"type": "string", "description": "Address or place name to navigate to."},
                },
                "required": ["destination"],
            },
            handler=mobile_navigate,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_touch_input",
            description="Perform tap, swipe, text typing, or Android keyevents on the connected phone via ADB.",
            parameters={
                "type": "object",
                "properties": {
                    "gesture": {"type": "string", "enum": ["tap", "swipe", "text", "key"], "description": "Input gesture type."},
                    "x": {"type": "integer", "description": "Start/tap X coordinate."},
                    "y": {"type": "integer", "description": "Start/tap Y coordinate."},
                    "x2": {"type": "integer", "description": "Swipe end X coordinate."},
                    "y2": {"type": "integer", "description": "Swipe end Y coordinate."},
                    "text": {"type": "string", "description": "Text to type when gesture='text'."},
                    "keycode": {"type": "string", "description": "Key name (home, back, volume_up, media_play_pause, etc.)."},
                },
                "required": ["gesture"],
            },
            handler=mobile_touch_input,
            is_async=True,
        ),
        ToolDefinition(
            name="mobile_get_status",
            description="Check connected mobile control transports (Live Call WebSocket, ADB, ntfy) and latest phone battery/telemetry.",
            parameters={"type": "object", "properties": {}},
            handler=mobile_get_status,
        ),
    ]
