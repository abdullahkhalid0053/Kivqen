"""3D Holographic Web Command Deck for NUVOS x OpenJarvis + Live Phone Control (/)."""

from __future__ import annotations

import html
import json


def _safe_json_for_script(obj: object) -> str:
    """Serialize JSON safely for inline <script> blocks to prevent </script> XSS."""
    return (
        json.dumps(obj)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_dashboard_3d_html(
    owner_name: str = "Abdullah",
    live_model: str = "gemini-4-live",
    live_voice: str = "Puck",
    openjarvis_status: dict | None = None,
    mobile_status: dict | None = None,
) -> str:
    """Render the interactive Three.js 3D NUVOS x OpenJarvis Web Command Deck."""
    cfg_json = _safe_json_for_script(
        {
            "ownerName": owner_name,
            "liveModel": live_model,
            "liveVoice": live_voice,
            "openjarvis": openjarvis_status or {},
            "mobile": mobile_status or {},
        }
    )
    safe_owner = html.escape(owner_name or "Abdullah")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="referrer" content="no-referrer" />
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'" />
  <title>Kivqen × OpenJarvis — 3D Holographic Command Deck</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #040712;
      --panel: rgba(12, 18, 36, 0.84);
      --border: rgba(56, 189, 248, 0.25);
      --cyan: #22d3ee;
      --violet: #a78bfa;
      --emerald: #10b981;
      --amber: #f59e0b;
      --text: #f8fafc;
      --muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      min-height: 100vh;
      font-family: "Space Grotesk", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background:
        radial-gradient(circle at 18% 15%, rgba(34, 211, 238, 0.14), transparent 45%),
        radial-gradient(circle at 82% 80%, rgba(167, 139, 250, 0.15), transparent 50%),
        var(--bg);
      color: var(--text);
      line-height: 1.5;
      overflow-x: hidden;
    }}
    .deck-shell {{
      max-width: 1260px;
      margin: 0 auto;
      padding: 20px 22px 44px;
    }}
    .topbar {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      padding: 14px 20px;
      border-radius: 16px;
      background: var(--panel);
      border: 1px solid var(--border);
      backdrop-filter: blur(12px);
      margin-bottom: 22px;
    }}
    .brand-group {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .brand-pulse {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--cyan);
      box-shadow: 0 0 14px var(--cyan);
      animation: pulseGlow 1.9s ease-in-out infinite;
    }}
    @keyframes pulseGlow {{
      0%, 100% {{ transform: scale(0.92); opacity: 0.7; }}
      50% {{ transform: scale(1.25); opacity: 1; }}
    }}
    .brand-title {{
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 2px;
      color: #fff;
    }}
    .brand-sub {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 11px;
      color: var(--cyan);
      letter-spacing: 0.8px;
    }}
    .topbar-actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    .pill-chip {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 11px;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid rgba(148, 163, 184, 0.3);
      background: rgba(15, 23, 42, 0.85);
      color: #cbd5e1;
    }}
    .pill-chip.ok {{
      border-color: rgba(16, 185, 129, 0.45);
      color: #a7f3d0;
      background: rgba(6, 78, 59, 0.35);
    }}
    .btn-call-hero {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 18px;
      border-radius: 999px;
      border: none;
      text-decoration: none;
      font-weight: 700;
      font-size: 13px;
      color: #03151d;
      background: linear-gradient(135deg, var(--cyan), var(--emerald));
      box-shadow: 0 10px 26px rgba(34, 211, 238, 0.28);
      cursor: pointer;
      transition: transform 0.2s ease;
    }}
    .btn-call-hero:hover {{
      transform: translateY(-2px);
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 20px;
      margin-bottom: 22px;
    }}
    .holo-stage-card {{
      position: relative;
      border-radius: 22px;
      border: 1px solid var(--border);
      background: radial-gradient(circle at 50% 45%, rgba(34, 211, 238, 0.14), rgba(10, 15, 32, 0.92) 72%);
      padding: 16px;
      overflow: hidden;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    }}
    .holo-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      gap: 8px;
    }}
    .holo-label {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 1.2px;
      color: #bae6fd;
    }}
    .state-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .state-pill {{
      border: 1px solid rgba(56, 189, 248, 0.3);
      background: rgba(15, 23, 42, 0.85);
      color: var(--muted);
      font-family: "IBM Plex Mono", monospace;
      font-size: 10px;
      padding: 4px 10px;
      border-radius: 999px;
      cursor: pointer;
    }}
    .state-pill.active {{
      color: #03151d;
      background: var(--cyan);
      border-color: var(--cyan);
      font-weight: 700;
    }}
    .canvas-wrap {{
      position: relative;
      height: 360px;
      width: 100%;
      border-radius: 16px;
      overflow: hidden;
      cursor: grab;
      touch-action: pan-y;
    }}
    .canvas-wrap:active {{ cursor: grabbing; }}
    #nuvosReactor3dCanvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}
    .holo-foot {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 10px;
      font-family: "IBM Plex Mono", monospace;
      font-size: 11px;
      color: var(--muted);
    }}
    .cards-col {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .tilt-card {{
      border-radius: 20px;
      border: 1px solid var(--border);
      background: var(--panel);
      padding: 20px;
      backdrop-filter: blur(12px);
      transform-style: preserve-3d;
      transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .tilt-card:hover {{
      border-color: rgba(34, 211, 238, 0.55);
      box-shadow: 0 18px 40px rgba(0, 0, 0, 0.4);
    }}
    .card-kicker {{
      font-family: "IBM Plex Mono", monospace;
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: var(--violet);
      margin-bottom: 6px;
    }}
    .tilt-card h2 {{
      font-size: 18px;
      margin-bottom: 8px;
      color: #fff;
    }}
    .tilt-card p {{
      font-size: 13px;
      color: var(--muted);
      margin-bottom: 14px;
    }}
    .kv-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin-bottom: 12px;
    }}
    .kv-box {{
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(51, 65, 85, 0.65);
      border-radius: 12px;
      padding: 10px 12px;
    }}
    .kv-box small {{
      display: block;
      font-family: "IBM Plex Mono", monospace;
      font-size: 10px;
      color: var(--muted);
      margin-bottom: 2px;
    }}
    .kv-box strong {{
      font-size: 13px;
      color: #e0f2fe;
    }}
    .quick-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
    }}
    .action-btn {{
      border: 1px solid rgba(56, 189, 248, 0.35);
      background: rgba(14, 116, 144, 0.25);
      color: #e0f2fe;
      border-radius: 10px;
      padding: 9px 10px;
      font-family: inherit;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s ease;
    }}
    .action-btn:hover {{
      background: rgba(34, 211, 238, 0.24);
      border-color: var(--cyan);
      transform: translateY(-1px);
    }}
    .action-log {{
      margin-top: 10px;
      font-family: "IBM Plex Mono", monospace;
      font-size: 11px;
      color: #a7f3d0;
      min-height: 18px;
    }}
    .lower-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
    }}
    .form-inline {{
      display: flex;
      gap: 8px;
    }}
    .input-dark {{
      flex: 1;
      background: rgba(4, 7, 18, 0.85);
      border: 1px solid rgba(56, 189, 248, 0.3);
      border-radius: 10px;
      padding: 9px 12px;
      color: #f8fafc;
      font-family: inherit;
      font-size: 13px;
    }}
    @media (max-width: 960px) {{
      .hero-grid, .lower-grid {{ grid-template-columns: 1fr; }}
      .canvas-wrap {{ height: 290px; }}
    }}
  </style>
