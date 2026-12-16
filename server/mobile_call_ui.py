"""Minimalist 3D Mobile Web Audio live phone call + mobile device control screen (/call)."""

from __future__ import annotations

import html
import json


def render_mobile_call_html(
    token: str = "",
    mode: str = "owner_command",
    owner_name: str = "Abdullah",
    contact_name: str = "",
    purpose: str = "",
    voice: str = "Puck",
    backend_url: str = "",
    manifest_href: str = "/manifest.webmanifest",
    base_path: str = "",
) -> str:
    """Render minimalist standalone 3D mobile call UI connecting via WebSocket to /ws/mobile-call."""
    cfg_json = json.dumps(
        {
            "token": token,
            "mode": mode,
            "ownerName": "" if mode == "public_assistant" else owner_name,
            "contactName": contact_name,
            "purpose": purpose,
            "voice": voice,
            "backendUrl": backend_url,
        }
    )
    safe_title = html.escape(contact_name) if contact_name else "NUVOS"
    safe_status = html.escape(purpose) if purpose else "Tap Start Call to talk"
    safe_manifest = html.escape(manifest_href or "/manifest.webmanifest")
    icon_base = base_path.rstrip("/") if base_path else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
  <meta name="theme-color" content="#040713" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
  <meta name="apple-mobile-web-app-title" content="NUVOS" />
  <link rel="apple-touch-icon" href="{icon_base}/apple-touch-icon.png?v=3" />
  <link rel="apple-touch-icon" sizes="180x180" href="{icon_base}/apple-touch-icon-180x180.png?v=3" />
  <link rel="apple-touch-icon" sizes="167x167" href="{icon_base}/apple-touch-icon.png?v=3" />
  <link rel="apple-touch-icon" sizes="152x152" href="{icon_base}/apple-touch-icon.png?v=3" />
  <link rel="apple-touch-icon-precomposed" sizes="180x180" href="{icon_base}/apple-touch-icon-precomposed.png?v=3" />
  <link rel="icon" type="image/png" sizes="192x192" href="{icon_base}/icon-192.png?v=3" />
  <link rel="icon" type="image/png" sizes="64x64" href="{icon_base}/favicon.png?v=3" />
  <link rel="manifest" href="{safe_manifest}" />
  <title>NUVOS</title>
  <style>
    :root {{
      --bg: #040713;
      --card: rgba(13, 20, 40, 0.86);
      --border: rgba(56, 189, 248, 0.28);
      --cyan: #22d3ee;
      --indigo: #818cf8;
      --green: #10b981;
      --amber: #f59e0b;
      --red: #ef4444;
      --text: #f8fafc;
      --muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
    body {{
      margin: 0;
      min-height: 100dvh;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at 50% 18%, rgba(34,211,238,0.18), transparent 52%),
                  radial-gradient(circle at 82% 82%, rgba(129,140,248,0.16), transparent 55%),
                  var(--bg);
      color: var(--text);
      display: flex;
      justify-content: center;
      padding: 18px 16px 24px;
    }}
    .phone-shell {{
      width: 100%;
      max-width: 440px;
      min-height: calc(100dvh - 36px);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 14px;
    }}
    .top-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 2px 4px;
    }}
    .brand {{
      font-weight: 800;
      letter-spacing: 2.4px;
      font-size: 13px;
      color: var(--cyan);
    }}
    .top-pills {{
      display: flex;
      gap: 6px;
      align-items: center;
    }}
    .timer-pill {{
      font-size: 11px;
      font-weight: 600;
      color: var(--muted);
      background: var(--card);
      border: 1px solid var(--border);
      padding: 4px 10px;
      border-radius: 999px;
    }}
    .wake-pill {{
      cursor: pointer;
      color: #7dd3fc;
      transition: all 0.2s ease;
    }}
    .wake-pill.active {{
      color: #6ee7b7;
      border-color: rgba(16, 185, 129, 0.72);
      background: rgba(16, 185, 129, 0.16);
      box-shadow: 0 0 14px rgba(16, 185, 129, 0.28);
    }}
    .caller-stage {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: 10px;
    }}
    .orb-3d-wrap {{
      position: relative;
      width: 210px;
      height: 210px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      background: radial-gradient(circle, rgba(34,211,238,0.12), transparent 68%);
      cursor: grab;
      touch-action: none;
    }}
    #nuvosCall3dCanvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}
    .orb-fallback {{
      position: absolute;
      width: 104px;
      height: 104px;
      border-radius: 50%;
      border: 2px solid var(--cyan);
      background: radial-gradient(circle at 30% 30%, #bae6fd, #0891b2 48%, #0f172a 95%);
      display: none;
      align-items: center;
      justify-content: center;
      font-size: 34px;
      font-weight: 800;
      box-shadow: 0 0 32px rgba(34,211,238,0.38);
    }}
    .caller-title {{
      font-size: 24px;
      font-weight: 700;
      margin: 0;
      letter-spacing: 0.5px;
    }}
    .status-sub {{
      font-size: 13px;
      color: var(--muted);
      margin: 0;
      max-width: 92%;
      line-height: 1.4;
    }}
    .action-launch-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      margin-top: 4px;
      padding: 9px 14px;
      border-radius: 999px;
      background: linear-gradient(135deg, #10b981, #06b6d4);
      color: #03151d;
      font-size: 12.5px;
      font-weight: 700;
      text-decoration: none;
      border: none;
      cursor: pointer;
    }}
    .controls {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .btn-row {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
    }}
    button.ctrl {{
      border: none;
      border-radius: 999px;
      padding: 15px 12px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      color: #fff;
    }}
    button.answer {{
      background: linear-gradient(135deg, #10b981, #06b6d4);
      color: #03151d;
      box-shadow: 0 8px 24px rgba(16, 185, 129, 0.35);
      width: 100%;
      font-size: 15.5px;
    }}
    button.mute {{
      background: rgba(30, 41, 59, 0.95);
      border: 1px solid rgba(100, 116, 139, 0.55);
    }}
    button.mute.on {{
      background: rgba(245, 158, 11, 0.25);
      border-color: #f59e0b;
      color: #fde68a;
    }}
    button.interrupt {{
      background: rgba(30, 41, 59, 0.95);
      border: 1px solid rgba(56, 189, 248, 0.55);
      color: #bae6fd;
    }}
    button.hangup {{
      background: linear-gradient(135deg, #ef4444, #dc2626);
    }}
    .hidden {{ display: none !important; }}
  </style>
</head>
<body>
  <main class="phone-shell">
    <div class="top-bar">
      <span class="brand">NUVOS</span>
      <div class="top-pills">
        <button class="timer-pill wake-pill" id="wakeBtn" type="button">Wake: "NUVOS"</button>
        <span class="timer-pill hidden" id="timerPill">00:00</span>
      </div>
    </div>

    <section class="caller-stage">
      <div class="orb-3d-wrap" id="orbWrap">
        <canvas id="nuvosCall3dCanvas"></canvas>
        <div class="orb-fallback" id="orbFallback">N</div>
      </div>
      <h1 class="caller-title" id="callerTitle">{safe_title}</h1>
      <p class="status-sub" id="statusText">{safe_status}</p>
      <div id="mobActionHost" class="hidden" style="text-align:center;"></div>
    </section>

    <section class="controls">
      <button class="ctrl answer" id="startBtn">Start Call</button>
      <div class="btn-row hidden" id="inCallRow">
        <button class="ctrl mute" id="muteBtn">Mute</button>
        <button class="ctrl interrupt" id="interruptBtn">Interrupt</button>
        <button class="ctrl hangup" id="hangupBtn">Hang Up</button>
      </div>
    </section>
  </main>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script>
    const INITIAL_CFG = {cfg_json};
    let selectedMode = INITIAL_CFG.mode || "owner_command";

    const _urlSecret = new URLSearchParams(location.search).get("secret") || "";
    if (_urlSecret) {{
      try {{ localStorage.setItem("nuvos_mobile_secret", _urlSecret); }} catch (_) {{}}
    }}
    function getMobileSecret() {{
      try {{
        return _urlSecret || localStorage.getItem("nuvos_mobile_secret") || "";
      }} catch (_) {{
        return _urlSecret;
      }}
    }}

    const startBtn = document.getElementById("startBtn");
    const inCallRow = document.getElementById("inCallRow");
    const muteBtn = document.getElementById("muteBtn");
    const interruptBtn = document.getElementById("interruptBtn");
    const hangupBtn = document.getElementById("hangupBtn");
    const statusText = document.getElementById("statusText");
    const timerPill = document.getElementById("timerPill");
    const wakeBtn = document.getElementById("wakeBtn");
    const mobActionHost = document.getElementById("mobActionHost");

    let ws = null;
    let audioCtx = null;
    let analyserNode = null;
    let micStream = null;
    let processorNode = null;
    let silentGain = null;
    let torchTrack = null;
    let torchOn = false;
    let isMuted = false;
    let sessionReady = false;
    let nextPlayTime = 0;
    let activeSources = [];
    let callTimer = null;
    let telemetryTimer = null;
    let startEpoch = 0;
    let audioEnergy = 0.0;
    let callLive = false;

    function showLaunchPill(label, uri) {{
      mobActionHost.innerHTML = "";
      if (!uri) {{
        mobActionHost.classList.add("hidden");
        return;
      }}
      const a = document.createElement("a");
      a.className = "action-launch-btn";
      a.href = uri;
      a.target = "_blank";
      a.rel = "noopener";
      a.textContent = "Tap to Open: " + (label || uri);
      mobActionHost.appendChild(a);
      mobActionHost.classList.remove("hidden");
    }}

    async function toggleMobileTorch(desiredState) {{
      try {{
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return false;
        const targetOn = desiredState === "on" ? true : (desiredState === "off" ? false : !torchOn);
        if (!targetOn && torchTrack) {{
          torchTrack.stop();
          torchTrack = null;
          torchOn = false;
          return true;
        }}
        if (!torchTrack) {{
          const stream = await navigator.mediaDevices.getUserMedia({{ video: {{ facingMode: "environment" }} }});
          torchTrack = stream.getVideoTracks()[0];
        }}
        await torchTrack.applyConstraints({{ advanced: [{{ torch: targetOn }}] }});
        torchOn = targetOn;
        return true;
      }} catch (_) {{
        return false;
      }}
    }}

    async function handleMobileCommand(cmd) {{
      const action = cmd.action || "";
      const label = cmd.label || action;
      const uri = cmd.uri || "";
      statusText.textContent = label || "Action executed";

      if (action === "hardware") {{
        const feat = (cmd.feature || "").toLowerCase();
        if (feat === "vibrate" && navigator.vibrate) {{
          navigator.vibrate([180, 90, 220]);
        }} else if (feat === "flashlight" || feat === "torch") {{
          await toggleMobileTorch(cmd.state || "toggle");
        }}
      }} else if (action === "touch" && cmd.payload && cmd.payload.text && navigator.clipboard) {{
        try {{ await navigator.clipboard.writeText(cmd.payload.text); }} catch (_) {{}}
      }}

      if (uri) {{
        showLaunchPill(label, uri);
        try {{
          if (uri.startsWith("http")) {{
            window.open(uri, "_blank", "noopener");
          }} else {{
            window.location.href = uri;
          }}
        }} catch (_) {{}}
      }}

      if (ws && ws.readyState === WebSocket.OPEN) {{
        ws.send(JSON.stringify({{ type: "mobile_action_ack", command_id: cmd.command_id || "", ok: true }}));
      }}
    }}

    async function pushBatteryTelemetry() {{
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      const payload = {{
        type: "mobile_telemetry",
        platform: navigator.platform || "mobile",
        torch_on: torchOn,
      }};
      try {{
        if (navigator.getBattery) {{
          const bat = await navigator.getBattery();
          payload.battery_pct = Math.round((bat.level || 0) * 100);
          payload.charging = !!bat.charging;
        }}
      }} catch (_) {{}}
      try {{ ws.send(JSON.stringify(payload)); }} catch (_) {{}}
    }}

    function clearPlayback() {{
      for (const src of activeSources) {{
        try {{ src.stop(); }} catch (_) {{}}
      }}
      activeSources = [];
      if (audioCtx) nextPlayTime = audioCtx.currentTime + 0.02;
    }}

    function resampleTo16kInt16(float32Input, inputRate) {{
      const targetRate = 16000;
      const ratio = inputRate / targetRate;
      const outLen = Math.max(1, Math.floor(float32Input.length / ratio));
      const pcm16 = new Int16Array(outLen);
      for (let i = 0; i < outLen; i++) {{
        const pos = i * ratio;
        const idx = Math.floor(pos);
        const frac = pos - idx;
        const s0 = float32Input[idx] || 0;
        const s1 = float32Input[Math.min(idx + 1, float32Input.length - 1)] || s0;
        const sample = Math.max(-1, Math.min(1, s0 + (s1 - s0) * frac));
        pcm16[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
      }}
      return pcm16.buffer;
    }}

    function playPcm24kChunk(arrayBuffer) {{
      if (!audioCtx) return;
      const view = new Int16Array(arrayBuffer);
      if (!view.length) return;
      const floatBuf = audioCtx.createBuffer(1, view.length, 24000);
      const ch = floatBuf.getChannelData(0);
      let sumSq = 0;
      for (let i = 0; i < view.length; i++) {{
        const v = view[i] / 32768.0;
        ch[i] = v;
        sumSq += v * v;
      }}
      audioEnergy = Math.min(1.0, Math.sqrt(sumSq / view.length) * 4.5);
      const src = audioCtx.createBufferSource();
      src.buffer = floatBuf;
      src.connect(audioCtx.destination);
      const now = audioCtx.currentTime;
      if (nextPlayTime < now + 0.02) nextPlayTime = now + 0.03;
      src.start(nextPlayTime);
      nextPlayTime += floatBuf.duration;
      activeSources.push(src);
      src.onended = () => {{
        activeSources = activeSources.filter(s => s !== src);
      }};
    }}

    function updateTimer() {{
      const sec = Math.floor((Date.now() - startEpoch) / 1000);
      const mm = String(Math.floor(sec / 60)).padStart(2, "0");
      const ss = String(sec % 60).padStart(2, "0");
      timerPill.textContent = mm + ":" + ss;
    }}

    let cachedLocation = {{
      timezone: (Intl.DateTimeFormat().resolvedOptions().timeZone || ""),
      local_time: new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }}),
    }};

    function sendUserLocationOverWs() {{
      if (ws && ws.readyState === WebSocket.OPEN) {{
        try {{ ws.send(JSON.stringify({{ type: "user_location", ...cachedLocation }})); }} catch (_) {{}}
      }}
    }}

    function collectUserLocation(interactive = false) {{
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }});
      if (!navigator.geolocation) {{
        if (interactive) sendUserLocationOverWs();
        return;
      }}
      const runGeo = () => navigator.geolocation.getCurrentPosition(
        (pos) => {{
          cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
          cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
          cachedLocation.denied = false;
          sendUserLocationOverWs();
        }},
        () => {{
          cachedLocation.denied = true;
          sendUserLocationOverWs();
        }},
        {{ enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }}
      );
      if (interactive) {{
        runGeo();
      }} else if (navigator.permissions && navigator.permissions.query) {{
        navigator.permissions.query({{ name: "geolocation" }}).then((p) => {{
          if (p.state === "granted") runGeo();
        }}).catch(() => {{}});
      }}
    }}
    collectUserLocation(false);

    let activeTransport = "ws";
    let activeEdgeUrl = "";

    function arrayBufferToBase64(buf) {{
      const bytes = new Uint8Array(buf);
      let bin = "";
      const chunk = 0x8000;
      for (let i = 0; i < bytes.length; i += chunk) {{
        bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
      }}
      return btoa(bin);
    }}

    function base64ToArrayBuffer(b64) {{
      const bin = atob(b64);
      const out = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
      return out.buffer;
    }}

    function collectUserLocationPromise(interactive = false) {{
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }});
      if (!navigator.geolocation) {{
        return Promise.resolve({{ ...cachedLocation }});
      }}
      return new Promise((resolve) => {{
        const runGeo = () => navigator.geolocation.getCurrentPosition(
          (pos) => {{
            cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
            cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
            cachedLocation.denied = false;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({{ ...cachedLocation }});
          }},
          () => {{
            cachedLocation.denied = true;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({{ ...cachedLocation }});
          }},
          {{ enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }}
        );
        if (interactive) {{
          runGeo();
        }} else if (navigator.permissions && navigator.permissions.query) {{
          navigator.permissions.query({{ name: "geolocation" }}).then((p) => {{
            if (p.state === "granted") runGeo();
            else resolve({{ ...cachedLocation }});
          }}).catch(() => resolve({{ ...cachedLocation }}));
        }} else {{
          resolve({{ ...cachedLocation }});
        }}
      }});
    }}

    async function callEdgeTool(sessionUrl, tool, args) {{
      const r = await fetch(`${{sessionUrl}}/api/tool`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ tool, args: args || {{}}, location: cachedLocation }}),
      }});
      return r.json();
    }}

    async function handleEdgeFunctionCalls(sessionUrl, functionCalls) {{
      const responses = [];
      for (const fc of functionCalls) {{
        const name = fc.name || "";
        const args = fc.args || {{}};
        let result = {{ ok: false, error: "Tool unavailable" }};
        try {{
          if (name === "get_user_location") {{
            if (!Number.isFinite(cachedLocation.lat)) {{
              await collectUserLocationPromise(true);
            }}
            if (Number.isFinite(cachedLocation.lat) && !cachedLocation.city) {{
              const geo = await callEdgeTool(sessionUrl, "reverse_geocode", cachedLocation);
              if (geo.ok && geo.location) Object.assign(cachedLocation, geo.location);
            }}
            result = {{ ok: Boolean(cachedLocation.lat || cachedLocation.city), location: cachedLocation }};
          }} else if (name === "get_live_weather") {{
            if (!(args.city || "").trim() && !Number.isFinite(cachedLocation.lat)) {{
              await collectUserLocationPromise(true);
            }}
            result = await callEdgeTool(sessionUrl, "get_live_weather", args);
          }} else if (name === "lookup_live_info") {{
            result = await callEdgeTool(sessionUrl, "lookup_live_info", args);
          }}
        }} catch (err) {{
          result = {{ ok: false, error: err ? err.message : "Tool failed" }};
        }}
        responses.push({{ id: fc.id, name, response: result }});
      }}
      if (ws && ws.readyState === WebSocket.OPEN && responses.length) {{
        ws.send(JSON.stringify({{ toolResponse: {{ functionResponses: responses }} }}));
      }}
    }}

    async function resolveEndpoint() {{
      const qBackend = new URLSearchParams(location.search).get("backend") || "";
      let wsBase = (qBackend || INITIAL_CFG.backendUrl || "").trim();
      let sessionUrl = "";
      if (wsBase === "auto" || (!wsBase && location.hostname.endsWith("github.io"))) {{
        try {{
          const r = await fetch(`./backend.json?t=${{Date.now()}}`, {{ cache: "no-store" }});
          if (r.ok) {{
            const cfg = await r.json();
            sessionUrl = String(cfg.session_url || "").trim().replace(new RegExp("/+$"), "");
            wsBase = String(cfg.backend_url || "").trim();
          }}
        }} catch (_) {{
          wsBase = "";
        }}
      }}
      if (sessionUrl) {{
        return {{ type: "edge", sessionUrl }};
      }}
      if (wsBase && wsBase !== "auto") {{
        const clean = wsBase.replace(new RegExp("/+$"), "");
        if (clean.startsWith("https://")) return {{ type: "ws", wsUrl: "wss://" + clean.slice(8) + "/ws/mobile-call" }};
        if (clean.startsWith("http://")) return {{ type: "ws", wsUrl: "ws://" + clean.slice(7) + "/ws/mobile-call" }};
        if (clean.startsWith("wss://") || clean.startsWith("ws://")) return {{ type: "ws", wsUrl: clean + "/ws/mobile-call" }};
      }}
      if (location.hostname.endsWith("github.io")) {{
        return null;
      }}
      const proto = location.protocol === "https:" ? "wss:" : "ws:";
      return {{ type: "ws", wsUrl: `${{proto}}//${{location.host}}/ws/mobile-call` }};
    }}

    async function startCall() {{
      if (callLive) return;
      startBtn.disabled = true;
      stopWakeRecognition();
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {{
        statusText.textContent = "Microphone requires HTTPS on mobile browsers.";
        startBtn.disabled = false;
        return;
      }}
      statusText.textContent = "Connecting...";
      sessionReady = false;
      try {{
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!audioCtx) audioCtx = new AudioCtx();
        if (audioCtx.state === "suspended") await audioCtx.resume();
        analyserNode = audioCtx.createAnalyser();
        analyserNode.fftSize = 64;

        const endpoint = await resolveEndpoint();
        if (!endpoint) {{
          statusText.textContent = "NUVOS server is offline right now. Try again shortly.";
          startBtn.disabled = false;
          return;
        }}
        activeTransport = endpoint.type;
        activeEdgeUrl = endpoint.sessionUrl || "";

        await collectUserLocationPromise(false);
        micStream = await navigator.mediaDevices.getUserMedia({{
          audio: {{
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
            channelCount: 1,
          }},
        }});

        let wsUrl = endpoint.wsUrl || "";
        let edgeModel = "";
        if (activeTransport === "edge") {{
          let sResp = null;
          let lastFetchErr = null;
          for (let attempt = 0; attempt < 2; attempt++) {{
            try {{
              sResp = await fetch(`${{activeEdgeUrl}}/api/session`, {{
                method: "POST",
                headers: {{ "Content-Type": "application/json" }},
                body: JSON.stringify({{ location: cachedLocation }}),
              }});
              if (sResp.ok) break;
            }} catch (fetchErr) {{
              lastFetchErr = fetchErr;
              sResp = null;
            }}
            if (attempt === 0) await new Promise((r) => setTimeout(r, 250));
          }}
          if (!sResp) throw lastFetchErr || new Error("Unable to reach voice server");
          if (!sResp.ok) throw new Error("Unable to initialize voice session");
          const sData = await sResp.json();
          if (!sData.ok || !sData.ws_url) throw new Error(sData.error || "Unable to initialize voice session");
          wsUrl = sData.ws_url;
          edgeModel = sData.model || "";
          if (sData.location) Object.assign(cachedLocation, sData.location);
        }}

        ws = new WebSocket(wsUrl);
        ws.binaryType = "arraybuffer";

        ws.onopen = () => {{
          if (activeTransport === "edge") {{
            ws.send(JSON.stringify({{ setup: {{ model: edgeModel }} }}));
          }} else {{
            ws.send(JSON.stringify({{
              type: "start",
              token: INITIAL_CFG.token || "",
              mode: selectedMode,
              contact_name: INITIAL_CFG.contactName || "",
              purpose: INITIAL_CFG.purpose || "",
              secret: getMobileSecret(),
              location: cachedLocation,
            }}));
          }}

          const source = audioCtx.createMediaStreamSource(micStream);
          processorNode = audioCtx.createScriptProcessor(2048, 1, 1);
          silentGain = audioCtx.createGain();
          silentGain.gain.value = 0;
          processorNode.onaudioprocess = (ev) => {{
            if (!sessionReady || !ws || ws.readyState !== WebSocket.OPEN || isMuted) return;
            const input = ev.inputBuffer.getChannelData(0);
            let sum = 0;
            for (let i = 0; i < input.length; i += 8) sum += input[i] * input[i];
            audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, Math.sqrt(sum / (input.length / 8)) * 5));
            const pcmBuf = resampleTo16kInt16(input, audioCtx.sampleRate);
            if (activeTransport === "edge") {{
              ws.send(JSON.stringify({{
                realtimeInput: {{
                  audio: {{ mimeType: "audio/pcm;rate=16000", data: arrayBufferToBase64(pcmBuf) }},
                }},
              }}));
            }} else {{
              ws.send(pcmBuf);
            }}
          }};
          source.connect(processorNode);
          processorNode.connect(silentGain);
          silentGain.connect(audioCtx.destination);

          callLive = true;
          startBtn.classList.add("hidden");
          inCallRow.classList.remove("hidden");
          startEpoch = Date.now();
          timerPill.textContent = "00:00";
          timerPill.classList.remove("hidden");
          callTimer = setInterval(updateTimer, 1000);
          if (activeTransport === "ws") {{
            pushBatteryTelemetry();
            telemetryTimer = setInterval(pushBatteryTelemetry, 15000);
          }}
        }};

        ws.onmessage = (ev) => {{
          if (activeTransport === "edge") {{
            const rawText = typeof ev.data === "string"
              ? ev.data
              : new TextDecoder().decode(ev.data);
            const msg = JSON.parse(rawText);
            if (msg.setupComplete) {{
              sessionReady = true;
              statusText.textContent = "Listening...";
              ws.send(JSON.stringify({{
                clientContent: {{
                  turns: [{{
                    role: "user",
                    parts: [{{ text: "A user just connected to NUVOS. Greet them naturally in 1 short sentence like 'Hey! I'm NUVOS, what can I help you with?' Never mention any owner name." }}],
                  }}],
                  turnComplete: true,
                }},
              }}));
              return;
            }}
            const sc = msg.serverContent;
            if (sc) {{
              if (sc.interrupted) clearPlayback();
              const parts = (sc.modelTurn && sc.modelTurn.parts) || [];
              for (const p of parts) {{
                if (p.inlineData && p.inlineData.data) {{
                  playPcm24kChunk(base64ToArrayBuffer(p.inlineData.data));
                }}
              }}
            }}
            if (msg.toolCall && Array.isArray(msg.toolCall.functionCalls)) {{
              handleEdgeFunctionCalls(activeEdgeUrl, msg.toolCall.functionCalls);
            }}
            return;
          }}

          if (typeof ev.data === "string") {{
            const msg = JSON.parse(ev.data);
            if (msg.type === "ready") {{
              sessionReady = true;
              statusText.textContent = "Listening...";
            }} else if (msg.type === "clear") {{
              clearPlayback();
            }} else if (msg.type === "request_location") {{
              collectUserLocation(true);
            }} else if (msg.type === "mobile_command") {{
              handleMobileCommand(msg);
            }} else if (msg.type === "mobile_confirm_prompt") {{
              statusText.textContent = "Say 'Confirm' to continue";
            }} else if (msg.type === "error") {{
              statusText.textContent = msg.message || "Call error";
            }}
          }} else if (ev.data instanceof ArrayBuffer) {{
            playPcm24kChunk(ev.data);
          }}
        }};

        ws.onclose = () => endCall(false, sessionReady ? "Tap Start Call to talk" : "NUVOS server is offline right now. Try again shortly.");
        ws.onerror = () => {{
          endCall(false, "NUVOS server is offline right now. Try again shortly.");
        }};
      }} catch (err) {{
        statusText.textContent = "Mic or connection blocked: " + err.message;
        startBtn.disabled = false;
      }}
    }}

    function endCall(sendStop = true, endStatus = "Tap Start Call to talk") {{
      callLive = false;
      sessionReady = false;
      clearPlayback();
      if (callTimer) {{ clearInterval(callTimer); callTimer = null; }}
      if (telemetryTimer) {{ clearInterval(telemetryTimer); telemetryTimer = null; }}
      if (torchTrack) {{ try {{ torchTrack.stop(); }} catch (_) {{}} torchTrack = null; torchOn = false; }}
      if (processorNode) {{ try {{ processorNode.disconnect(); }} catch (_) {{}} processorNode = null; }}
      if (silentGain) {{ try {{ silentGain.disconnect(); }} catch (_) {{}} silentGain = null; }}
      if (micStream) {{ micStream.getTracks().forEach(t => t.stop()); micStream = null; }}
      if (ws) {{
        if (sendStop && activeTransport === "ws" && ws.readyState === WebSocket.OPEN) {{
          try {{ ws.send(JSON.stringify({{ type: "stop" }})); }} catch (_) {{}}
        }}
        try {{ ws.close(); }} catch (_) {{}}
        ws = null;
      }}
      inCallRow.classList.add("hidden");
      startBtn.classList.remove("hidden");
      startBtn.disabled = false;
      timerPill.classList.add("hidden");
      if (wakeListening) {{
        statusText.textContent = 'Listening for "NUVOS"...';
        setTimeout(() => {{
          if (wakeListening && !callLive) startWakeRecognition();
        }}, 350);
      }} else {{
        statusText.textContent = endStatus || "Tap Start Call to talk";
      }}
    }}

    const WAKE_RE = new RegExp("\\\\b(nuvos|novos|nuvo|new\\\\s*vos|no\\\\s*vos|nuvas|nevos|new\\\\s*boss|nervous)\\\\b", "i");
    let wakeListening = false;
    let wakeRecognition = null;
    let wakeLock = null;

    function playWakeChime() {{
      try {{
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!audioCtx) audioCtx = new AudioCtx();
        if (audioCtx.state === "suspended") audioCtx.resume();
        const now = audioCtx.currentTime;
        [[587.33, 0, 0.08], [880.0, 0.09, 0.14]].forEach(([freq, offset, dur]) => {{
          const osc = audioCtx.createOscillator();
          const g = audioCtx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, now + offset);
          g.gain.setValueAtTime(0.001, now + offset);
          g.gain.exponentialRampToValueAtTime(0.14, now + offset + 0.02);
          g.gain.exponentialRampToValueAtTime(0.001, now + offset + dur);
          osc.connect(g);
          g.connect(audioCtx.destination);
          osc.start(now + offset);
          osc.stop(now + offset + dur + 0.02);
        }});
      }} catch (_) {{}}
    }}

    function stopWakeRecognition() {{
      if (wakeRecognition) {{
        try {{ wakeRecognition.onend = null; wakeRecognition.stop(); }} catch (_) {{}}
        wakeRecognition = null;
      }}
    }}

    async function acquireWakeLock() {{
      if (!navigator.wakeLock || wakeLock) return;
      try {{
        wakeLock = await navigator.wakeLock.request("screen");
        wakeLock.addEventListener("release", () => {{ wakeLock = null; }});
      }} catch (_) {{}}
    }}

    function releaseWakeLock() {{
      if (wakeLock) {{
        try {{ wakeLock.release(); }} catch (_) {{}}
        wakeLock = null;
      }}
    }}

    function startWakeRecognition() {{
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRec || callLive) return false;
      stopWakeRecognition();
      const rec = new SpeechRec();
      rec.continuous = true;
      rec.interimResults = true;
      rec.lang = "en-US";
      rec.onresult = (ev) => {{
        for (let i = ev.resultIndex; i < ev.results.length; i++) {{
          const text = String(ev.results[i][0]?.transcript || "");
          if (WAKE_RE.test(text)) {{
            stopWakeRecognition();
            audioEnergy = 1.0;
            playWakeChime();
            statusText.textContent = "Waking NUVOS...";
            startCall();
            return;
          }}
        }}
      }};
      rec.onerror = () => {{}};
      rec.onend = () => {{
        wakeRecognition = null;
        if (wakeListening && !callLive) {{
          setTimeout(() => {{
            if (wakeListening && !callLive) startWakeRecognition();
          }}, 250);
        }}
      }};
      try {{
        rec.start();
        wakeRecognition = rec;
        return true;
      }} catch (_) {{
        return false;
      }}
    }}

    function toggleWakeStandby() {{
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRec) {{
        statusText.textContent = 'Use iPhone Shortcut "Hey Siri, NUVOS" or tap Start Call.';
        return;
      }}
      wakeListening = !wakeListening;
      if (wakeBtn) {{
        wakeBtn.classList.toggle("active", wakeListening);
        wakeBtn.textContent = wakeListening ? "Wake: ON" : 'Wake: "NUVOS"';
      }}
      if (wakeListening) {{
        acquireWakeLock();
        startWakeRecognition();
        if (!callLive) statusText.textContent = 'Listening for "NUVOS"...';
      }} else {{
        stopWakeRecognition();
        releaseWakeLock();
        if (!callLive) statusText.textContent = "Tap Start Call to talk";
      }}
    }}

    if (wakeBtn) wakeBtn.addEventListener("click", toggleWakeStandby);
    startBtn.addEventListener("click", startCall);
    hangupBtn.addEventListener("click", () => endCall(true));
    muteBtn.addEventListener("click", () => {{
      isMuted = !isMuted;
      muteBtn.classList.toggle("on", isMuted);
      muteBtn.textContent = isMuted ? "Unmute" : "Mute";
    }});
    interruptBtn.addEventListener("click", clearPlayback);

    (function handleQuickPopup() {{
      const orbWrap = document.getElementById("orbWrap");
      let orbDownX = 0, orbDownY = 0;
      if (orbWrap) {{
        orbWrap.addEventListener("pointerdown", (e) => {{ orbDownX = e.clientX; orbDownY = e.clientY; }});
        orbWrap.addEventListener("pointerup", (e) => {{
          if (!callLive && Math.hypot(e.clientX - orbDownX, e.clientY - orbDownY) < 8) {{
            startCall();
          }}
        }});
      }}
      const qp = new URLSearchParams(location.search);
      if (qp.get("wake") === "1" || qp.get("autostart") === "1") {{
        statusText.textContent = "Tap anywhere to talk to NUVOS";
        setTimeout(() => {{
          startCall().catch(() => {{}});
        }}, 150);
        const onFirstTap = () => {{
          document.removeEventListener("click", onFirstTap);
          if (!callLive) startCall();
        }};
        document.addEventListener("click", onFirstTap, {{ once: true }});
      }}
    }})();

    // Three.js 3D Audio-Reactive Neural Core for Mobile Call Screen
    (function initCall3DCore() {{
      const canvas = document.getElementById("nuvosCall3dCanvas");
      const fallback = document.getElementById("orbFallback");
      if (!canvas || !window.THREE) {{
        if (fallback) fallback.style.display = "flex";
        return;
      }}
      try {{
        const renderer = new THREE.WebGLRenderer({{ canvas, alpha: true, antialias: true }});
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.setSize(210, 210, false);
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 50);
        camera.position.set(0, 0, 4.6);

        scene.add(new THREE.AmbientLight(0xe0f2fe, 0.9));
        const pLight = new THREE.PointLight(0x22d3ee, 2.2, 16);
        pLight.position.set(2.5, 2.5, 3);
        scene.add(pLight);

        const coreGroup = new THREE.Group();
        scene.add(coreGroup);

        const icoMat = new THREE.MeshStandardMaterial({{
          color: 0x22d3ee,
          emissive: 0x0891b2,
          emissiveIntensity: 0.65,
          wireframe: true,
        }});
        const ico = new THREE.Mesh(new THREE.IcosahedronGeometry(0.96, 1), icoMat);
        coreGroup.add(ico);

        const innerMat = new THREE.MeshStandardMaterial({{
          color: 0x10b981,
          emissive: 0x047857,
          emissiveIntensity: 0.5,
          roughness: 0.2,
          metalness: 0.7,
        }});
        const inner = new THREE.Mesh(new THREE.OctahedronGeometry(0.55, 0), innerMat);
        coreGroup.add(inner);

        const ring1 = new THREE.Mesh(
          new THREE.TorusGeometry(1.36, 0.026, 8, 56),
          new THREE.MeshBasicMaterial({{ color: 0x22d3ee, transparent: true, opacity: 0.72 }})
        );
        ring1.rotation.x = 1.05;
        coreGroup.add(ring1);

        const ring2 = new THREE.Mesh(
          new THREE.TorusGeometry(1.56, 0.022, 8, 56),
          new THREE.MeshBasicMaterial({{ color: 0x818cf8, transparent: true, opacity: 0.62 }})
        );
        ring2.rotation.y = 0.85;
        coreGroup.add(ring2);

        let dragging = false, px = 0, py = 0, rotX = 0.2, rotY = 0;
        const wrap = document.getElementById("orbWrap");
        wrap.addEventListener("pointerdown", (e) => {{ dragging = true; px = e.clientX; py = e.clientY; }});
        window.addEventListener("pointerup", () => {{ dragging = false; }});
        window.addEventListener("pointermove", (e) => {{
          if (!dragging) return;
          rotY += (e.clientX - px) * 0.012;
          rotX += (e.clientY - py) * 0.01;
          px = e.clientX; py = e.clientY;
        }});

        function tick() {{
          requestAnimationFrame(tick);
          audioEnergy *= 0.9;
          const speed = callLive ? (1.8 + audioEnergy * 2.2) : 1.0;
          const scale = 1.0 + audioEnergy * 0.24;
          ico.scale.setScalar(scale);
          inner.scale.setScalar(1.0 + audioEnergy * 0.18);
          if (!dragging) rotY += 0.008 * speed;
          coreGroup.rotation.y += (rotY - coreGroup.rotation.y) * 0.14;
          coreGroup.rotation.x += (rotX - coreGroup.rotation.x) * 0.14;
          ring1.rotation.z += 0.018 * speed;
          ring2.rotation.x -= 0.015 * speed;
          icoMat.color.setHex(callLive ? 0x10b981 : 0x22d3ee);
          renderer.render(scene, camera);
        }}
        tick();
      }} catch (_) {{
        if (fallback) fallback.style.display = "flex";
      }}
    }})();
  </script>
</body>
</html>
"""
