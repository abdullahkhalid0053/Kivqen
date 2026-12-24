/* ==========================================================================
   Olirm Studio-Shaded Glossy 3D Jelly & Metaball Engine (HiDPI Canvas 2D)
   Blazing-fast 60fps gummy-glass rendering, cursor tracking, pull-to-split & merge
   ========================================================================== */

(function () {
  "use strict";

  const ROLES = [
    {
      id: "support",
      index: 0,
      label: "Support",
      dockLabel: "support agent",
      shortTitle: "Support Agent",
      bg: "#78c4f4",
      cta: "#1a4ed8",
      ctaDark: "#103299",
      ctaGlow: "rgba(26, 78, 216, 0.36)",
      accent: "#1c64f2",
      soft: "#e0f2fe",
      badgeDot: "#1c64f2",
      palette: {
        highlight: "#bce8ff",
        mid: "#1b76ff",
        deep: "#0b3ab8",
        rim: "#7dd3fc",
        glow: "rgba(186, 232, 255, 0.72)",
        propLight: "#76b9ff",
        propMid: "#1256e8",
        propDark: "#08298c"
      },
      tagline: "Voice & FAST-NUCES Guide",
      description:
        "Real-time voice guide for FAST-NUCES students (CFD, Islamabad, Lahore, Karachi, Peshawar & Multan) covering FLEX, GPA, attendance, and campus life."
    },
    {
      id: "researcher",
      index: 1,
      label: "Researcher",
      dockLabel: "researcher",
      shortTitle: "Researcher",
      bg: "#eba834",
      cta: "#a83b14",
      ctaDark: "#702409",
      ctaGlow: "rgba(168, 59, 20, 0.36)",
      accent: "#ea8c0a",
      soft: "#fef3c7",
      badgeDot: "#d97706",
      palette: {
        highlight: "#fff4b0",
        mid: "#f7a40a",
        deep: "#b84404",
        rim: "#fde047",
        glow: "rgba(255, 240, 150, 0.74)",
        propLight: "#ffd66b",
        propMid: "#dc6e04",
        propDark: "#8c3303"
      },
      tagline: "OpenJarvis Deep Research",
      description:
        "Synthesizes sources, searches memories & skills through the bidirectional OpenJarvis bridge, and summarizes live web pages on command."
    },
    {
      id: "coder",
      index: 2,
      label: "Coder",
      dockLabel: "coder",
      shortTitle: "Coder",
      bg: "#88e224",
      cta: "#15803d",
      ctaDark: "#0c4f24",
      ctaGlow: "rgba(21, 128, 61, 0.36)",
      accent: "#22c55e",
      soft: "#ecfccb",
      badgeDot: "#16a34a",
      palette: {
        highlight: "#e8ff9c",
        mid: "#28d422",
        deep: "#0d741c",
        rim: "#bef264",
        glow: "rgba(220, 255, 130, 0.74)",
        propLight: "#9ef86a",
        propMid: "#19a628",
        propDark: "#0a5719"
      },
      tagline: "Windows-MCP 77-Tool Agent",
      description:
        "Executes 21 OS automation tools + 56 custom Olirm tools: manages files, runs diagnostics, automates desktop workflows, and guards destructive actions."
    },
    {
      id: "designer",
      index: 3,
      label: "Designer",
      dockLabel: "designer",
      shortTitle: "Designer",
      bg: "#a37cf2",
      cta: "#4c1d95",
      ctaDark: "#2d0f5e",
      ctaGlow: "rgba(76, 29, 149, 0.36)",
      accent: "#7c3aed",
      soft: "#ede9fe",
      badgeDot: "#7c3aed",
      palette: {
        highlight: "#efe0ff",
        mid: "#8245f8",
        deep: "#4214a4",
        rim: "#d8b4fe",
        glow: "rgba(232, 208, 255, 0.74)",
        propLight: "#c39bff",
        propMid: "#6529dc",
        propDark: "#311075"
      },
      tagline: "Screen Vision & UI Tutor",
      description:
        "Captures your active Windows display via vision_tools and explains code bugs, UI layouts, diagrams, or lecture slides instantly using Gemini vision."
    },
    {
      id: "translator",
      index: 4,
      label: "Translator",
      dockLabel: "translator",
      shortTitle: "Translator",
      bg: "#f48a9b",
      cta: "#be123c",
      ctaDark: "#7f0b27",
      ctaGlow: "rgba(190, 18, 60, 0.36)",
      accent: "#e11d48",
      soft: "#ffe4e6",
      badgeDot: "#e11d48",
      palette: {
        highlight: "#ffd6dd",
        mid: "#f3274d",
        deep: "#9c092d",
        rim: "#fda4af",
        glow: "rgba(255, 202, 212, 0.76)",
        propLight: "#ff889d",
        propMid: "#d9163c",
        propDark: "#7b0722"
      },
      tagline: "Roman Urdu ↔ English Live",
      description:
        "Auto-detects spoken Urdu, Roman Urdu, English, Hindi & Arabic via faster-whisper and replies natively in expressive edge-tts neural voices."
    },
    {
      id: "analyst",
      index: 5,
      label: "Analyst",
      dockLabel: "analyst",
      shortTitle: "Analyst",
      bg: "#5dd6b8",
      cta: "#0f766e",
      ctaDark: "#084c47",
      ctaGlow: "rgba(15, 118, 110, 0.36)",
      accent: "#0d9488",
      soft: "#ccfbf1",
      badgeDot: "#0d9488",
      palette: {
        highlight: "#cbfff2",
        mid: "#0bb5a0",
        deep: "#06625c",
        rim: "#99f6e4",
        glow: "rgba(190, 255, 238, 0.74)",
        propLight: "#72f0dc",
        propMid: "#088f82",
        propDark: "#044a46"
      },
      tagline: "Past Papers & Diagnostics",
      description:
        "Monitors live CPU, RAM, disk, battery, and DNS/TCP latency while guiding FAST-NUCES past-paper exam prep, timers, and Pomodoro sessions."
    }
  ];

  const MAX_CLONES = 5;

  function clamp(v, min, max) {
    return Math.max(min, Math.min(max, v));
  }

  function hexToRgb(hex) {
    const clean = hex.replace("#", "");
    const num = parseInt(clean, 16);
    return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
  }

  function rgbaStr(rgb, a) {
    return `rgba(${Math.round(rgb[0])},${Math.round(rgb[1])},${Math.round(rgb[2])},${a})`;
  }

  function lerpColor(a, b, t) {
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  }

  // Build parsed RGB palette once
  const ROLE_RGB = ROLES.map((r) => ({
    hi: hexToRgb(r.palette.highlight),
    mid: hexToRgb(r.palette.mid),
    deep: hexToRgb(r.palette.deep),
    rim: hexToRgb(r.palette.rim),
    pHi: hexToRgb(r.palette.propLight),
    pMid: hexToRgb(r.palette.propMid),
    pDark: hexToRgb(r.palette.propDark)
  }));

  /* ------------------------------------------------------------------------
     Studio-Shaded 3D Glossy Jelly Primitives
     ------------------------------------------------------------------------ */

  function drawShadow(ctx, x, y, rx, ry, alpha) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(1, ry / Math.max(1, rx));
    const g = ctx.createRadialGradient(0, 0, rx * 0.1, 0, 0, rx);
    g.addColorStop(0, `rgba(10, 22, 42, ${alpha})`);
    g.addColorStop(0.55, `rgba(10, 22, 42, ${alpha * 0.42})`);
    g.addColorStop(1, "rgba(10, 22, 42, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawJellySphere(ctx, x, y, r, pal, alpha, isSelected) {
    ctx.save();
    ctx.globalAlpha = alpha;

    // 1. Subtle ambient glow halo around jelly
    const halo = ctx.createRadialGradient(x, y, r * 0.55, x, y, r * 1.24);
    halo.addColorStop(0, rgbaStr(pal.rim, 0.28));
    halo.addColorStop(1, rgbaStr(pal.rim, 0));
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(x, y, r * 1.24, 0, Math.PI * 2);
    ctx.fill();

    // 2. Main translucent gummy sphere body with multi-stop refraction gradient
    const g = ctx.createRadialGradient(x - r * 0.26, y - r * 0.30, r * 0.08, x + r * 0.08, y + r * 0.12, r * 1.06);
    g.addColorStop(0, rgbaStr(pal.hi, 0.96));
    g.addColorStop(0.28, rgbaStr(pal.mid, 0.88));
    g.addColorStop(0.76, rgbaStr(pal.deep, 0.92));
    g.addColorStop(1, rgbaStr(pal.rim, 0.86));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();

    // 3. Inner bright translucent glass-core cushion (gives see-through candy depth)
    const core = ctx.createRadialGradient(x + r * 0.08, y + r * 0.24, r * 0.02, x + r * 0.08, y + r * 0.18, r * 0.68);
    core.addColorStop(0, rgbaStr(pal.hi, 0.42));
    core.addColorStop(0.65, rgbaStr(pal.rim, 0.12));
    core.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = core;
    ctx.beginPath();
    ctx.arc(x, y, r * 0.96, 0, Math.PI * 2);
    ctx.fill();

    // 4. Lower-right subsurface bounce arc
    ctx.save();
    ctx.beginPath();
    ctx.arc(x, y, r * 0.95, 0, Math.PI * 2);
    ctx.clip();
    ctx.strokeStyle = rgbaStr(pal.rim, 0.58);
    ctx.lineWidth = r * 0.12;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.arc(x, y, r * 0.84, Math.PI * 0.14, Math.PI * 0.42);
    ctx.stroke();

    // Deep bottom inner shadow crescent for roundness
    const bShade = ctx.createLinearGradient(x, y - r * 0.1, x, y + r);
    bShade.addColorStop(0, "rgba(0,0,0,0)");
    bShade.addColorStop(1, rgbaStr(pal.deep, 0.38));
    ctx.fillStyle = bShade;
    ctx.fillRect(x - r, y - r * 0.1, r * 2, r * 1.15);
    ctx.restore();

    // 5. Crisp glassy Fresnel rim outline
    ctx.strokeStyle = isSelected ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.52)";
    ctx.lineWidth = isSelected ? Math.max(3, r * 0.065) : Math.max(1.8, r * 0.032);
    ctx.beginPath();
    ctx.arc(x, y, r * 0.985, 0, Math.PI * 2);
    ctx.stroke();

    // 6. Signature Olirm upper-left glossy curved specular ribbon
    ctx.save();
    ctx.translate(x - r * 0.42, y - r * 0.44);
    ctx.rotate(-0.62);
    const sp = ctx.createLinearGradient(0, -r * 0.16, 0, r * 0.18);
    sp.addColorStop(0, "rgba(255,255,255,0.92)");
    sp.addColorStop(1, "rgba(255,255,255,0.18)");
    ctx.fillStyle = sp;
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.24, r * 0.105, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Secondary tiny sparkle dot
    ctx.fillStyle = "rgba(255,255,255,0.88)";
    ctx.beginPath();
    ctx.arc(x - r * 0.62, y - r * 0.16, r * 0.055, 0, Math.PI * 2);
    ctx.fill();

    // Right edge fill reflection
    ctx.fillStyle = "rgba(255,255,255,0.34)";
    ctx.beginPath();
    ctx.ellipse(x + r * 0.56, y - r * 0.34, r * 0.085, r * 0.15, -0.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  function drawGlossCapsule(ctx, x1, y1, x2, y2, thickness, pal) {
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // Outer deep edge
    ctx.strokeStyle = rgbaStr(pal.pDark, 0.88);
    ctx.lineWidth = thickness;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Main translucent jelly fill
    ctx.strokeStyle = rgbaStr(pal.pMid, 0.92);
    ctx.lineWidth = thickness * 0.86;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();

    // Upper inner bright tube
    const dx = x2 - x1;
    const dy = y2 - y1;
    const len = Math.max(1, Math.hypot(dx, dy));
    const nx = -dy / len;
    const ny = dx / len;
    const off = thickness * 0.16;
    const flip = ny < 0 ? 1 : -1;

    ctx.strokeStyle = rgbaStr(pal.pHi, 0.82);
    ctx.lineWidth = thickness * 0.32;
    ctx.beginPath();
    ctx.moveTo(x1 + nx * off * flip, y1 + ny * off * flip);
    ctx.lineTo(x2 + nx * off * flip, y2 + ny * off * flip);
    ctx.stroke();

    // Crisp white specular streak
    ctx.strokeStyle = "rgba(255,255,255,0.72)";
    ctx.lineWidth = Math.max(1.5, thickness * 0.14);
    ctx.beginPath();
    ctx.moveTo(x1 + nx * off * 1.15 * flip, y1 + ny * off * 1.15 * flip);
    ctx.lineTo(x2 + nx * off * 1.15 * flip, y2 + ny * off * 1.15 * flip);
    ctx.stroke();

    ctx.restore();
  }

  function drawGlossRoundRect(ctx, x, y, w, h, rad, pal) {
    const r = Math.min(rad, w / 2, h / 2);
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();

    const g = ctx.createLinearGradient(x, y, x + w, y + h);
    g.addColorStop(0, rgbaStr(pal.pHi, 0.95));
    g.addColorStop(0.35, rgbaStr(pal.pMid, 0.92));
    g.addColorStop(1, rgbaStr(pal.pDark, 0.94));
    ctx.fillStyle = g;
    ctx.fill();

    ctx.strokeStyle = "rgba(255,255,255,0.55)";
    ctx.lineWidth = Math.max(1.5, Math.min(w, h) * 0.06);
    ctx.stroke();

    // Top specular highlight pill
    ctx.fillStyle = "rgba(255,255,255,0.68)";
    ctx.beginPath();
    ctx.ellipse(x + w * 0.36, y + h * 0.2, Math.max(2, w * 0.22), Math.max(1.5, h * 0.075), -0.15, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  /* ------------------------------------------------------------------------
     Expressive Glossy Jet-Black Eyes with Double Catchlights
     ------------------------------------------------------------------------ */

  function drawHeartShape(ctx, s, fill) {
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.moveTo(0, s * 0.38);
    ctx.bezierCurveTo(-s * 0.95, -s * 0.25, -s * 0.55, -s * 0.98, 0, -s * 0.32);
    ctx.bezierCurveTo(s * 0.55, -s * 0.98, s * 0.95, -s * 0.25, 0, s * 0.38);
    ctx.closePath();
    ctx.fill();
  }

  function drawSparkStar(ctx, s, fill) {
    ctx.fillStyle = fill;
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const rad = i % 2 === 0 ? s : s * 0.34;
      const a = (Math.PI / 4) * i - Math.PI / 2;
      if (i === 0) ctx.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
      else ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
    }
    ctx.closePath();
    ctx.fill();
  }

  function drawCheeks(ctx, r, lookY, alpha) {
    const cy = r * 0.18 + lookY * r * 0.08;
    for (const side of [-1, 1]) {
      ctx.save();
      ctx.fillStyle = "rgba(255, 110, 155, " + alpha.toFixed(2) + ")";
      ctx.beginPath();
      ctx.ellipse(side * r * 0.44, cy, r * 0.15, r * 0.085, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  function drawEyes(ctx, r, lookX, lookY, blink, widen, emotion, t) {
    const sep = r * 0.30;
    const ey = -r * 0.06 + lookY * r * 0.14;
    const exBase = lookX * r * 0.18;
    const rx = r * 0.125 * (1 + widen * 0.10);
    const ryOpen = r * 0.185 * (1 + widen * 0.16);
    const ry = Math.max(r * 0.025, ryOpen * (1 - blink * 0.92));
    const time = t || 0;

    if (emotion === "happy") {
      drawCheeks(ctx, r, lookY, 0.56);
      ctx.save();
      ctx.strokeStyle = "#06080d";
      ctx.lineWidth = Math.max(2.6, r * 0.085);
      ctx.lineCap = "round";
      for (const side of [-1, 1]) {
        ctx.beginPath();
        ctx.arc(exBase + side * sep, ey + r * 0.05, r * 0.14, Math.PI * 1.12, Math.PI * 1.88);
        ctx.stroke();
      }
      ctx.lineWidth = Math.max(2.2, r * 0.062);
      ctx.beginPath();
      ctx.arc(exBase * 0.7, ey + r * 0.24, r * 0.16, Math.PI * 0.14, Math.PI * 0.86);
      ctx.stroke();
      ctx.restore();
      return;
    }
    if (emotion === "love") {
      drawCheeks(ctx, r, lookY, 0.68);
      const beat = 1 + Math.sin(time * 16) * 0.13;
      for (const side of [-1, 1]) {
        ctx.save();
        ctx.translate(exBase + side * sep, ey + r * 0.02);
        ctx.scale(beat, beat);
        drawHeartShape(ctx, r * 0.21, "#ff2e7a");
        ctx.translate(-r * 0.05, -r * 0.05);
        drawHeartShape(ctx, r * 0.075, "rgba(255,255,255,0.78)");
        ctx.restore();
      }
      ctx.save();
      ctx.strokeStyle = "#06080d";
      ctx.lineWidth = Math.max(2.2, r * 0.058);
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.arc(exBase * 0.7, ey + r * 0.25, r * 0.14, Math.PI * 0.15, Math.PI * 0.85);
      ctx.stroke();
      ctx.restore();
      return;
    }
    if (emotion === "wink") {
      drawCheeks(ctx, r, lookY, 0.44);
      ctx.save();
      ctx.translate(exBase - sep, ey);
      ctx.fillStyle = "#06080d";
      ctx.beginPath(); ctx.ellipse(0, 0, rx * 1.12, r * 0.20, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.ellipse(-rx * 0.28, -r * 0.07, rx * 0.36, r * 0.055, -0.35, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.save();
      ctx.strokeStyle = "#06080d";
      ctx.lineWidth = Math.max(2.6, r * 0.082);
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(exBase + sep - r * 0.12, ey - r * 0.08);
      ctx.lineTo(exBase + sep + r * 0.12, ey + r * 0.01);
      ctx.lineTo(exBase + sep - r * 0.12, ey + r * 0.10);
      ctx.stroke();
      ctx.lineWidth = Math.max(2.2, r * 0.058);
      ctx.beginPath();
      ctx.moveTo(exBase * 0.7 - r * 0.10, ey + r * 0.32);
      ctx.quadraticCurveTo(exBase * 0.7 + r * 0.06, ey + r * 0.39, exBase * 0.7 + r * 0.19, ey + r * 0.25);
      ctx.stroke();
      ctx.restore();
      return;
    }
    if (emotion === "surprised") {
      for (const side of [-1, 1]) {
        ctx.save();
        ctx.translate(exBase + side * sep, ey - r * 0.02);
        ctx.fillStyle = "#06080d";
        ctx.beginPath(); ctx.ellipse(0, 0, rx * 1.24, r * 0.24, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.beginPath(); ctx.arc(-rx * 0.30, -r * 0.09, rx * 0.38, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "rgba(255,255,255,0.82)";
        ctx.beginPath(); ctx.arc(rx * 0.28, r * 0.09, rx * 0.17, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      ctx.save();
      ctx.fillStyle = "#06080d";
      ctx.beginPath(); ctx.ellipse(exBase * 0.6, ey + r * 0.34, r * 0.095, r * 0.12, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "rgba(255,140,170,0.82)";
      ctx.beginPath(); ctx.ellipse(exBase * 0.6, ey + r * 0.38, r * 0.055, r * 0.045, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      return;
    }
    if (emotion === "excited") {
      drawCheeks(ctx, r, lookY, 0.58);
      for (const side of [-1, 1]) {
        ctx.save();
        ctx.translate(exBase + side * sep, ey);
        ctx.fillStyle = "#06080d";
        ctx.beginPath(); ctx.ellipse(0, 0, rx * 1.18, r * 0.21, 0, 0, Math.PI * 2); ctx.fill();
        ctx.rotate(time * 2.6 * side);
        drawSparkStar(ctx, r * 0.135, "#ffe45e");
        ctx.restore();
      }
      ctx.save();
      ctx.fillStyle = "#06080d";
      ctx.beginPath(); ctx.arc(exBase * 0.7, ey + r * 0.24, r * 0.16, 0, Math.PI, false); ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#ff7aa2";
      ctx.beginPath(); ctx.ellipse(exBase * 0.7, ey + r * 0.34, r * 0.09, r * 0.05, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      return;
    }
    if (emotion === "shy") {
      drawCheeks(ctx, r, lookY, 0.80);
      ctx.save();
      ctx.strokeStyle = "#06080d";
      ctx.lineWidth = Math.max(2.4, r * 0.072);
      ctx.lineCap = "round";
      for (const side of [-1, 1]) {
        ctx.beginPath();
        ctx.arc(exBase + side * sep, ey + r * 0.01, r * 0.11, Math.PI * 0.18, Math.PI * 0.82);
        ctx.stroke();
      }
      ctx.lineWidth = Math.max(2, r * 0.052);
      ctx.beginPath();
      ctx.moveTo(exBase * 0.6 - r * 0.11, ey + r * 0.29);
      ctx.quadraticCurveTo(exBase * 0.6 - r * 0.05, ey + r * 0.36, exBase * 0.6, ey + r * 0.29);
      ctx.quadraticCurveTo(exBase * 0.6 + r * 0.05, ey + r * 0.36, exBase * 0.6 + r * 0.11, ey + r * 0.29);
      ctx.stroke();
      ctx.restore();
      return;
    }
    if (emotion === "dizzy") {
      drawCheeks(ctx, r, lookY, 0.42);
      ctx.save();
      ctx.strokeStyle = "#06080d";
      ctx.lineWidth = Math.max(2.2, r * 0.062);
      ctx.lineCap = "round";
      for (const side of [-1, 1]) {
        ctx.save();
        ctx.translate(exBase + side * sep, ey);
        ctx.rotate(time * 9 * side);
        ctx.beginPath();
        for (let a = 0; a < Math.PI * 3.8; a += 0.28) {
          const sr = (a / (Math.PI * 3.8)) * r * 0.16;
          const px = Math.cos(a) * sr;
          const py = Math.sin(a) * sr;
          if (a === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();
        ctx.restore();
      }
      ctx.beginPath();
      ctx.moveTo(exBase * 0.6 - r * 0.16, ey + r * 0.31);
      ctx.bezierCurveTo(exBase * 0.6 - r * 0.06, ey + r * 0.22, exBase * 0.6 + r * 0.06, ey + r * 0.40, exBase * 0.6 + r * 0.16, ey + r * 0.31);
      ctx.stroke();
      ctx.restore();
      return;
    }

    for (const side of [-1, 1]) {
      const cx = exBase + side * sep;
      ctx.save();
      ctx.translate(cx, ey);

      // Soft dark rim depression in jelly around eye
      ctx.fillStyle = "rgba(0, 0, 0, 0.14)";
      ctx.beginPath();
      ctx.ellipse(0, ry * 0.08, rx * 1.18, ry * 1.14, 0, 0, Math.PI * 2);
      ctx.fill();

      // Glossy jet-black eye capsule
      const eg = ctx.createRadialGradient(-rx * 0.25, -ry * 0.28, rx * 0.08, 0, 0, Math.max(rx, ry));
      eg.addColorStop(0, "#242c3d");
      eg.addColorStop(0.55, "#07090e");
      eg.addColorStop(1, "#020305");
      ctx.fillStyle = eg;
      ctx.beginPath();
      ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
      ctx.fill();

      if (blink < 0.72) {
        // Primary studio catchlight (upper-left)
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.ellipse(-rx * 0.30, -ry * 0.34, rx * 0.34, Math.max(1.2, ry * 0.26), -0.35, 0, Math.PI * 2);
        ctx.fill();

        // Secondary bottom-right bounce dot
        ctx.fillStyle = "rgba(255,255,255,0.72)";
        ctx.beginPath();
        ctx.arc(rx * 0.30, ry * 0.34, Math.max(0.8, rx * 0.14), 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  /* ------------------------------------------------------------------------
     6 Bespoke 3D Role Mascot Renderers
     ------------------------------------------------------------------------ */

  function drawSupportMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // Overhead curved headphone headband (behind earcups)
    ctx.save();
    ctx.lineCap = "round";
    ctx.strokeStyle = rgbaStr(pal.pDark, 0.9);
    ctx.lineWidth = r * 0.28;
    ctx.beginPath();
    ctx.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.04, Math.PI * 1.96);
    ctx.stroke();

    ctx.strokeStyle = rgbaStr(pal.pMid, 0.92);
    ctx.lineWidth = r * 0.22;
    ctx.beginPath();
    ctx.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.05, Math.PI * 1.95);
    ctx.stroke();

    // Gloss highlight arc along top of headband
    ctx.strokeStyle = "rgba(255,255,255,0.78)";
    ctx.lineWidth = Math.max(2, r * 0.06);
    ctx.beginPath();
    ctx.arc(0, -r * 0.055, r * 1.21, Math.PI * 1.22, Math.PI * 1.72);
    ctx.stroke();
    ctx.restore();

    // Main translucent jelly sphere
    drawJellySphere(ctx, 0, 0, r, pal, 0.92, isSelected);
    drawEyes(ctx, r, lookX, lookY, blink, widen, emotion, t);

    // Left & Right 3D glossy headphone earcups
    drawGlossRoundRect(ctx, -r * 1.32, -r * 0.34, r * 0.42, r * 0.72, r * 0.21, pal);
    drawGlossRoundRect(ctx, r * 0.90, -r * 0.34, r * 0.42, r * 0.72, r * 0.21, pal);

    // Curved boom microphone arm extending from right earcup to lower front
    ctx.save();
    ctx.lineCap = "round";
    ctx.strokeStyle = rgbaStr(pal.pDark, 0.88);
    ctx.lineWidth = r * 0.14;
    ctx.beginPath();
    ctx.moveTo(r * 1.06, r * 0.24);
    ctx.quadraticCurveTo(r * 0.96, r * 0.68, r * 0.32, r * 0.62);
    ctx.stroke();

    ctx.strokeStyle = rgbaStr(pal.pHi, 0.88);
    ctx.lineWidth = r * 0.085;
    ctx.beginPath();
    ctx.moveTo(r * 1.06, r * 0.22);
    ctx.quadraticCurveTo(r * 0.96, r * 0.65, r * 0.32, r * 0.59);
    ctx.stroke();
    ctx.restore();

    // Glowing mic tip capsule
    drawJellySphere(ctx, r * 0.26, r * 0.60, r * 0.145, pal, 0.96, false);
  }

  function drawResearcherMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // Handle extending bottom-right behind lens ring
    ctx.save();
    ctx.rotate(-0.56);
    drawGlossCapsule(ctx, 0, r * 1.02, 0, r * 1.88, r * 0.34, pal);
    ctx.restore();

    // Glowing honey-amber jelly body
    drawJellySphere(ctx, 0, 0, r * 0.95, pal, 0.86, isSelected);
    drawEyes(ctx, r * 0.94, lookX, lookY, blink, widen, emotion, t);

    // Thick translucent magnifying glass ring wrapping body
    ctx.save();
    const ringR = r * 1.08;
    ctx.strokeStyle = rgbaStr(pal.pDark, 0.88);
    ctx.lineWidth = r * 0.26;
    ctx.beginPath();
    ctx.arc(0, 0, ringR, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = rgbaStr(pal.pMid, 0.88);
    ctx.lineWidth = r * 0.19;
    ctx.beginPath();
    ctx.arc(0, 0, ringR, 0, Math.PI * 2);
    ctx.stroke();

    // Rim specular crescent highlights
    ctx.lineCap = "round";
    ctx.strokeStyle = "rgba(255,255,255,0.84)";
    ctx.lineWidth = Math.max(2, r * 0.055);
    ctx.beginPath();
    ctx.arc(0, 0, ringR * 1.015, Math.PI * 1.08, Math.PI * 1.52);
    ctx.stroke();

    ctx.strokeStyle = rgbaStr(pal.hi, 0.72);
    ctx.lineWidth = Math.max(1.6, r * 0.045);
    ctx.beginPath();
    ctx.arc(0, 0, ringR * 0.99, Math.PI * 0.18, Math.PI * 0.42);
    ctx.stroke();
    ctx.restore();

    // Orbiting glossy amber jelly droplets
    const d1x = Math.cos(t * 1.4) * r * 1.38;
    const d1y = -r * 0.86 + Math.sin(t * 2.1) * r * 0.12;
    drawJellySphere(ctx, d1x, d1y, r * 0.11, pal, 0.92, false);
    drawJellySphere(ctx, -r * 1.24, r * 0.68 + Math.sin(t * 1.8) * r * 0.1, r * 0.085, pal, 0.88, false);
  }

  function drawCoderMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // Chunky glossy translucent < > brackets flanking the body
    const bob = Math.sin(t * 2.2) * r * 0.04;

    // Left "<"
    drawGlossCapsule(ctx, -r * 0.92, -r * 0.56 + bob, -r * 1.44, 0 + bob, r * 0.25, pal);
    drawGlossCapsule(ctx, -r * 1.44, 0 + bob, -r * 0.92, r * 0.56 + bob, r * 0.25, pal);

    // Right ">"
    drawGlossCapsule(ctx, r * 0.92, -r * 0.56 - bob, r * 1.44, 0 - bob, r * 0.25, pal);
    drawGlossCapsule(ctx, r * 1.44, 0 - bob, r * 0.92, r * 0.56 - bob, r * 0.25, pal);

    // Top tiny slash "/" accent
    drawGlossCapsule(ctx, r * 0.16, -r * 1.28 + bob * 0.6, -r * 0.10, -r * 0.96 + bob * 0.6, r * 0.15, pal);

    // Main emerald-lime jelly sphere
    drawJellySphere(ctx, 0, 0, r * 0.96, pal, 0.92, isSelected);
    drawEyes(ctx, r * 0.96, lookX, lookY, blink, widen, emotion, t);
  }

  function drawDesignerMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // Floating glossy stylus/pen on right side
    ctx.save();
    ctx.translate(r * 1.16, -r * 0.06 + Math.sin(t * 2.4) * r * 0.06);
    ctx.rotate(0.55);
    drawGlossCapsule(ctx, 0, -r * 0.66, 0, r * 0.50, r * 0.24, pal);
    // Stylus tip
    ctx.fillStyle = rgbaStr(pal.hi, 0.95);
    ctx.beginPath();
    ctx.moveTo(-r * 0.11, r * 0.52);
    ctx.lineTo(r * 0.11, r * 0.52);
    ctx.lineTo(0, r * 0.80);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    // Main violet jelly sphere
    drawJellySphere(ctx, 0, 0, r * 0.96, pal, 0.92, isSelected);

    // Playful glossy beret cap tilted on top-left
    ctx.save();
    ctx.translate(-r * 0.12, -r * 0.82);
    ctx.rotate(-0.18);
    ctx.fillStyle = rgbaStr(pal.pDark, 0.86);
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 0.68, r * 0.24, 0, 0, Math.PI * 2);
    ctx.fill();
    const cg = ctx.createRadialGradient(-r * 0.18, -r * 0.08, r * 0.04, 0, 0, r * 0.68);
    cg.addColorStop(0, rgbaStr(pal.hi, 0.96));
    cg.addColorStop(0.45, rgbaStr(pal.pMid, 0.94));
    cg.addColorStop(1, rgbaStr(pal.pDark, 0.94));
    ctx.fillStyle = cg;
    ctx.beginPath();
    ctx.ellipse(0, -r * 0.04, r * 0.66, r * 0.21, 0, 0, Math.PI * 2);
    ctx.fill();
    drawJellySphere(ctx, 0, -r * 0.24, r * 0.10, pal, 0.96, false);
    ctx.restore();

    drawEyes(ctx, r * 0.94, lookX, lookY, blink, widen, emotion, t);

    // Sleek translucent 3D studio glasses frame around eyes
    ctx.save();
    const gy = -r * 0.06 + lookY * r * 0.12;
    ctx.strokeStyle = "rgba(255,255,255,0.62)";
    ctx.lineWidth = Math.max(2, r * 0.055);
    ctx.fillStyle = "rgba(255,255,255,0.12)";
    for (const side of [-1, 1]) {
      ctx.beginPath();
      ctx.roundRect
        ? ctx.roundRect(lookX * r * 0.16 + side * r * 0.30 - r * 0.24, gy - r * 0.22, r * 0.48, r * 0.42, r * 0.14)
        : ctx.rect(lookX * r * 0.16 + side * r * 0.30 - r * 0.24, gy - r * 0.22, r * 0.48, r * 0.42);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawTranslatorMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // Megaphone grip handle below
    ctx.save();
    drawGlossCapsule(ctx, r * 0.32, r * 0.36, r * 0.14, r * 1.18, r * 0.25, pal);
    ctx.restore();

    // Animated soundwave arcs radiating right
    const pulse = (t * 1.5) % 1;
    ctx.save();
    ctx.lineCap = "round";
    for (let i = 0; i < 2; i++) {
      const p = (pulse + i * 0.5) % 1;
      ctx.strokeStyle = rgbaStr(pal.hi, (1 - p) * 0.72);
      ctx.lineWidth = Math.max(2.2, r * 0.065);
      ctx.beginPath();
      ctx.arc(r * 1.32, -r * 0.28, r * (0.28 + p * 0.58), -0.78, 0.58);
      ctx.stroke();
    }
    ctx.restore();

    // Flared glossy 3D megaphone cone projecting up-right
    ctx.save();
    ctx.rotate(-0.24);
    ctx.beginPath();
    ctx.moveTo(r * 0.10, -r * 0.36);
    ctx.lineTo(r * 1.24, -r * 0.76);
    ctx.quadraticCurveTo(r * 1.48, -r * 0.02, r * 1.24, r * 0.70);
    ctx.lineTo(r * 0.10, r * 0.34);
    ctx.closePath();

    const mg = ctx.createLinearGradient(r * 0.15, -r * 0.7, r * 0.45, r * 0.7);
    mg.addColorStop(0, rgbaStr(pal.hi, 0.96));
    mg.addColorStop(0.32, rgbaStr(pal.mid, 0.92));
    mg.addColorStop(0.82, rgbaStr(pal.deep, 0.94));
    mg.addColorStop(1, rgbaStr(pal.rim, 0.9));
    ctx.fillStyle = mg;
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.58)";
    ctx.lineWidth = Math.max(2, r * 0.036);
    ctx.stroke();

    // Mouth oval opening
    const og = ctx.createRadialGradient(r * 1.22, -r * 0.08, r * 0.06, r * 1.24, -r * 0.03, r * 0.74);
    og.addColorStop(0, rgbaStr(pal.pDark, 0.96));
    og.addColorStop(0.75, rgbaStr(pal.mid, 0.92));
    og.addColorStop(1, rgbaStr(pal.hi, 0.95));
    ctx.fillStyle = og;
    ctx.beginPath();
    ctx.ellipse(r * 1.24, -r * 0.03, r * 0.24, r * 0.73, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.75)";
    ctx.lineWidth = Math.max(2, r * 0.05);
    ctx.stroke();

    // Gloss streak along top of megaphone cone
    ctx.strokeStyle = "rgba(255,255,255,0.76)";
    ctx.lineWidth = Math.max(2.5, r * 0.09);
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(r * 0.34, -r * 0.32);
    ctx.lineTo(r * 1.00, -r * 0.56);
    ctx.stroke();
    ctx.restore();

    // Main glossy ruby-red jelly body
    drawJellySphere(ctx, -r * 0.08, r * 0.04, r * 0.94, pal, 0.94, isSelected);
    ctx.save();
    ctx.translate(-r * 0.08, r * 0.04);
    drawEyes(ctx, r * 0.92, lookX, lookY, blink, widen, emotion, t);
    ctx.restore();
  }

  function drawAnalystMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    // 3 bobbing glossy 3D rounded chart bars around mascot
    const h1 = r * (0.58 + 0.14 * Math.sin(t * 2.2));
    const h2 = r * (0.86 + 0.14 * Math.sin(t * 2.6 + 1.1));
    const h3 = r * (1.16 + 0.14 * Math.sin(t * 2.0 + 2.2));

    drawGlossRoundRect(ctx, -r * 1.36, r * 0.54 - h1, r * 0.34, h1, r * 0.17, pal);
    drawGlossRoundRect(ctx, r * 0.94, r * 0.54 - h2, r * 0.34, h2, r * 0.17, pal);
    drawGlossRoundRect(ctx, r * 1.36, r * 0.54 - h3, r * 0.34, h3, r * 0.17, pal);

    // Main mint-teal translucent jelly body
    drawJellySphere(ctx, 0, 0, r * 0.96, pal, 0.92, isSelected);
    drawEyes(ctx, r * 0.95, lookX, lookY, blink, widen, emotion, t);
  }

  function drawMascotByRole(ctx, roleIdx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion) {
    if (roleIdx === 0) drawSupportMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
    else if (roleIdx === 1) drawResearcherMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
    else if (roleIdx === 2) drawCoderMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
    else if (roleIdx === 3) drawDesignerMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
    else if (roleIdx === 4) drawTranslatorMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
    else drawAnalystMascot(ctx, r, pal, t, lookX, lookY, blink, widen, isSelected, emotion);
  }

  /* ------------------------------------------------------------------------
     Mathematical Metaball Tangential Tendril Bridge (Pull-to-Split & Merge)
     ------------------------------------------------------------------------ */

  function drawMetaballBridge(ctx, x1, y1, r1, x2, y2, r2, pal, stretchRatio) {
    const dx = x2 - x1;
    const dy = y2 - y1;
    const dist = Math.hypot(dx, dy);
    if (dist < 4) return;

    const ux = dx / dist;
    const uy = dy / dist;
    const nx = -uy;
    const ny = ux;

    const pinch = clamp(1 - stretchRatio * 0.62, 0.18, 0.85);
    const w1 = r1 * 0.54 * pinch;
    const w2 = r2 * 0.68 * pinch;
    const waistW = Math.min(w1, w2) * clamp(0.68 - stretchRatio * 0.44, 0.14, 0.64);

    const a1x = x1 + ux * r1 * 0.45;
    const a1y = y1 + uy * r1 * 0.45;
    const a2x = x2 - ux * r2 * 0.35;
    const a2y = y2 - uy * r2 * 0.35;
    const midX = (a1x + a2x) * 0.5;
    const midY = (a1y + a2y) * 0.5;

    ctx.save();
    ctx.beginPath();
    ctx.moveTo(a1x + nx * w1, a1y + ny * w1);
    ctx.quadraticCurveTo(midX + nx * waistW, midY + ny * waistW, a2x + nx * w2, a2y + ny * w2);
    ctx.lineTo(a2x - nx * w2, a2y - ny * w2);
    ctx.quadraticCurveTo(midX - nx * waistW, midY - ny * waistW, a1x - nx * w1, a1y - ny * w1);
    ctx.closePath();

    const g = ctx.createLinearGradient(a1x, a1y, a2x, a2y);
    g.addColorStop(0, rgbaStr(pal.mid, 0.88));
    g.addColorStop(0.5, rgbaStr(pal.hi, 0.82));
    g.addColorStop(1, rgbaStr(pal.mid, 0.90));
    ctx.fillStyle = g;
    ctx.fill();

    // Glossy specular filament along stretched upper edge
    ctx.strokeStyle = "rgba(255,255,255,0.72)";
    ctx.lineWidth = Math.max(2, waistW * 0.32);
    ctx.lineCap = "round";
    ctx.beginPath();
    const flip = ny < 0 ? 1 : -1;
    ctx.moveTo(a1x + nx * w1 * 0.6 * flip, a1y + ny * w1 * 0.6 * flip);
    ctx.quadraticCurveTo(
      midX + nx * waistW * 0.5 * flip,
      midY + ny * waistW * 0.5 * flip,
      a2x + nx * w2 * 0.6 * flip,
      a2y + ny * w2 * 0.6 * flip
    );
    ctx.stroke();
    ctx.restore();
  }

  /* ------------------------------------------------------------------------
     Engine Controller (Exact API Match with ui.js)
     ------------------------------------------------------------------------ */

  function createEngine(canvas, badgesLayer, options) {
    const opts = options || {};
    const ctx = canvas.getContext("2d");
    let stateCb = typeof opts.onStateChange === "function" ? opts.onStateChange : function () {};

    let width = canvas.clientWidth || 1000;
    let height = canvas.clientHeight || 500;
    let dpr = Math.min(window.devicePixelRatio || 1, 2);

    function baseMainRadius() {
      return clamp(Math.min(width, height) * 0.205, 76, 134);
    }

    function baseCloneRadius() {
      return baseMainRadius() * 0.46;
    }

    function centerX() {
      return width * 0.5;
    }

    function centerY() {
      return height * 0.48;
    }

    const SPLIT_DIST_PX = 165;
    const MERGE_DIST_PX = 128;

    const state = {
      selectedIndex: 0,
      everSplit: false,
      isMergingHover: false,
      soundEnabled: true,
      agents: Array.from({ length: 6 }, (_, i) => {
        const p = ROLE_RGB[0];
        return {
          id: i,
          active: i === 0,
          roleIndex: i === 0 ? 0 : i % ROLES.length,
          x: width * 0.5,
          y: height * 0.48,
          homeX: width * 0.5,
          homeY: height * 0.48,
          vx: 0,
          vy: 0,
          relX: 0,
          relY: 0,
          scale: i === 0 ? 1 : 0,
          targetScale: 1,
          squishAmp: 0,
          squishPhase: i * 1.3,
          tilt: 0,
          emotion: "",
          emotionTimer: 0,
          emotionDur: 1.55,
          tapCount: 0,
          lastTap: 0,
          lastEmoIdx: -1,
          pal: {
            hi: p.hi.slice(),
            mid: p.mid.slice(),
            deep: p.deep.slice(),
            rim: p.rim.slice(),
            pHi: p.pHi.slice(),
            pMid: p.pMid.slice(),
            pDark: p.pDark.slice()
          }
        };
      })
    };

    const bud = {
      active: false,
      x: 0,
      y: 0,
      r: 36
    };

    const droplets = [];
    const emoParticles = [];
    const EMOTIONS = ["happy", "love", "wink", "surprised", "excited", "shy"];
    const ROLE_SFX = [
      { base: 523.25, wave: "sine",     part: "note" },    // 0 Support
      { base: 587.33, wave: "triangle", part: "sparkle" }, // 1 Researcher
      { base: 493.88, wave: "triangle", part: "star" },    // 2 Coder
      { base: 659.25, wave: "sine",     part: "sparkle" }, // 3 Designer
      { base: 554.37, wave: "triangle", part: "heart" },   // 4 Translator
      { base: 440.00, wave: "sine",     part: "bubble" }   // 5 Analyst
    ];

    const pointer = {
      x: width * 0.5,
      y: height * 0.48,
      downX: 0,
      downY: 0,
      down: false,
      dragMode: null,
      dragAgentIdx: -1,
      offX: 0,
      offY: 0
    };

    let audioCtx = null;
    function toneNote(freqStart, freqEnd, start, dur, wave, peak) {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = wave || "sine";
      osc.frequency.setValueAtTime(Math.max(80, freqStart), start);
      if (freqEnd && freqEnd !== freqStart) {
        osc.frequency.exponentialRampToValueAtTime(Math.max(80, freqEnd), start + dur);
      }
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.linearRampToValueAtTime(peak, start + 0.014);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + dur);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(start);
      osc.stop(start + dur + 0.025);
    }

    function playEmotionSound(roleIdx, emotion) {
      if (!state.soundEnabled) return;
      try {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        if (!audioCtx) audioCtx = new AC();
        if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
        const cfg = ROLE_SFX[roleIdx] || ROLE_SFX[0];
        const b = cfg.base;
        const w = cfg.wave;
        const t0 = audioCtx.currentTime + 0.005;
        if (emotion === "happy") {
          toneNote(b * 0.9, b * 1.15, t0, 0.11, w, 0.085);
          toneNote(b * 1.2, b * 1.5, t0 + 0.085, 0.13, w, 0.09);
          toneNote(b * 1.5, b * 1.85, t0 + 0.175, 0.18, "sine", 0.075);
        } else if (emotion === "love") {
          toneNote(b, b * 1.02, t0, 0.34, "sine", 0.065);
          toneNote(b * 1.25, b * 1.27, t0 + 0.04, 0.34, "sine", 0.06);
          toneNote(b * 1.5, b * 1.52, t0 + 0.08, 0.38, "sine", 0.055);
        } else if (emotion === "wink") {
          toneNote(b * 1.05, b * 1.48, t0, 0.08, w, 0.085);
          toneNote(b * 1.65, b * 1.72, t0 + 0.09, 0.19, "sine", 0.08);
        } else if (emotion === "surprised") {
          toneNote(b * 0.72, b * 1.85, t0, 0.18, "sine", 0.095);
          toneNote(b * 1.85, b * 1.45, t0 + 0.17, 0.12, "sine", 0.06);
        } else if (emotion === "excited") {
          [1, 1.25, 1.5, 2].forEach((m, idx) => {
            toneNote(b * m, b * m * 1.06, t0 + idx * 0.055, 0.14, w, 0.075);
          });
        } else if (emotion === "shy") {
          toneNote(b * 1.15, b * 0.92, t0, 0.14, "sine", 0.075);
          toneNote(b * 1.02, b * 1.22, t0 + 0.12, 0.2, "sine", 0.065);
        } else if (emotion === "dizzy") {
          const osc = audioCtx.createOscillator();
          const lfo = audioCtx.createOscillator();
          const lfoGain = audioCtx.createGain();
          const gain = audioCtx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(b * 1.1, t0);
          osc.frequency.exponentialRampToValueAtTime(b * 0.65, t0 + 0.42);
          lfo.frequency.setValueAtTime(14, t0);
          lfoGain.gain.setValueAtTime(52, t0);
          lfo.connect(lfoGain);
          lfoGain.connect(osc.frequency);
          gain.gain.setValueAtTime(0.0001, t0);
          gain.gain.linearRampToValueAtTime(0.08, t0 + 0.03);
          gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.44);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(t0); lfo.start(t0);
          osc.stop(t0 + 0.46); lfo.stop(t0 + 0.46);
        }
        if (roleIdx === 5) {
          toneNote(280, 740, t0 + 0.01, 0.095, "sine", 0.06);
        }
      } catch (_) {}
    }

    function spawnEmoParticles(agent, emotion) {
      const cfg = ROLE_SFX[agent.roleIndex] || ROLE_SFX[0];
      const kindsByEmo = {
        happy: ["sparkle", "note", cfg.part],
        love: ["heart", "heart", "sparkle"],
        wink: ["star", "sparkle", cfg.part],
        surprised: ["bang", "sparkle", "bubble"],
        excited: ["star", "sparkle", "heart"],
        shy: ["heart", "bubble", "sparkle"],
        dizzy: ["star", "bubble", "sparkle"]
      };
      const kinds = kindsByEmo[emotion] || ["sparkle", "star"];
      const count = emotion === "excited" || emotion === "love" ? 9 : 7;
      const baseR = agent.id === 0 ? baseMainRadius() : baseCloneRadius() * agent.scale;
      for (let i = 0; i < count; i++) {
        const ang = -Math.PI * 0.92 + (Math.PI * 0.84) * (i / Math.max(1, count - 1)) + (Math.random() - 0.5) * 0.35;
        const spd = 72 + Math.random() * 64;
        emoParticles.push({
          kind: kinds[i % kinds.length],
          x: agent.x + Math.cos(ang) * baseR * 0.65,
          y: agent.y + Math.sin(ang) * baseR * 0.52 - baseR * 0.25,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 35,
          size: (agent.id === 0 ? 10 : 7) + Math.random() * 6,
          life: 1,
          decay: 0.78 + Math.random() * 0.35,
          rot: (Math.random() - 0.5) * 0.8,
          sway: Math.random() * Math.PI * 2,
          pal: ROLE_RGB[agent.roleIndex]
        });
      }
      if (emoParticles.length > 48) emoParticles.splice(0, emoParticles.length - 48);
    }

    function triggerAgentReaction(idx) {
      const a = state.agents[idx];
      if (!a || !a.active) return;
      const nowMs = performance.now();
      if (nowMs - a.lastTap < 1800) a.tapCount += 1;
      else a.tapCount = 1;
      a.lastTap = nowMs;

      let emo;
      if (a.tapCount >= 4) {
        emo = "dizzy";
        a.tapCount = 0;
      } else {
        let ei = (a.lastEmoIdx + 1 + Math.floor(Math.random() * 2)) % EMOTIONS.length;
        if (ei === a.lastEmoIdx) ei = (ei + 1) % EMOTIONS.length;
        a.lastEmoIdx = ei;
        emo = EMOTIONS[ei];
      }
      a.emotion = emo;
      a.emotionDur = emo === "dizzy" ? 1.85 : 1.55;
      a.emotionTimer = a.emotionDur;
      a.squishAmp = 1.42;
      a.vy -= idx === 0 ? 220 : 180;
      canvas.dataset.lastEmotion = emo;
      canvas.dataset.reactCount = String((Number(canvas.dataset.reactCount || 0) + 1));
      spawnEmoParticles(a, emo);
      playEmotionSound(a.roleIndex, emo);
    }
    function playPop(freqStart, freqEnd, duration) {
      if (!state.soundEnabled) return;
      try {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        if (!audioCtx) audioCtx = new AC();
        if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
        const now = audioCtx.currentTime;
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(freqStart, now);
        osc.frequency.exponentialRampToValueAtTime(freqEnd, now + duration);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.linearRampToValueAtTime(0.08, now + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now);
        osc.stop(now + duration + 0.02);
      } catch (_) {}
    }

    function spawnBurst(x, y, roleIdx, count) {
      const p = ROLE_RGB[roleIdx];
      const n = count || 8;
      for (let i = 0; i < n; i++) {
        const ang = (Math.PI * 2 * i) / n + (Math.random() - 0.5) * 0.5;
        const spd = 120 + Math.random() * 190;
        droplets.push({
          x,
          y,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 60,
          r: 7 + Math.random() * 9,
          life: 1,
          pal: p
        });
      }
    }

    // Badge DOM pool synced beneath every mini clone
    const badgeEls = new Map();
    function syncBadges() {
      if (!badgesLayer) return;
      const cloneR = baseCloneRadius();
      for (let i = 1; i < 6; i++) {
        const a = state.agents[i];
        let el = badgeEls.get(i);
        if (!a.active) {
          if (el) {
            el.remove();
            badgeEls.delete(i);
          }
          continue;
        }
        const role = ROLES[a.roleIndex];
        if (!el) {
          el = document.createElement("button");
          el.type = "button";
          el.className = "clone-badge";
          el.dataset.agentIdx = String(i);
          const dot = document.createElement("span");
          dot.className = "clone-badge-dot";
          const label = document.createElement("span");
          label.className = "clone-badge-label";
          el.appendChild(dot);
          el.appendChild(label);
          el.addEventListener("click", (ev) => {
            ev.stopPropagation();
            state.selectedIndex = i;
            state.agents[i].squishAmp = 0.85;
            playPop(420, 580, 0.11);
            emitState();
          });
          badgesLayer.appendChild(el);
          badgeEls.set(i, el);
        }
        el.classList.toggle("is-selected", state.selectedIndex === i);
        el.querySelector(".clone-badge-dot").style.background = role.badgeDot;
        el.querySelector(".clone-badge-label").textContent = role.label;
        el.style.left = a.x.toFixed(1) + "px";
        el.style.top = (a.y + cloneR * 1.18 + 8).toFixed(1) + "px";
      }
    }

    function getPublicState() {
      const activeClones = [];
      for (let i = 1; i < 6; i++) {
        if (state.agents[i].active) {
          activeClones.push({
            index: i,
            role: ROLES[state.agents[i].roleIndex]
          });
        }
      }
      const selAgent = state.agents[state.selectedIndex] || state.agents[0];
      return {
        mainRole: ROLES[state.agents[0].roleIndex],
        selectedIndex: state.selectedIndex,
        selectedRole: ROLES[selAgent.roleIndex],
        clones: activeClones,
        cloneCount: activeClones.length,
        everSplit: state.everSplit,
        isMergingHover: state.isMergingHover,
        soundEnabled: state.soundEnabled
      };
    }

    function emitState() {
      syncBadges();
      stateCb(getPublicState());
    }

    function findFreeSlot() {
      for (let i = 1; i < 6; i++) {
        if (!state.agents[i].active) return i;
      }
      return -1;
    }

    function setAgentPaletteImmediate(a, roleIdx) {
      const p = ROLE_RGB[roleIdx];
      a.pal.hi = p.hi.slice();
      a.pal.mid = p.mid.slice();
      a.pal.deep = p.deep.slice();
      a.pal.rim = p.rim.slice();
      a.pal.pHi = p.pHi.slice();
      a.pal.pMid = p.pMid.slice();
      a.pal.pDark = p.pDark.slice();
    }

    function spawnClone(px, py, roleIdx) {
      const slot = findFreeSlot();
      if (slot < 0) return -1;
      const a = state.agents[slot];
      a.active = true;
      a.roleIndex = roleIdx;
      a.x = px;
      a.y = py;
      a.homeX = clamp(px, 84, width - 84);
      a.homeY = clamp(py, 76, height - 92);
      a.relX = a.homeX - centerX();
      a.relY = a.homeY - centerY();
      a.vx = (px - state.agents[0].x) * 1.4;
      a.vy = -80;
      a.scale = 0.25;
      a.targetScale = 1;
      a.squishAmp = 1.25;
      a.squishPhase = 0;
      setAgentPaletteImmediate(a, roleIdx);

      state.everSplit = true;
      state.selectedIndex = slot;
      state.agents[0].squishAmp = 1.2;
      spawnBurst((px + state.agents[0].x) * 0.5, (py + state.agents[0].y) * 0.5, roleIdx, 9);
      playPop(260, 620, 0.16);
      emitState();
      return slot;
    }

    function mergeClone(idx) {
      if (idx < 1 || idx >= 6 || !state.agents[idx].active) return false;
      const a = state.agents[idx];
      spawnBurst((a.x + state.agents[0].x) * 0.5, (a.y + state.agents[0].y) * 0.5, a.roleIndex, 9);
      a.active = false;
      state.agents[0].squishAmp = 1.35;
      state.isMergingHover = false;
      if (state.selectedIndex === idx) {
        let next = 0;
        for (let i = 1; i < 6; i++) {
          if (state.agents[i].active) {
            next = i;
            break;
          }
        }
        state.selectedIndex = next;
      }
      playPop(540, 210, 0.18);
      emitState();
      return true;
    }

    function mergeSelectedOrAll() {
      if (state.selectedIndex > 0 && state.agents[state.selectedIndex].active) {
        return mergeClone(state.selectedIndex);
      }
      let any = false;
      for (let i = 1; i < 6; i++) {
        if (state.agents[i].active) {
          spawnBurst(state.agents[i].x, state.agents[i].y, state.agents[i].roleIndex, 6);
          state.agents[i].active = false;
          any = true;
        }
      }
      if (any) {
        state.selectedIndex = 0;
        state.agents[0].squishAmp = 1.4;
        state.isMergingHover = false;
        playPop(520, 190, 0.2);
        emitState();
      }
      return any;
    }

    function setAgentRole(idx, roleIdOrIdx) {
      const a = state.agents[idx];
      if (!a || !a.active) return;
      const role =
        typeof roleIdOrIdx === "number"
          ? ROLES[(roleIdOrIdx + ROLES.length) % ROLES.length]
          : ROLES.find((r) => r.id === roleIdOrIdx);
      if (!role) return;
      a.roleIndex = role.index;
      a.squishAmp = 1.15;
      if (idx === 0) spawnBurst(a.x, a.y, role.index, 7);
      playPop(340 + role.index * 40, 560 + role.index * 35, 0.14);
      emitState();
    }

    function toCanvasPt(ev) {
      const rect = canvas.getBoundingClientRect();
      return { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
    }

    function hitTest(px, py, isTouch = false) {
      const cloneR = baseCloneRadius();
      const cloneScale = isTouch ? 1.18 : 1.42;
      const mainScale = isTouch ? 1.08 : 1.32;
      for (let i = 5; i >= 1; i--) {
        const a = state.agents[i];
        if (!a.active) continue;
        if (Math.hypot(px - a.x, py - a.y) < cloneR * cloneScale) return i;
      }
      const m = state.agents[0];
      if (Math.hypot(px - m.x, py - m.y) < baseMainRadius() * mainScale) return 0;
      return -1;
    }

    function onPointerDown(ev) {
      if (ev.button !== undefined && ev.button !== 0) return;
      const pt = toCanvasPt(ev);
      const isTouch = ev.pointerType === "touch";
      const hit = hitTest(pt.x, pt.y, isTouch);

      if (hit === -1) {
        if (state.selectedIndex !== 0) {
          state.selectedIndex = 0;
          emitState();
        }
        return;
      }

      pointer.x = pt.x;
      pointer.y = pt.y;
      pointer.downX = pt.x;
      pointer.downY = pt.y;
      pointer.down = true;

      if (hit === 0) {
        state.selectedIndex = 0;
        pointer.dragMode = "pull-main";
        pointer.dragAgentIdx = 0;
        bud.active = true;
        bud.x = pt.x;
        bud.y = pt.y;
        bud.r = baseMainRadius() * 0.34;
        canvas.classList.add("is-dragging");
        try { canvas.setPointerCapture(ev.pointerId); } catch (_) {}
        emitState();
      } else if (hit >= 1) {
        state.selectedIndex = hit;
        pointer.dragMode = "drag-clone";
        pointer.dragAgentIdx = hit;
        pointer.offX = state.agents[hit].x - pt.x;
        pointer.offY = state.agents[hit].y - pt.y;
        state.agents[hit].squishAmp = 0.72;
        canvas.classList.add("is-dragging");
        try { canvas.setPointerCapture(ev.pointerId); } catch (_) {}
        emitState();
      }
    }

    function onPointerMove(ev) {
      const pt = toCanvasPt(ev);
      pointer.x = pt.x;
      pointer.y = pt.y;

      if (!pointer.down) {
        canvas.classList.toggle("is-hover-clone", hitTest(pt.x, pt.y) >= 1);
        return;
      }

      if (pointer.dragMode === "pull-main") {
        const m = state.agents[0];
        const dx = pt.x - centerX();
        const dy = pt.y - centerY();
        const dist = Math.hypot(dx, dy);
        bud.x = pt.x;
        bud.y = pt.y;
        bud.r = clamp(baseMainRadius() * (0.28 + dist * 0.0014), 26, baseCloneRadius() * 1.05);
        m.x = centerX() + dx * 0.14;
        m.y = centerY() + dy * 0.14;
        m.tilt = clamp(dx * 0.0011, -0.22, 0.22);

        if (dist >= SPLIT_DIST_PX && findFreeSlot() >= 0) {
          bud.active = false;
          pointer.dragMode = "drag-clone";
          const slot = spawnClone(pt.x, pt.y, m.roleIndex);
          pointer.dragAgentIdx = slot;
          pointer.offX = 0;
          pointer.offY = 0;
        }
      } else if (pointer.dragMode === "drag-clone") {
        const a = state.agents[pointer.dragAgentIdx];
        if (a && a.active) {
          a.x = clamp(pt.x + pointer.offX, 64, width - 64);
          a.y = clamp(pt.y + pointer.offY, 64, height - 108);
          a.homeX = a.x;
          a.homeY = a.y;
          a.relX = a.x - centerX();
          a.relY = a.y - centerY();
          const near = Math.hypot(a.x - state.agents[0].x, a.y - state.agents[0].y) < MERGE_DIST_PX;
          if (near !== state.isMergingHover) {
            state.isMergingHover = near;
            emitState();
          }
        }
      }
    }

    function onPointerUp(ev) {
      if (!pointer.down) return;
      pointer.down = false;
      canvas.classList.remove("is-dragging");
      try { canvas.releasePointerCapture(ev.pointerId); } catch (_) {}

      const moved = Math.hypot(pointer.x - pointer.downX, pointer.y - pointer.downY);
      const tappedIdx = pointer.dragAgentIdx;
      if (pointer.dragMode === "pull-main") {
        bud.active = false;
        state.agents[0].squishAmp = 1.05;
        if (moved < 12) triggerAgentReaction(0);
      } else if (pointer.dragMode === "drag-clone") {
        const idx = pointer.dragAgentIdx;
        const a = state.agents[idx];
        if (a && a.active) {
          const dist = Math.hypot(a.x - state.agents[0].x, a.y - state.agents[0].y);
          if (dist < MERGE_DIST_PX && moved >= 12) {
            mergeClone(idx);
          } else {
            state.isMergingHover = false;
            emitState();
            if (moved < 12 && tappedIdx >= 1) triggerAgentReaction(tappedIdx);
          }
        }
      }
      pointer.dragMode = null;
      pointer.dragAgentIdx = -1;
    }

    function onTouchStart(ev) {
      if (!ev.touches || ev.touches.length !== 1) return;
      const rect = canvas.getBoundingClientRect();
      const tx = ev.touches[0].clientX - rect.left;
      const ty = ev.touches[0].clientY - rect.top;
      if (hitTest(tx, ty, true) >= 0) {
        ev.preventDefault();
      }
    }

    function onTouchMove(ev) {
      if (pointer.down && pointer.dragMode !== null) {
        ev.preventDefault();
      }
    }

    canvas.addEventListener("pointerdown", onPointerDown);
    canvas.addEventListener("touchstart", onTouchStart, { passive: false });
    canvas.addEventListener("touchmove", onTouchMove, { passive: false });
    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
    window.addEventListener("pointercancel", onPointerUp);

    function resize() {
      width = Math.max(300, canvas.clientWidth || 1000);
      height = Math.max(240, canvas.clientHeight || 500);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      state.agents[0].homeX = centerX();
      state.agents[0].homeY = centerY();
      if (!pointer.down) {
        state.agents[0].x = centerX();
        state.agents[0].y = centerY();
      }
      for (let i = 1; i < 6; i++) {
        const a = state.agents[i];
        if (a.active) {
          a.homeX = clamp(centerX() + a.relX, 74, width - 74);
          a.homeY = clamp(centerY() + a.relY, 74, height - 86);
        }
      }
      syncBadges();
    }

    window.addEventListener("resize", resize);
    resize();

    let lastTime = performance.now();
    let elapsed = 0;
    let blinkVal = 0;
    let nextBlink = 2.6;

    function render(now) {
      const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
      lastTime = now;
      elapsed += dt;

      // Natural blinking cycle
      if (elapsed > nextBlink) {
        const p = (elapsed - nextBlink) / 0.16;
        if (p < 1) {
          blinkVal = Math.sin(p * Math.PI);
        } else {
          blinkVal = 0;
          nextBlink = elapsed + 2.4 + Math.random() * 2.8;
        }
      }

      // Physics update
      const cLerp = Math.min(1, dt * 8.5);
      for (let i = 0; i < 6; i++) {
        const a = state.agents[i];
        if (!a.active) continue;
        const target = ROLE_RGB[a.roleIndex];
        a.pal.hi = lerpColor(a.pal.hi, target.hi, cLerp);
        a.pal.mid = lerpColor(a.pal.mid, target.mid, cLerp);
        a.pal.deep = lerpColor(a.pal.deep, target.deep, cLerp);
        a.pal.rim = lerpColor(a.pal.rim, target.rim, cLerp);
        a.pal.pHi = lerpColor(a.pal.pHi, target.pHi, cLerp);
        a.pal.pMid = lerpColor(a.pal.pMid, target.pMid, cLerp);
        a.pal.pDark = lerpColor(a.pal.pDark, target.pDark, cLerp);

        a.scale += (a.targetScale - a.scale) * Math.min(1, dt * 11);
        a.squishPhase += dt * 15;
        a.squishAmp *= Math.pow(0.08, dt);
        if (a.emotionTimer > 0) {
          a.emotionTimer = Math.max(0, a.emotionTimer - dt);
          if (a.emotionTimer === 0) a.emotion = "";
        }

        if (!(pointer.down && pointer.dragAgentIdx === i)) {
          const bob = Math.sin(elapsed * 2.1 + i * 1.7) * (i === 0 ? 7 : 5);
          const tx = i === 0 ? centerX() : a.homeX;
          const ty = (i === 0 ? centerY() : a.homeY) + bob;
          a.vx = (a.vx + (tx - a.x) * 44 * dt) * Math.pow(0.06, dt);
          a.vy = (a.vy + (ty - a.y) * 44 * dt) * Math.pow(0.06, dt);
          a.x += a.vx * dt;
          a.y += a.vy * dt;
          a.tilt += (0 - a.tilt) * Math.min(1, dt * 8);
        }
      }

      // Splash droplets physics
      for (let i = droplets.length - 1; i >= 0; i--) {
        const d = droplets[i];
        d.vy += 460 * dt;
        d.x += d.vx * dt;
        d.y += d.vy * dt;
        d.life -= dt * 1.65;
        d.r *= Math.pow(0.28, dt);
        if (d.life <= 0 || d.r < 1.2) droplets.splice(i, 1);
      }

      // Clear full canvas
      ctx.clearRect(0, 0, width, height);

      const mainA = state.agents[0];
      const mainR = baseMainRadius();
      const cloneR = baseCloneRadius();

      // 1. Soft grounded contact shadows beneath every active jelly
      drawShadow(ctx, mainA.x, mainA.y + mainR * 1.18, mainR * 0.92, mainR * 0.22, 0.20);
      for (let i = 1; i < 6; i++) {
        const a = state.agents[i];
        if (a.active) {
          drawShadow(ctx, a.x, a.y + cloneR * 1.16 * a.scale, cloneR * 0.92 * a.scale, cloneR * 0.22 * a.scale, 0.17);
        }
      }

      // 2. Live magnetic metaball bridge when dragging a clone near main mascot
      if (state.isMergingHover && pointer.dragAgentIdx > 0) {
        const c = state.agents[pointer.dragAgentIdx];
        if (c && c.active) {
          const dist = Math.hypot(c.x - mainA.x, c.y - mainA.y);
          const ratio = clamp(dist / (MERGE_DIST_PX * 1.25), 0.1, 0.95);
          drawMetaballBridge(ctx, mainA.x, mainA.y, mainR, c.x, c.y, cloneR * c.scale, mainA.pal, ratio);
        }
      }

      // 3. Live pull-to-split metaball tendril + budding jelly droplet
      if (bud.active) {
        const dist = Math.hypot(bud.x - mainA.x, bud.y - mainA.y);
        const ratio = clamp(dist / SPLIT_DIST_PX, 0.08, 1);
        drawMetaballBridge(ctx, mainA.x, mainA.y, mainR, bud.x, bud.y, bud.r, mainA.pal, ratio);
        drawJellySphere(ctx, bud.x, bud.y, bud.r, mainA.pal, 0.90, false);
      }

      // 4. Main mascot
      {
        const lookX = clamp((pointer.x - mainA.x) / (width * 0.35), -1, 1);
        const lookY = clamp((pointer.y - mainA.y) / (height * 0.35), -1, 1);
        const wob = Math.sin(mainA.squishPhase) * mainA.squishAmp * 0.095;
        const widen = bud.active ? 0.55 : 0;
        const mEmo = mainA.emotionTimer > 0 ? mainA.emotion : "";
        const mTiltExtra = mEmo === "dizzy" ? Math.sin(elapsed * 18) * 0.22 * (mainA.emotionTimer / mainA.emotionDur) : mEmo === "excited" ? Math.sin(elapsed * 22) * 0.10 : 0;

        ctx.save();
        ctx.translate(mainA.x, mainA.y);
        ctx.rotate(mainA.tilt + mTiltExtra);
        ctx.scale(1 + wob, 1 - wob);
        drawMascotByRole(ctx, mainA.roleIndex, mainR, mainA.pal, elapsed, lookX, lookY, blinkVal, widen, false, mEmo);
        ctx.restore();
      }

      // 5. Split mini-clones
      for (let i = 1; i < 6; i++) {
        const a = state.agents[i];
        if (!a.active) continue;
        const lookX = clamp((pointer.x - a.x) / (width * 0.35), -1, 1);
        const lookY = clamp((pointer.y - a.y) / (height * 0.35), -1, 1);
        const wob = Math.sin(a.squishPhase) * a.squishAmp * 0.11;
        const r = cloneR * a.scale;
        const cEmo = a.emotionTimer > 0 ? a.emotion : "";
        const cTiltExtra = cEmo === "dizzy" ? Math.sin(elapsed * 18) * 0.22 * (a.emotionTimer / a.emotionDur) : cEmo === "excited" ? Math.sin(elapsed * 22) * 0.10 : 0;

        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.tilt + cTiltExtra);
        ctx.scale(1 + wob, 1 - wob);
        drawMascotByRole(ctx, a.roleIndex, r, a.pal, elapsed + i, lookX, lookY, blinkVal, 0, state.selectedIndex === i, cEmo);
        ctx.restore();
      }

      // 6. Burst jelly splash droplets
      for (let i = 0; i < droplets.length; i++) {
        const d = droplets[i];
        drawJellySphere(ctx, d.x, d.y, d.r, d.pal, clamp(d.life, 0, 0.92), false);
      }

      // 7. Floating emotion reaction particles (hearts, stars, sparkles, notes, bubbles, !)
      for (let i = emoParticles.length - 1; i >= 0; i--) {
        const p = emoParticles[i];
        p.life -= dt * p.decay;
        if (p.life <= 0) { emoParticles.splice(i, 1); continue; }
        p.x += (p.vx + Math.sin(elapsed * 5 + p.sway) * 20) * dt;
        p.y += p.vy * dt;
        p.vy += 45 * dt;
        p.vx *= Math.pow(0.25, dt);
        const sc = Math.min(1, p.life * 2.2) * (0.68 + (1 - p.life) * 0.42);
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot + Math.sin(elapsed * 4 + p.sway) * 0.18);
        ctx.scale(sc, sc);
        ctx.globalAlpha = clamp(p.life * 1.15, 0, 1);
        if (p.kind === "heart") {
          drawHeartShape(ctx, p.size * 1.05, "#ff4d8d");
          drawHeartShape(ctx, p.size * 0.52, "rgba(255,255,255,0.55)");
        } else if (p.kind === "star") {
          drawSparkStar(ctx, p.size * 1.05, "#ffe45e");
          ctx.strokeStyle = "rgba(255,255,255,0.85)";
          ctx.lineWidth = 1.4;
          ctx.stroke();
        } else if (p.kind === "sparkle") {
          drawSparkStar(ctx, p.size * 0.95, "#ffffff");
        } else if (p.kind === "note") {
          ctx.fillStyle = "#ffffff";
          ctx.strokeStyle = rgbaStr(p.pal.pDark, 0.9);
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.ellipse(-2, 3, p.size * 0.45, p.size * 0.34, -0.35, 0, Math.PI * 2);
          ctx.fill(); ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(p.size * 0.32, 2);
          ctx.lineTo(p.size * 0.32, -p.size * 0.95);
          ctx.lineTo(p.size * 0.92, -p.size * 0.7);
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 2.6;
          ctx.lineCap = "round";
          ctx.stroke();
        } else if (p.kind === "bang") {
          ctx.fillStyle = "#fff8dc";
          ctx.strokeStyle = rgbaStr(p.pal.pDark, 0.9);
          ctx.lineWidth = 2;
          ctx.font = "900 " + Math.round(p.size * 1.85) + "px 'Fredoka', sans-serif";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.strokeText("!", 0, 0);
          ctx.fillText("!", 0, 0);
        } else {
          ctx.strokeStyle = "rgba(255,255,255,0.92)";
          ctx.fillStyle = "rgba(255,255,255,0.28)";
          ctx.lineWidth = 1.8;
          ctx.beginPath();
          ctx.arc(0, 0, p.size * 0.65, 0, Math.PI * 2);
          ctx.fill(); ctx.stroke();
          ctx.fillStyle = "rgba(255,255,255,0.88)";
          ctx.beginPath();
          ctx.arc(-p.size * 0.22, -p.size * 0.22, p.size * 0.18, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      }

      syncBadges();
      if (heroVisible && !document.hidden) {
        rafId = requestAnimationFrame(render);
      } else {
        rafId = null;
      }
    }

    let heroVisible = true;
    let rafId = null;
    function startLoopIfNeeded() {
      if (rafId !== null || !heroVisible || document.hidden) return;
      lastTime = performance.now();
      rafId = requestAnimationFrame(render);
    }
    if ("IntersectionObserver" in window) {
      const heroIO = new IntersectionObserver((entries) => {
        heroVisible = entries.some((entry) => entry.isIntersecting);
        if (heroVisible) {
          startLoopIfNeeded();
        } else if (rafId !== null) {
          cancelAnimationFrame(rafId);
          rafId = null;
        }
      }, { threshold: 0.01 });
      heroIO.observe(canvas);
    }
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        if (rafId !== null) {
          cancelAnimationFrame(rafId);
          rafId = null;
        }
      } else {
        startLoopIfNeeded();
      }
    });

    emitState();
    startLoopIfNeeded();

    return {
      roles: ROLES,
      isWebGL: false,
      engineType: "canvas2d-studio-jelly",
      setMainRole(roleId) {
        state.selectedIndex = 0;
        setAgentRole(0, roleId);
      },
      setSelectedRole(roleId) {
        setAgentRole(state.selectedIndex, roleId);
      },
      swapSelected() {
        const a = state.agents[state.selectedIndex] || state.agents[0];
        setAgentRole(state.selectedIndex, (a.roleIndex + 1) % ROLES.length);
      },
      mergeSelectedOrAll,
      spawnCloneDemo(roleId) {
        const role = ROLES.find((r) => r.id === roleId) || ROLES[state.agents[0].roleIndex];
        const count = state.agents.slice(1).filter((a) => a.active).length;
        const side = count % 2 === 0 ? -1 : 1;
        const dist = clamp(width * 0.28 + Math.floor(count / 2) * 76, 175, width * 0.38);
        const px = centerX() + side * dist;
        const py = centerY() + (count >= 2 ? (count % 2 === 0 ? -68 : 74) : 14);
        return spawnClone(clamp(px, 84, width - 84), clamp(py, 76, height - 92), role.index);
      },
      toggleSound() {
        state.soundEnabled = !state.soundEnabled;
        emitState();
        return state.soundEnabled;
      },
      getState: getPublicState,
      onStateChange(cb) {
        if (typeof cb === "function") stateCb = cb;
      }
    };
  }

  window.OlirmJellyEngine = {
    ROLES,
    init: createEngine
  };
})();