</head>
<body>
  <div class="deck-shell">
    <header class="topbar">
      <div class="brand-group">
        <span class="brand-pulse"></span>
        <div>
          <div class="brand-title">Kivqen &times; OPENJARVIS</div>
          <div class="brand-sub">3D Holographic Command Deck &bull; Owner: {safe_owner}</div>
        </div>
      </div>
      <div class="topbar-actions">
        <span class="pill-chip ok" id="ojStatusChip">OpenJarvis: Checking...</span>
        <span class="pill-chip" id="mobStatusChip">Mobile WS: 0 connected</span>
        <a href="/call?mode=owner_command" class="btn-call-hero">Launch 3D Phone Call &amp; Mobile Control</a>
      </div>
    </header>

    <section class="hero-grid">
      <div class="holo-stage-card">
        <div class="holo-header">
          <span class="holo-label">3D Dual-Core Neural Reactor &bull; Drag to Orbit</span>
          <div class="state-pills" role="group" aria-label="3D Core State">
            <button type="button" class="state-pill active" data-state="idle">IDLE</button>
            <button type="button" class="state-pill" data-state="listening">LISTENING</button>
            <button type="button" class="state-pill" data-state="thinking">OPENJARVIS</button>
            <button type="button" class="state-pill" data-state="mobile">MOBILE CTRL</button>
          </div>
        </div>
        <div class="canvas-wrap">
          <canvas id="nuvosReactor3dCanvas"></canvas>
        </div>
        <div class="holo-foot">
          <span>Inner Core: Kivqen Gemini Live ({html.escape(live_model)})</span>
          <span>Outer Ring: OpenJarvis Engine</span>
        </div>
      </div>

      <div class="cards-col">
        <article class="tilt-card">
          <div class="card-kicker">Unified Intelligence Stack</div>
          <h2>OpenJarvis Bridge</h2>
          <p>Local-first OpenJarvis agents, skills, Intelligence-Per-Watt telemetry, and hybrid-search memory attached natively to Kivqen.</p>
          <div class="kv-grid">
            <div class="kv-box"><small>Engine Mode</small><strong id="ojEngineVal">—</strong></div>
            <div class="kv-box"><small>Active Model</small><strong id="ojModelVal">—</strong></div>
          </div>
          <div class="form-inline">
            <input id="ojQuickInput" type="text" class="input-dark" placeholder="Query OpenJarvis telemetry / status..." />
            <button type="button" class="action-btn" id="ojQueryBtn">Run</button>
          </div>
          <div class="action-log" id="ojOutput">Ready for bidirectional Kivqen &harr; OpenJarvis calls.</div>
        </article>

        <article class="tilt-card">
          <div class="card-kicker">In-Call Device Control</div>
          <h2>Phone Call Mobile Control Hub</h2>
          <p>Speak to Kivqen from your phone at <code>/call</code> to control apps, flashlight, navigation, media, WhatsApp, and ADB hands-free.</p>
          <div class="quick-grid">
            <button type="button" class="action-btn mob-cmd-btn" data-action="hardware" data-feature="flashlight" data-state="toggle">Toggle Flashlight</button>
            <button type="button" class="action-btn mob-cmd-btn" data-action="hardware" data-feature="vibrate" data-state="pulse">Vibrate Phone</button>
            <button type="button" class="action-btn mob-cmd-btn" data-action="open_app" data-app="youtube">Open YouTube on Phone</button>
            <button type="button" class="action-btn mob-cmd-btn" data-action="open_app" data-app="whatsapp">Open WhatsApp on Phone</button>
          </div>
          <div class="action-log" id="mobCmdLog">Waiting for live /call WebSocket or Wireless ADB target...</div>
        </article>
      </div>
    </section>

    <section class="lower-grid">
      <article class="tilt-card">
        <div class="card-kicker">Transport 01</div>
        <h2>Live Call WebSocket</h2>
        <p>Full-duplex 16kHz/24kHz Gemini Live audio stream paired with instant in-band JSON mobile commands, torch API, vibration &amp; battery telemetry.</p>
      </article>
      <article class="tilt-card">
        <div class="card-kicker">Transport 02</div>
        <h2>Wireless &amp; USB ADB</h2>
        <p>Direct Android OS automation for tapping, swiping, typing, toggling Wi-Fi/Bluetooth/DND, launching 25+ apps, and media keyevents.</p>
      </article>
      <article class="tilt-card">
        <div class="card-kicker">Voice Safety Gate</div>
        <h2>Caller Isolation &amp; Confirm</h2>
        <p>Inbound stranger calls never receive device-control tools; sensitive owner sends/dials require explicit verbal &ldquo;Confirm&rdquo; before execution.</p>
      </article>
    </section>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js" integrity="sha384-CI3ELBVUz9XQO+97x6nwMDPosPR5XvsxW2ua7N1Xeygeh1IxtgqtCkGfQY9WWdHu" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <script>
    const INITIAL_DATA = {cfg_json};

    function applyTelemetry(data) {{
      const oj = data.openjarvis || {{}};
      const mob = data.mobile || {{}};
      const ojChip = document.getElementById("ojStatusChip");
      const mobChip = document.getElementById("mobStatusChip");
      if (ojChip) {{
        ojChip.textContent = oj.available ? ("OpenJarvis: " + (oj.status_label || "Online")) : "OpenJarvis: Offline";
        ojChip.classList.toggle("ok", !!oj.available);
      }}
      if (mobChip) {{
        const wsN = mob.ws_connected_count || 0;
        const tel = mob.telemetry || {{}};
        const bat = tel.battery_pct != null ? (" • Battery " + tel.battery_pct + "%") : "";
        mobChip.textContent = "Mobile WS: " + wsN + " connected" + (mob.adb_available ? " • ADB Ready" : "") + bat;
        mobChip.classList.toggle("ok", wsN > 0 || !!mob.adb_available);
      }}
      const eEl = document.getElementById("ojEngineVal");
      const mEl = document.getElementById("ojModelVal");
      if (eEl) eEl.textContent = oj.engine || "cloud";
      if (mEl) mEl.textContent = oj.model || "auto";
    }}
    applyTelemetry(INITIAL_DATA);

    async function refreshStatus() {{
      try {{
        const res = await fetch("/api/status");
        if (res.ok) applyTelemetry(await res.json());
      }} catch (_) {{}}
    }}
    setInterval(refreshStatus, 4000);

    document.querySelectorAll(".mob-cmd-btn").forEach((btn) => {{
      btn.addEventListener("click", async () => {{
        const log = document.getElementById("mobCmdLog");
        const action = btn.getAttribute("data-action");
        const params = {{}};
        if (btn.dataset.feature) params.feature = btn.dataset.feature;
        if (btn.dataset.state) params.state = btn.dataset.state;
        if (btn.dataset.app) params.app_name = btn.dataset.app;
        log.textContent = "Dispatching " + action + "...";
        try {{
          const res = await fetch("/api/mobile/command", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ action, params }}),
          }});
          const data = await res.json();
          log.textContent = data.message || data.error || JSON.stringify(data);
        }} catch (err) {{
          log.textContent = "Error: " + err.message;
        }}
      }});
    }});

    const ojBtn = document.getElementById("ojQueryBtn");
    if (ojBtn) {{
      ojBtn.addEventListener("click", async () => {{
        const inp = document.getElementById("ojQuickInput");
        const out = document.getElementById("ojOutput");
        const query = (inp.value || "").trim() || "status";
        out.textContent = "Running OpenJarvis query...";
        try {{
          const res = await fetch("/api/openjarvis/execute", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ command: "status", query }}),
          }});
          const data = await res.json();
          out.textContent = data.summary || JSON.stringify(data);
        }} catch (err) {{
          out.textContent = "Error: " + err.message;
        }}
      }});
    }}

    // Interactive 3D Card Tilt
    document.querySelectorAll(".tilt-card").forEach((card) => {{
      card.addEventListener("pointermove", (e) => {{
        const r = card.getBoundingClientRect();
        if (!r.width || !r.height) return;
        const px = (e.clientX - r.left) / r.width;
        const py = (e.clientY - r.top) / r.height;
        card.style.transform = `perspective(900px) rotateX(${{((0.5 - py) * 7).toFixed(2)}}deg) rotateY(${{((px - 0.5) * 7).toFixed(2)}}deg)`;
      }});
      card.addEventListener("pointerleave", () => {{ card.style.transform = ""; }});
    }});

    // Three.js 3D Dual-Core Holographic Reactor
    (function initReactor() {{
      const canvas = document.getElementById("nuvosReactor3dCanvas");
      if (!canvas || !window.THREE) return;
      const wrap = canvas.parentElement;
      const renderer = new THREE.WebGLRenderer({{ canvas, alpha: true, antialias: true }});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(40, 1.6, 0.1, 100);
      camera.position.set(0, 0.5, 6.2);

      scene.add(new THREE.AmbientLight(0xe0f2fe, 0.85));
      const lightA = new THREE.PointLight(0x22d3ee, 2.2, 20);
      lightA.position.set(3, 3, 4);
      scene.add(lightA);
      const lightB = new THREE.PointLight(0xa78bfa, 2.0, 20);
      lightB.position.set(-4, -2, 3);
      scene.add(lightB);

      const rig = new THREE.Group();
      scene.add(rig);

      const innerMat = new THREE.MeshStandardMaterial({{
        color: 0x22d3ee,
        emissive: 0x0891b2,
        emissiveIntensity: 0.55,
        wireframe: true,
      }});
      const innerCore = new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 1), innerMat);
      rig.add(innerCore);

      const solidMat = new THREE.MeshStandardMaterial({{
        color: 0x0ea5e9,
        emissive: 0x0284c7,
        emissiveIntensity: 0.4,
        roughness: 0.2,
        metalness: 0.7,
        transparent: true,
        opacity: 0.42,
      }});
      const solidCore = new THREE.Mesh(new THREE.IcosahedronGeometry(0.78, 0), solidMat);
      rig.add(solidCore);

      const ring1Mat = new THREE.MeshBasicMaterial({{ color: 0x22d3ee, transparent: true, opacity: 0.65 }});
      const ring1 = new THREE.Mesh(new THREE.TorusGeometry(1.68, 0.024, 10, 72), ring1Mat);
      ring1.rotation.x = 1.1;
      rig.add(ring1);

      const ring2Mat = new THREE.MeshBasicMaterial({{ color: 0xa78bfa, transparent: true, opacity: 0.65 }});
      const ring2 = new THREE.Mesh(new THREE.TorusGeometry(2.05, 0.022, 10, 72), ring2Mat);
      ring2.rotation.y = 0.9;
      rig.add(ring2);

      const satGeo = new THREE.OctahedronGeometry(0.16, 0);
      const satMat = new THREE.MeshStandardMaterial({{ color: 0x10b981, emissive: 0x059669, emissiveIntensity: 0.7 }});
      const satMesh = new THREE.Mesh(satGeo, satMat);
      rig.add(satMesh);

      const pCount = 90;
      const pPos = new Float32Array(pCount * 3);
      for (let i = 0; i < pCount; i++) {{
        const a = Math.random() * Math.PI * 2;
        const r = 1.4 + Math.random() * 1.9;
        pPos[i * 3] = Math.cos(a) * r;
        pPos[i * 3 + 1] = (Math.random() - 0.5) * 2.4;
        pPos[i * 3 + 2] = Math.sin(a) * r;
      }}
      const pGeom = new THREE.BufferGeometry();
      pGeom.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
      const pMat = new THREE.PointsMaterial({{ color: 0xbae6fd, size: 0.06, transparent: true, opacity: 0.78 }});
      const cloud = new THREE.Points(pGeom, pMat);
      rig.add(cloud);

      const PALETTES = {{
        idle: {{ core: 0x22d3ee, ring: 0xa78bfa, speed: 1.0 }},
        listening: {{ core: 0x06b6d4, ring: 0x38bdf8, speed: 2.1 }},
        thinking: {{ core: 0xa78bfa, ring: 0x818cf8, speed: 2.6 }},
        mobile: {{ core: 0x10b981, ring: 0x22d3ee, speed: 2.3 }},
      }};
      let currentSpeed = 1.0;

      document.querySelectorAll(".state-pill[data-state]").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          const pal = PALETTES[btn.dataset.state] || PALETTES.idle;
          document.querySelectorAll(".state-pill").forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          innerMat.color.setHex(pal.core);
          ring1Mat.color.setHex(pal.core);
          ring2Mat.color.setHex(pal.ring);
          currentSpeed = pal.speed;
        }});
      }});

      function resize() {{
        const w = wrap.clientWidth || 640;
        const h = wrap.clientHeight || 340;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h, false);
      }}
      resize();
      window.addEventListener("resize", resize);

      let dragging = false, px = 0, py = 0, rotX = 0.14, rotY = 0.0;
      canvas.addEventListener("pointerdown", (e) => {{ dragging = true; px = e.clientX; py = e.clientY; }});
      window.addEventListener("pointerup", () => {{ dragging = false; }});
      window.addEventListener("pointermove", (e) => {{
        if (!dragging) return;
        rotY += (e.clientX - px) * 0.008;
        rotX = Math.max(-0.6, Math.min(0.6, rotX + (e.clientY - py) * 0.006));
        px = e.clientX; py = e.clientY;
      }});

      let t = 0;
      function tick() {{
        requestAnimationFrame(tick);
        t += 0.016 * currentSpeed;
        if (!dragging) rotY += 0.004 * currentSpeed;
        rig.rotation.y += (rotY - rig.rotation.y) * 0.1;
        rig.rotation.x += (rotX - rig.rotation.x) * 0.1;
        innerCore.rotation.y += 0.009 * currentSpeed;
        innerCore.rotation.x += 0.005 * currentSpeed;
        solidCore.rotation.y -= 0.012 * currentSpeed;
        ring1.rotation.z += 0.014 * currentSpeed;
        ring2.rotation.x -= 0.011 * currentSpeed;
        satMesh.position.set(Math.cos(t * 1.4) * 2.05, Math.sin(t * 1.1) * 0.45, Math.sin(t * 1.4) * 2.05);
        satMesh.rotation.y += 0.03;
        cloud.rotation.y -= 0.003;
        renderer.render(scene, camera);
      }}
      tick();
    }})();
  </script>
</body>
</html>
"""
