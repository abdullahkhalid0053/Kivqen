"""OpenJarvis and FreeLLMAPI integration tools for NUVOS."""

from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
import subprocess
import sys
from typing import Any, Awaitable, Callable

import httpx

from config.settings import NuvosSettings
from core.openjarvis_bridge import OpenJarvisBridge
from core.unified_runtime import (
    build_openjarvis_env,
    freellmapi_root_url,
    resolve_node_executable,
    strip_ansi,
)
from tools.registry import ToolDefinition

logger = logging.getLogger("nuvos.openjarvis")

_AGENT_ACTIONS = {"list", "status", "templates", "info", "ask", "run"}
_MEMORY_ACTIONS = {"stats", "list", "search", "index"}
_SKILL_ACTIONS = {"list", "info"}
_TELEMETRY_ACTIONS = {"stats", "export"}

SubprocessRunner = Callable[[list[str], dict[str, str], Path, float], Awaitable[tuple[int, str, str]]]

_openjarvis_env = build_openjarvis_env
_freellmapi_root_url = freellmapi_root_url


def _truncate(text: str, limit: int = 2400) -> str:
    clean = (text or "").strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 3].rstrip() + "..."


async def _default_run_subprocess(
    cmd: list[str],
    env: dict[str, str],
    cwd: Path,
    timeout: float,
) -> tuple[int, str, str]:
    """Execute *cmd* directly without a shell and return (returncode, stdout, stderr)."""
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(cwd),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    return (
        int(proc.returncode or 0),
        strip_ansi(stdout_b.decode("utf-8", errors="replace")),
        strip_ansi(stderr_b.decode("utf-8", errors="replace")),
    )


