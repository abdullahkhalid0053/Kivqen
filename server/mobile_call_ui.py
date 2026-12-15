"""3D Mobile-first Web Audio API live phone call + mobile device control screen (/call)."""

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
) -> str:
    """Render standalone 3D mobile call UI connecting via WebSocket to /ws/mobile-call."""
    cfg_json = json.dumps(
        {
            "token": token,
            "mode": mode,
            "ownerName": owner_name,
            "contactName": contact_name,
            "purpose": purpose,
            "voice": voice,
        }
    )
    safe_owner = html.escape(owner_name or "Abdullah")
    safe_contact = html.escape(contact_name or "NUVOS")
    safe_purpose = html.escape(purpose or "Live 3D voice & mobile device control")
    has_token = "true" if token else "false"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
  <meta name="theme-color" content="#040713" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-title" content="NUVOS" />
  <link rel="manifest" href="/manifest.webmanifest" />
  <title>NUVOS Call • 3D Mobile Control</title>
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
      background: radial-gradient(circle at 50% 14%, rgba(34,211,238,0.18), transparent 52%),
                  radial-gradient(circle at 82% 82%, rgba(129,140,248,0.16), transparent 55%),
                  var(--bg);
      color: var(--text);
      display: flex;
      justify-content: center;
      padding: 16px 14px 24px;
    }}
    .phone-shell {{
      width: 100%;
      max-width: 440px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .top-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 2px 4px;
    }}
    .brand {{
      font-weight: 800;
      letter-spacing: 2.2px;
      font-size: 12px;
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
    .caller-stage {{
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 8px;
    }}
    .orb-3d-wrap {{
      position: relative;
      width: 190px;
      height: 190px;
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
      width: 96px;
      height: 96px;
      border-radius: 50%;
      border: 2px solid var(--cyan);
      background: radial-gradient(circle at 30% 30%, #bae6fd, #0891b2 48%, #0f172a 95%);
      display: none;
      align-items: center;
      justify-content: center;
      font-size: 32px;
      font-weight: 800;
      box-shadow: 0 0 32px rgba(34,211,238,0.38);
    }}
    .caller-title {{
      font-size: 21px;
      font-weight: 700;
      margin: 0;
    }}
    .status-sub {{
      font-size: 12.5px;
      color: var(--muted);
      margin: 0;
      max-width: 94%;
    }}
    .mode-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 11px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      backdrop-filter: blur(10px);
    }}
    .mode-row {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 6px;
    }}
    .mode-btn {{
      background: rgba(30, 41, 59, 0.85);
      color: var(--muted);
      border: 1px solid rgba(71, 85, 105, 0.6);
      border-radius: 10px;
      padding: 8px 6px;
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
    }}
    .mode-btn.active {{
      color: #ecfeff;
      background: rgba(14, 116, 144, 0.62);
      border-color: var(--cyan);
    }}
    .mobile-hub {{
      background: var(--card);
      border: 1px solid rgba(16, 185, 129, 0.35);
      border-radius: 16px;
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .hub-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      font-weight: 700;
      color: #6ee7b7;
      letter-spacing: 0.7px;
    }}
    .hub-log {{
      font-size: 12px;
      color: #e2e8f0;
      line-height: 1.35;
    }}
    .action-launch-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      margin-top: 4px;
      padding: 8px 12px;
      border-radius: 10px;
      background: linear-gradient(135deg, #10b981, #06b6d4);
      color: #03151d;
      font-size: 12px;
      font-weight: 700;
      text-decoration: none;
      border: none;
      cursor: pointer;
    }}
    .captions {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 11px;
      height: 155px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 7px;
      font-size: 12.5px;
      line-height: 1.4;
    }}
    .cap-line {{
      padding: 7px 10px;
      border-radius: 10px;
      max-width: 92%;
    }}
    .cap-nuvos {{
      align-self: flex-start;
      background: rgba(30, 41, 59, 0.9);
      border: 1px solid rgba(129, 140, 248, 0.35);
    }}
    .cap-caller {{
      align-self: flex-end;
      background: rgba(14, 116, 144, 0.55);
      border: 1px solid rgba(34, 211, 238, 0.45);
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
      padding: 14px 12px;
      font-size: 13.5px;
      font-weight: 700;
      cursor: pointer;
      color: #fff;
    }}
    button.answer {{
      background: linear-gradient(135deg, #10b981, #06b6d4);
      color: #03151d;
      box-shadow: 0 8px 24px rgba(16, 185, 129, 0.35);
      width: 100%;
      font-size: 15px;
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
      <span class="brand">NUVOS &bull; 3D CALL CONTROL</span>
      <div class="top-pills">
        <a href="/" class="timer-pill" style="text-decoration:none;color:#7dd3fc;">3D Deck</a>
        <span class="timer-pill" id="timerPill">Ready</span>
      </div>
    </div>

    <section class="caller-stage">
      <div class="orb-3d-wrap" id="orbWrap">
        <canvas id="nuvosCall3dCanvas"></canvas>
        <div class="orb-fallback" id="orbFallback">N</div>
      </div>
      <h1 class="caller-title" id="callerTitle">{safe_contact if contact_name else f"NUVOS for {safe_owner}"}</h1>
      <p class="status-sub" id="statusText">{safe_purpose}</p>
    </section>

    <section class="mode-card" id="modeCard">
      <div style="font-size:10.5px;font-weight:700;color:#94a3b8;letter-spacing:0.8px;">CALL &amp; CONTROL MODE</div>
      <div class="mode-row">
        <button class="mode-btn" data-mode="owner_command">Control My Phone</button>
        <button class="mode-btn" data-mode="outbound_owner">For {safe_owner}</button>
        <button class="mode-btn" data-mode="inbound_busy">Busy Mode</button>
        <button class="mode-btn" data-mode="outbound_other">On Behalf</button>
      </div>
    </section>

    <section class="mobile-hub" id="mobileHub">
      <div class="hub-head">
        <span>MOBILE CONTROL BRIDGE</span>
        <span id="mobBatTag">Live WS</span>
      </div>
      <div class="hub-log" id="mobHubLog">Call NUVOS and say &ldquo;open YouTube&rdquo;, &ldquo;turn on flashlight&rdquo;, &ldquo;navigate to campus&rdquo;, or &ldquo;message Hassan on WhatsApp&rdquo;.</div>
      <div id="mobActionHost" class="hidden"></div>
    </section>

    <section class="captions" id="captions">
      <div class="cap-line cap-nuvos">Tap Answer / Start Call to talk live with NUVOS &amp; control your phone hands-free.</div>
    </section>

    <section class="controls">
      <button class="ctrl answer" id="startBtn">Answer / Start 3D Call</button>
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
    const HAS_TOKEN = {has_token};
    let selectedMode = INITIAL_CFG.mode || "owner_command";

    const modeCard = document.getElementById("modeCard");
    if (HAS_TOKEN) modeCard.classList.add("hidden");

    const modeBtns = document.querySelectorAll(".mode-btn");
    function syncModeButtons() {{
      modeBtns.forEach(b => b.classList.toggle("active", b.dataset.mode === selectedMode));
    }}
    modeBtns.forEach(b => b.addEventListener("click", () => {{
      selectedMode = b.dataset.mode;
      syncModeButtons();
    }}));
    syncModeButtons();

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
    const _deckLink = document.querySelector('a[href="/"]');
    if (_deckLink && getMobileSecret()) {{
      _deckLink.href = "/?secret=" + encodeURIComponent(getMobileSecret());
    }}

    const startBtn = document.getElementById("startBtn");
    const inCallRow = document.getElementById("inCallRow");
    const muteBtn = document.getElementById("muteBtn");
    const interruptBtn = document.getElementById("interruptBtn");
    const hangupBtn = document.getElementById("hangupBtn");
    const statusText = document.getElementById("statusText");
    const timerPill = document.getElementById("timerPill");
    const captions = document.getElementById("captions");
    const mobHubLog = document.getElementById("mobHubLog");
    const mobActionHost = document.getElementById("mobActionHost");
    const mobBatTag = document.getElementById("mobBatTag");

    let ws = null;
    let audioCtx = null;
    let analyserNode = null;
    let micStream = null;
    let processorNode = null;
    let torchTrack = null;
    let torchOn = false;
    let isMuted = false;
    let nextPlayTime = 0;
    let activeSources = [];
    let callTimer = null;
    let telemetryTimer = null;
    let startEpoch = 0;
    let audioEnergy = 0.0;
    let callLive = false;

    function addCaption(speaker, text) {{
      if (!text || !text.trim()) return;
      const div = document.createElement("div");
      div.className = "cap-line " + (speaker === "caller" ? "cap-caller" : "cap-nuvos");
      div.textContent = (speaker === "caller" ? "You: " : "NUVOS: ") + text.trim();
      captions.appendChild(div);
      captions.scrollTop = captions.scrollHeight;
    }}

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
      mobHubLog.textContent = "Executed: " + label;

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
          mobBatTag.textContent = "Bat " + payload.battery_pct + "%";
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

    async function startCall() {{
      startBtn.disabled = true;
      statusText.textContent = "Connecting 3D Neural Core & Gemini Live...";

      try {{
        const AudioContextCls = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AudioContextCls();
        if (audioCtx.state === "suspended") await audioCtx.resume();
        analyserNode = audioCtx.createAnalyser();
        analyserNode.fftSize = 64;

        micStream = await navigator.mediaDevices.getUserMedia({{
          audio: {{
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
            channelCount: 1,
          }},
        }});

        const proto = location.protocol === "https:" ? "wss:" : "ws:";
        ws = new WebSocket(`${{proto}}//${{location.host}}/ws/mobile-call`);
        ws.binaryType = "arraybuffer";

        ws.onopen = () => {{
          ws.send(JSON.stringify({{
            type: "start",
            token: INITIAL_CFG.token || "",
            mode: selectedMode,
            contact_name: INITIAL_CFG.contactName || "",
            purpose: INITIAL_CFG.purpose || "",
            secret: getMobileSecret(),
          }}));

          const source = audioCtx.createMediaStreamSource(micStream);
          processorNode = audioCtx.createScriptProcessor(2048, 1, 1);
          processorNode.onaudioprocess = (ev) => {{
            if (!ws || ws.readyState !== WebSocket.OPEN || isMuted) return;
            const input = ev.inputBuffer.getChannelData(0);
            let sum = 0;
            for (let i = 0; i < input.length; i += 8) sum += input[i] * input[i];
            audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, Math.sqrt(sum / (input.length / 8)) * 5));
            const pcmBuf = resampleTo16kInt16(input, audioCtx.sampleRate);
            ws.send(pcmBuf);
          }};
          source.connect(processorNode);
          processorNode.connect(audioCtx.destination);

          callLive = true;
          startBtn.classList.add("hidden");
          inCallRow.classList.remove("hidden");
          startEpoch = Date.now();
          callTimer = setInterval(updateTimer, 1000);
          pushBatteryTelemetry();
          telemetryTimer = setInterval(pushBatteryTelemetry, 15000);
        }};

        ws.onmessage = (ev) => {{
          if (typeof ev.data === "string") {{
            const msg = JSON.parse(ev.data);
            if (msg.type === "ready") {{
              statusText.textContent = `Connected (${{msg.voice || "Puck"}} • ${{msg.mode || selectedMode}})`;
            }} else if (msg.type === "clear") {{
              clearPlayback();
            }} else if (msg.type === "transcript") {{
              addCaption(msg.speaker, msg.text);
            }} else if (msg.type === "mobile_command") {{
              handleMobileCommand(msg);
            }} else if (msg.type === "mobile_confirm_prompt") {{
              mobHubLog.textContent = "Say 'Confirm' to execute: " + (msg.reason || "mobile action");
            }} else if (msg.type === "error") {{
              statusText.textContent = msg.message || "Call error";
            }}
          }} else if (ev.data instanceof ArrayBuffer) {{
            playPcm24kChunk(ev.data);
          }}
        }};

        ws.onclose = () => endCall(false);
        ws.onerror = () => {{
          statusText.textContent = "Connection error.";
          endCall(false);
        }};
      }} catch (err) {{
        statusText.textContent = "Mic or connection blocked: " + err.message;
        startBtn.disabled = false;
      }}
    }}

    function endCall(sendStop = true) {{
      callLive = false;
      clearPlayback();
      if (callTimer) {{ clearInterval(callTimer); callTimer = null; }}
      if (telemetryTimer) {{ clearInterval(telemetryTimer); telemetryTimer = null; }}
      if (torchTrack) {{ try {{ torchTrack.stop(); }} catch (_) {{}} torchTrack = null; torchOn = false; }}
      if (processorNode) {{ try {{ processorNode.disconnect(); }} catch (_) {{}} processorNode = null; }}
      if (micStream) {{ micStream.getTracks().forEach(t => t.stop()); micStream = null; }}
      if (ws) {{
        if (sendStop && ws.readyState === WebSocket.OPEN) {{
          try {{ ws.send(JSON.stringify({{ type: "stop" }})); }} catch (_) {{}}
        }}
        try {{ ws.close(); }} catch (_) {{}}
        ws = null;
      }}
      inCallRow.classList.add("hidden");
      startBtn.classList.remove("hidden");
      startBtn.disabled = false;
      timerPill.textContent = "Ended";
      statusText.textContent = "Call ended. Tap to call again.";
    }}

    startBtn.addEventListener("click", startCall);
    hangupBtn.addEventListener("click", () => endCall(true));
    muteBtn.addEventListener("click", () => {{
      isMuted = !isMuted;
      muteBtn.classList.toggle("on", isMuted);
      muteBtn.textContent = isMuted ? "Unmute" : "Mute";
    }});
    interruptBtn.addEventListener("click", clearPlayback);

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
        renderer.setSize(190, 190, false);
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
