"""Standalone ASGI entrypoint for cloud deployment of NUVOS voice bridge."""

from __future__ import annotations

from server.twilio_bridge import create_app

app = create_app()