def build_openjarvis_tools(
    settings: NuvosSettings,
    *,
    run_subprocess: SubprocessRunner | None = None,
    http_client_factory: Callable[[], httpx.AsyncClient] | None = None,
) -> list[ToolDefinition]:
    """Build NUVOS tools wrapping the local OpenJarvis CLI and FreeLLMAPI gateway."""
    runner = run_subprocess or _default_run_subprocess

    async def _run_jarvis(
        args: list[str],
        timeout: float = 45.0,
        limit: int = 2400,
    ) -> tuple[int, str]:
        exe = settings.openjarvis_executable
        if not exe.exists():
            return 1, f"OpenJarvis executable not found at {exe}."
        try:
            rc, out, err = await runner(
                [str(exe), *args],
                _openjarvis_env(settings),
                settings.openjarvis_dir,
                timeout,
            )
        except asyncio.TimeoutError:
            return 1, f"OpenJarvis command timed out after {int(timeout)}s."
        except Exception as exc:
            return 1, f"Failed to run OpenJarvis: {exc}"
        combined = out or err
        if rc != 0 and out and err:
            combined = f"{out}\n{err}"
        return rc, _truncate(combined or "(no output)", limit=limit)

    async def jarvis_ask(
        query: str,
        research: bool = False,
        agent: str = "",
        model: str = "",
    ) -> str:
        """Ask OpenJarvis a question or run its hybrid-search research agent."""
        q = (query or "").strip()
        if not q:
            return "Please provide a query for OpenJarvis."
        cmd_args = ["ask", "--no-stream"]
        if research:
            cmd_args.append("--research")
        if (agent or "").strip():
            cmd_args.extend(["--agent", agent.strip()])
        if settings.openjarvis_engine:
            cmd_args.extend(["-e", settings.openjarvis_engine])
        chosen_model = (model or settings.openjarvis_model or "").strip()
        if chosen_model:
            cmd_args.extend(["-m", chosen_model])
        cmd_args.append(q)
        rc, output = await _run_jarvis(cmd_args, timeout=90.0)
        if rc != 0:
            return f"OpenJarvis ask failed: {output}"
        return output

    async def jarvis_agents(
        action: str = "list",
        agent_name: str = "",
        prompt: str = "",
    ) -> str:
        """Manage or query persistent OpenJarvis agents."""
        act = (action or "list").strip().lower()
        if act not in _AGENT_ACTIONS:
            return f"Unsupported action '{act}'. Allowed: {', '.join(sorted(_AGENT_ACTIONS))}."
        name = (agent_name or "").strip()
        if act in {"info", "ask", "run"} and not name:
            return f"Please specify agent_name for 'jarvis agents {act}'."
        if act == "ask" and not (prompt or "").strip():
            return "Please provide a prompt for 'jarvis agents ask'."

        cmd_args = ["agents", act]
        if name:
            cmd_args.append(name)
        if act == "ask":
            cmd_args.append(prompt.strip())
        timeout = 90.0 if act in {"ask", "run"} else 45.0
        rc, output = await _run_jarvis(cmd_args, timeout=timeout)
        if rc != 0:
            return f"OpenJarvis agents {act} failed: {output}"
        return output

    async def jarvis_memory(
        action: str = "stats",
        query: str = "",
        path: str = "",
    ) -> str:
        """Inspect, search, or index documents in OpenJarvis's memory store."""
        act = (action or "stats").strip().lower()
        if act not in _MEMORY_ACTIONS:
            return f"Unsupported action '{act}'. Allowed: {', '.join(sorted(_MEMORY_ACTIONS))}."
        cmd_args = ["memory", act]
        if act == "search":
            q = (query or "").strip()
            if not q:
                return "Please provide a query for 'jarvis memory search'."
            cmd_args.append(q)
        elif act == "index":
            target = (path or "").strip()
            if not target:
                return "Please provide a file or folder path for 'jarvis memory index'."
            if not Path(target).exists():
                return f"Path not found: {target}"
            cmd_args.append(target)

        rc, output = await _run_jarvis(cmd_args, timeout=45.0)
        if rc != 0:
            if "openjarvis_rust" in output:
                return (
                    "OpenJarvis SQLite memory backend requires the optional Rust extension "
                    "(openjarvis_rust), which is not built on this machine yet. "
                    "Use action='list' to inspect stored memory facts."
                )
            return f"OpenJarvis memory {act} failed: {output}"
        return output

    async def jarvis_doctor() -> str:
        """Check OpenJarvis version and environment diagnostics."""
        rc_v, ver = await _run_jarvis(["--version"], timeout=30.0)
        rc_d, diag = await _run_jarvis(["doctor"], timeout=90.0, limit=12000)
        all_lines = [line.strip() for line in diag.splitlines() if line.strip()]
        totals = [
            line
            for line in all_lines
            if "passed" in line.lower() and ("warning" in line.lower() or "failure" in line.lower())
        ]
        highlights = [
            line
            for line in all_lines
            if line not in totals
            and any(tok in line.lower() for tok in ("python version", "default model", "config file"))
        ]
        summary_lines = (totals + highlights)[:5]
        body = " | ".join(summary_lines) if summary_lines else diag
        prefix = f"{ver.splitlines()[0]} — " if rc_v == 0 and ver else ""
        if rc_d != 0:
            return f"{prefix}OpenJarvis doctor reported issues: {body}"
        return f"{prefix}{body}"

    def jarvis_launch_gui() -> str:
        """Launch the OpenJarvis browser GUI in the background."""
        exe = settings.openjarvis_executable
        if not exe.exists():
            return f"OpenJarvis executable not found at {exe}."
        flags = 0
        if sys.platform == "win32":
            flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(
                subprocess, "DETACHED_PROCESS", 0
            )
        subprocess.Popen(
            [str(exe), "gui"],
            cwd=str(settings.openjarvis_dir),
            env=_openjarvis_env(settings),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
        return "Launched OpenJarvis GUI in the background."

    async def _probe_freellmapi() -> tuple[bool, int, str]:
        root = _freellmapi_root_url(settings.freellmapi_base_url)
        url = f"{root}/v1/models?available=true"
        headers = (
            {"Authorization": f"Bearer {settings.freellmapi_api_key}"}
            if settings.freellmapi_api_key
            else {}
        )
        client_cm = (
            http_client_factory()
            if http_client_factory is not None
            else httpx.AsyncClient(timeout=4.0)
        )
        try:
            async with client_cm as client:
                resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                payload = resp.json()
                models = payload.get("data") if isinstance(payload, dict) else []
                count = len(models) if isinstance(models, list) else 0
                return True, count, ""
            return False, 0, f"HTTP {resp.status_code}"
        except Exception as exc:
            return False, 0, str(exc)

    async def freellmapi_status(auto_start: bool = False) -> str:
        """Check whether the local FreeLLMAPI gateway is reachable and optionally start it."""
        root = _freellmapi_root_url(settings.freellmapi_base_url)
        ok, count, err = await _probe_freellmapi()
        if ok:
            return f"FreeLLMAPI is online at {root} with {count} available model(s)."

        if not auto_start:
            return f"FreeLLMAPI at {root} is unreachable ({err}). Pass auto_start=true to start it."

        entry = settings.freellmapi_server_entry
        if not entry.exists():
            return f"FreeLLMAPI server entry not found at {entry}."

        env = dict(os.environ)
        env["NODE_ENV"] = "production"
        flags = 0
        if sys.platform == "win32":
            flags = (
                getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                | getattr(subprocess, "DETACHED_PROCESS", 0)
                | getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
        subprocess.Popen(
            [resolve_node_executable(), str(entry)],
            cwd=str(settings.freellmapi_dir),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
        await asyncio.sleep(2.0)
        ok_after, count_after, err_after = await _probe_freellmapi()
        if ok_after:
            return f"Started FreeLLMAPI at {root} ({count_after} available model(s))."
        return f"Attempted to start FreeLLMAPI at {root}, still unreachable ({err_after})."

    bridge = OpenJarvisBridge(settings, run_subprocess=run_subprocess)

    async def jarvis_skills(
        action: str = "list",
        skill_name: str = "",
    ) -> str:
        """List or inspect installed OpenJarvis skills."""
        act = (action or "list").strip().lower()
        if act not in _SKILL_ACTIONS:
            return f"Unsupported action '{act}'. Allowed: {', '.join(sorted(_SKILL_ACTIONS))}."
        cmd_args = ["skill", act]
        if act == "info":
            name = (skill_name or "").strip()
            if not name:
                return "Please specify skill_name for 'jarvis skill info'."
            cmd_args.append(name)
        rc, output = await bridge.run_cli(cmd_args, timeout=45.0)
        if rc != 0:
            return f"OpenJarvis skill {act} failed: {output}"
        return output

    async def jarvis_telemetry(action: str = "stats") -> str:
        """Inspect or export OpenJarvis Intelligence-Per-Watt local telemetry."""
        act = (action or "stats").strip().lower()
        if act not in _TELEMETRY_ACTIONS:
            return f"Unsupported action '{act}'. Allowed: {', '.join(sorted(_TELEMETRY_ACTIONS))}."
        cmd_args = ["telemetry", act]
        if act == "export":
            cmd_args.extend(["-f", "json"])
        rc, output = await bridge.run_cli(cmd_args, timeout=45.0)
        if rc != 0:
            return f"OpenJarvis telemetry {act} failed: {output}"
        return output

    async def jarvis_digest(fresh: bool = False, history: bool = False) -> str:
        """Read, inspect history, or freshly generate OpenJarvis's morning digest."""
        cmd_args = ["digest", "--text-only"]
        if history:
            cmd_args.append("--history")
        elif fresh:
            cmd_args.append("--fresh")
        rc, output = await bridge.run_cli(cmd_args, timeout=90.0)
        if rc != 0:
            return f"OpenJarvis digest failed: {output}"
        return output

    return [
        ToolDefinition(
            name="jarvis_ask",
            description="Ask OpenJarvis a question or run its local hybrid-search research agent (--research).",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Question or task for OpenJarvis."},
                    "research": {"type": "boolean", "description": "Use OpenJarvis --research agent over local knowledge store."},
                    "agent": {"type": "string", "description": "Optional OpenJarvis agent name (e.g. simple, orchestrator)."},
                    "model": {"type": "string", "description": "Optional model override."},
                },
                "required": ["query"],
            },
            handler=jarvis_ask,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_agents",
            description="List, inspect, run, or message persistent OpenJarvis agents.",
            parameters={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": sorted(_AGENT_ACTIONS),
                        "description": "Agent operation to perform.",
                    },
                    "agent_name": {"type": "string", "description": "Target agent name for info, ask, or run."},
                    "prompt": {"type": "string", "description": "Message to send when action is 'ask'."},
                },
                "required": ["action"],
            },
            handler=jarvis_agents,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_memory",
            description="Check stats, list facts, search, or index files/folders in OpenJarvis's memory store.",
            parameters={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": sorted(_MEMORY_ACTIONS),
                        "description": "Memory operation to perform.",
                    },
                    "query": {"type": "string", "description": "Search query when action is 'search'."},
                    "path": {"type": "string", "description": "File or directory path when action is 'index'."},
                },
                "required": ["action"],
            },
            handler=jarvis_memory,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_skills",
            description="List or inspect reusable OpenJarvis skills (jarvis skill list / info).",
            parameters={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": sorted(_SKILL_ACTIONS), "description": "'list' or 'info'."},
                    "skill_name": {"type": "string", "description": "Skill name when action is 'info'."},
                },
                "required": ["action"],
            },
            handler=jarvis_skills,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_telemetry",
            description="View OpenJarvis Intelligence-Per-Watt latency, token, energy, and model telemetry.",
            parameters={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": sorted(_TELEMETRY_ACTIONS), "description": "'stats' or 'export'."},
                },
            },
            handler=jarvis_telemetry,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_digest",
            description="Read, check history, or generate OpenJarvis's daily morning digest.",
            parameters={
                "type": "object",
                "properties": {
                    "fresh": {"type": "boolean", "description": "Regenerate a fresh digest."},
                    "history": {"type": "boolean", "description": "List past digest summaries."},
                },
            },
            handler=jarvis_digest,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_doctor",
            description="Check OpenJarvis CLI version and environment health diagnostics.",
            parameters={"type": "object", "properties": {}},
            handler=jarvis_doctor,
            is_async=True,
        ),
        ToolDefinition(
            name="jarvis_launch_gui",
            description="Launch the OpenJarvis browser-based graphical interface in the background.",
            parameters={"type": "object", "properties": {}},
            handler=jarvis_launch_gui,
            is_async=False,
        ),
        ToolDefinition(
            name="freellmapi_status",
            description="Check if the local FreeLLMAPI router is online (and optionally start it).",
            parameters={
                "type": "object",
                "properties": {
                    "auto_start": {
                        "type": "boolean",
                        "description": "Start the FreeLLMAPI local server if it is currently offline.",
                    }
                },
            },
            handler=freellmapi_status,
            is_async=True,
        ),
    ]
