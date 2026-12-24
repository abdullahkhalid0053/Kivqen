/* ==========================================================================
   Olirm UI Controller — Syncs 3D Jelly Engine, Themes, Team & Modal
   ========================================================================== */

(function () {
  "use strict";

  const ROLE_SIM_RESPONSES = {
    support: {
      tools: ["fast_path", "voice_tts", "system_controls"],
      reply: (q) =>
        `Ji bilkul! As your FAST-NUCES Support Agent, main "${q}" check kar raha hoon. Attendance rule minimum 80% hai, GPA FLEX portal pe updated rehta hai, aur aap voice caller se direct Urdu ya English mein sawal pooch sakte hain.`
    },
    researcher: {
      tools: ["openjarvis_bridge", "jarvis_memory", "web_actions"],
      reply: (q) =>
        `OpenJarvis research mode active. "${q}" ke liye main local memory, saved skills aur live web sources ko cross-check kar ke concise Roman Urdu + English brief tayyar kar raha hoon.`
    },
    coder: {
      tools: ["windows_mcp", "diagnostics_tools", "safety_gate"],
      reply: (q) =>
        `Windows-MCP (77 unified tools) ready! "${q}" execute karne se pehle main destructive actions ke liye safety gate check karunga — agar file delete ya shell mutation hui to aap se "Confirm" ya "Haan" mangunga.`
    },
    designer: {
      tools: ["vision_tools", "clipboard_history"],
      reply: (q) =>
        `Screen Vision active — active Windows display capture karke "${q}" analyze kar raha hoon: spacing, color contrast, alignment aur layout bugs instantly point out ho jayenge.`
    },
    translator: {
      tools: ["faster_whisper", "edge_tts", "multilingual_router"],
      reply: (q) =>
        `Live Roman Urdu ↔ English Translator ready! Spoken input "${q}" auto-detect karke native Urdu script (ur-PK-AsadNeural) ya crisp English (en-US-EmmaMultilingualNeural) mein instantly bol dunga.`
    },
    analyst: {
      tools: ["diagnostics_tools", "scheduler", "pomodoro_25m"],
      reply: (q) =>
        `Past Papers & Diagnostics Analyst on it! "${q}" ke liye CPU/RAM/network latency snapshot nikal sakta hoon ya aap ke exam prep ke liye 25-minute Pomodoro timer set kar deta hoon.`
    }
  };

  const QUICK_PROMPTS = [
    "Meri screen pe kya error hai?",
    "FAST CFD 80% attendance rule samjhao",
    "Set a 25m Pomodoro for Data Structures",
    "Translate: Kal mera OS ka quiz hai",
    "Check CPU, RAM & Wi-Fi latency"
  ];

  function pickRoleForPrompt(prompt, fallbackRoleId, activeRoles) {
    const p = prompt.toLowerCase();
    const candidates = [
      { match: /screen|ui|error|image|design|screenshot/, id: "designer" },
      { match: /translate|urdu|english|bol|samjhao.*english|quiz hai/, id: "translator" },
      { match: /cpu|ram|latency|pomodoro|timer|reminder|past paper|gpa|wifi|wi-fi/, id: "analyst" },
      { match: /research|jarvis|source|summarize|web/, id: "researcher" },
      { match: /code|file|folder|whatsapp|shell|script|run|delete/, id: "coder" },
      { match: /fast|cfd|attendance|flex|campus|support|help/, id: "support" }
    ];
    for (const c of candidates) {
      if (c.match.test(p)) {
        const hit = activeRoles.find((r) => r.id === c.id);
        if (hit) return hit;
        return window.OlirmJellyEngine.ROLES.find((r) => r.id === c.id);
      }
    }
    return window.OlirmJellyEngine.ROLES.find((r) => r.id === fallbackRoleId) || activeRoles[0];
  }

  document.addEventListener("DOMContentLoaded", () => {
    const canvas = document.getElementById("jellyCanvas");
    const badgesLayer = document.getElementById("cloneBadgesLayer");
    const backdropWord = document.getElementById("backdropRoleWord");
    const dockPrefix = document.getElementById("dockPrefix");
    const dockRoleTrigger = document.getElementById("dockRoleTrigger");
    const dockRoleDot = document.getElementById("dockRoleDot");
    const dockRoleLabel = document.getElementById("dockRoleLabel");
    const dockMergeBtn = document.getElementById("dockMergeBtn");
    const dockSwapBtn = document.getElementById("dockSwapBtn");
    const pullHint = document.getElementById("pullHint");
    const rolePopover = document.getElementById("rolePopover");
    const soundBtn = document.getElementById("heroSoundBtn");
    const teamPillsRow = document.getElementById("teamPillsRow");
    const teamStripTitle = document.getElementById("teamStripTitle");
    const addSplitBtn = document.getElementById("addSplitBtn");
    const metaTheme = document.querySelector('meta[name="theme-color"]');

    // Modal elements
    const modalBackdrop = document.getElementById("modalBackdrop");
    const modalCloseBtn = document.getElementById("modalCloseBtn");
    const modalTeamBox = document.getElementById("modalTeamBox");
    const modalChatLog = document.getElementById("modalChatLog");
    const modalPrompts = document.getElementById("modalPrompts");
    const modalInput = document.getElementById("modalInput");
    const modalSendBtn = document.getElementById("modalSendBtn");
    const modalCopyBtn = document.getElementById("modalCopyBtn");

    let lastMainRoleId = null;
    let swapTimer = null;

    const ROLES = window.OlirmJellyEngine.ROLES;

    // Populate upward role picker popover
    ROLES.forEach((role) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "role-popover-item";
      btn.dataset.roleId = role.id;
      btn.innerHTML =
        '<span class="role-popover-swatch" style="background:' + role.bg + ';"></span>' +
        '<span class="role-popover-meta">' +
        '<span class="role-popover-name">' + role.shortTitle + "</span>" +
        '<span class="role-popover-sub">' + role.tagline + "</span>" +
        "</span>";
      btn.addEventListener("click", () => {
        engine.setSelectedRole(role.id);
        closePopover();
      });
      rolePopover.appendChild(btn);
    });

    function openPopover() {
      rolePopover.classList.add("is-open");
      dockRoleTrigger.setAttribute("aria-expanded", "true");
    }

    function closePopover() {
      rolePopover.classList.remove("is-open");
      dockRoleTrigger.setAttribute("aria-expanded", "false");
    }

    function applyTheme(role) {
      const root = document.documentElement.style;
      root.setProperty("--role-bg", role.bg);
      root.setProperty("--role-cta", role.cta);
      root.setProperty("--role-cta-dark", role.ctaDark);
      root.setProperty("--role-cta-glow", role.ctaGlow);
      root.setProperty("--role-accent", role.accent);
      root.setProperty("--role-soft", role.soft);
      if (metaTheme) metaTheme.setAttribute("content", role.bg);
    }

    function renderTeamPreview(st) {
      if (!teamPillsRow) return;
      const all = [st.mainRole, ...st.clones.map((c) => c.role)];
      teamStripTitle.textContent =
        all.length === 1
          ? "Active agent: 1 specialist (pull the mascot above to split more)"
          : "Active team: " + all.length + " specialist agents working together";
      teamPillsRow.innerHTML = "";
      all.forEach((role, idx) => {
        const pill = document.createElement("span");
        pill.className = "team-member-pill";
        const dot = document.createElement("span");
        dot.className = "team-member-dot";
        dot.style.background = role.bg;
        const txt = document.createElement("span");
        txt.textContent = (idx === 0 ? "Lead · " : "Split · ") + role.label;
        pill.appendChild(dot);
        pill.appendChild(txt);
        teamPillsRow.appendChild(pill);
      });
    }

    function syncRoleCards(mainRoleId) {
      document.querySelectorAll(".role-card[data-role-id]").forEach((card) => {
        card.classList.toggle("is-current", card.dataset.roleId === mainRoleId);
      });
    }

    function handleStateChange(st) {
      const mainRole = st.mainRole;
      const selRole = st.selectedRole;

      // Smooth theme + backdrop word transition when main role changes
      if (lastMainRoleId !== mainRole.id) {
        applyTheme(mainRole);
        syncRoleCards(mainRole.id);
        if (lastMainRoleId !== null) {
          backdropWord.classList.add("is-swapping");
          clearTimeout(swapTimer);
          swapTimer = setTimeout(() => {
            backdropWord.textContent = mainRole.label;
            backdropWord.classList.remove("is-swapping");
          }, 120);
        } else {
          backdropWord.textContent = mainRole.label;
        }
        lastMainRoleId = mainRole.id;
      }

      backdropWord.classList.toggle("is-dimmed", st.cloneCount > 0);

      // Update dock text & role chip
      dockPrefix.textContent = st.selectedIndex === 0 ? "Make him a" : "Make this one a";
      dockRoleDot.style.background = selRole.badgeDot;
      dockRoleDot.style.boxShadow = "0 0 8px " + selRole.badgeDot;
      dockRoleLabel.textContent = selRole.dockLabel;
      dockMergeBtn.classList.toggle("hidden", st.cloneCount === 0);
      dockMergeBtn.textContent = st.selectedIndex > 0 ? "Merge" : "Merge all";
      const controlDockEl = dockMergeBtn.closest(".control-dock");
      if (controlDockEl) controlDockEl.classList.toggle("has-clones", st.cloneCount > 0);

      // Update popover active highlight
      rolePopover.querySelectorAll(".role-popover-item").forEach((item) => {
        item.classList.toggle("is-active", item.dataset.roleId === selRole.id);
      });

      // Update hint copy
      if (st.isMergingHover) {
        pullHint.textContent = "Drop to merge back into Olirm";
        pullHint.classList.add("is-merging");
      } else if (st.cloneCount > 0) {
        pullHint.textContent = "Change this one, or drop it back on him.";
        pullHint.classList.remove("is-merging");
      } else {
        pullHint.textContent = "Pull hard and a piece comes off";
        pullHint.classList.remove("is-merging");
      }

      if (soundBtn) {
        soundBtn.classList.toggle("is-muted", !st.soundEnabled);
        soundBtn.setAttribute("aria-pressed", st.soundEnabled ? "true" : "false");
        soundBtn.title = st.soundEnabled ? "Mute jelly sounds" : "Enable jelly sounds";
      }

      renderTeamPreview(st);
    }

    const engine = window.OlirmJellyEngine.init(canvas, badgesLayer, {
      onStateChange: handleStateChange
    });

    // Dock controls
    dockRoleTrigger.addEventListener("click", (ev) => {
      ev.stopPropagation();
      if (rolePopover.classList.contains("is-open")) closePopover();
      else openPopover();
    });

    dockSwapBtn.addEventListener("click", () => {
      closePopover();
      engine.swapSelected();
    });

    dockMergeBtn.addEventListener("click", () => {
      closePopover();
      engine.mergeSelectedOrAll();
    });

    if (soundBtn) {
      soundBtn.addEventListener("click", () => {
        engine.toggleSound();
      });
    }

    if (addSplitBtn) {
      addSplitBtn.addEventListener("click", () => {
        const st = engine.getState();
        const usedIds = new Set([st.mainRole.id, ...st.clones.map((c) => c.role.id)]);
        const nextRole = ROLES.find((r) => !usedIds.has(r.id)) || ROLES[(st.cloneCount + 1) % ROLES.length];
        engine.spawnCloneDemo(nextRole.id);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    document.addEventListener("click", (ev) => {
      if (!rolePopover.contains(ev.target) && !dockRoleTrigger.contains(ev.target)) {
        closePopover();
      }
    });

    // Role cards in "One agent instead of sixteen."
    document.querySelectorAll(".role-card[data-role-id]").forEach((card) => {
      card.addEventListener("click", () => {
        engine.setMainRole(card.dataset.roleId);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    // FAQ accordion
    document.querySelectorAll(".faq-q").forEach((btn) => {
      btn.addEventListener("click", () => {
        const item = btn.closest(".faq-item");
        const answer = item.querySelector(".faq-a");
        const willOpen = !item.classList.contains("is-open");
        document.querySelectorAll(".faq-item.is-open").forEach((other) => {
          if (other !== item) {
            other.classList.remove("is-open");
            other.querySelector(".faq-a").style.maxHeight = null;
          }
        });
        item.classList.toggle("is-open", willOpen);
        answer.style.maxHeight = willOpen ? answer.scrollHeight + "px" : null;
      });
    });

    // Interactive Olirm Agent Modal
    function populateModalTeam() {
      const st = engine.getState();
      const all = [st.mainRole, ...st.clones.map((c) => c.role)];
      modalTeamBox.innerHTML = "";
      all.forEach((r, idx) => {
        const chip = document.createElement("span");
        chip.className = "modal-team-chip";
        const dot = document.createElement("span");
        dot.className = "team-member-dot";
        dot.style.background = r.bg;
        const lbl = document.createElement("span");
        lbl.textContent = (idx === 0 ? "Lead: " : "Split: ") + r.shortTitle;
        chip.appendChild(dot);
        chip.appendChild(lbl);
        modalTeamBox.appendChild(chip);
      });
    }

    function appendMessage(role, text, metaRole, tools) {
      const bubble = document.createElement("div");
      bubble.className = "chat-bubble " + role;
      if (role === "agent" && metaRole) {
        const meta = document.createElement("div");
        meta.className = "chat-agent-meta";
        const dot = document.createElement("span");
        dot.className = "team-member-dot";
        dot.style.background = metaRole.bg;
        const name = document.createElement("span");
        name.textContent = metaRole.shortTitle;
        meta.appendChild(dot);
        meta.appendChild(name);
        (tools || []).forEach((t) => {
          const b = document.createElement("span");
          b.className = "chat-tool-badge";
          b.textContent = t;
          meta.appendChild(b);
        });
        bubble.appendChild(meta);
      }
      const p = document.createElement("div");
      p.textContent = text;
      bubble.appendChild(p);
      modalChatLog.appendChild(bubble);
      modalChatLog.scrollTop = modalChatLog.scrollHeight;
    }

    function runSimulatedPrompt(raw) {
      const q = (raw || "").trim();
      if (!q) return;
      appendMessage("user", q);
      const st = engine.getState();
      const activeRoles = [st.mainRole, ...st.clones.map((c) => c.role)];
      const chosen = pickRoleForPrompt(q, st.mainRole.id, activeRoles);
      const sim = ROLE_SIM_RESPONSES[chosen.id] || ROLE_SIM_RESPONSES.support;
      setTimeout(() => {
        appendMessage("agent", sim.reply(q), chosen, sim.tools);
      }, 240);
    }

    function openModal() {
      populateModalTeam();
      if (!modalChatLog.children.length) {
        const st = engine.getState();
        appendMessage(
          "agent",
          "Assalam-o-Alaikum! Test your active Olirm team right here in Roman Urdu or English, or launch the full live voice caller below.",
          st.mainRole,
          ["ready", st.clones.length ? st.clones.length + " split" : "single-agent"]
        );
      }
      modalBackdrop.classList.add("is-open");
      modalBackdrop.setAttribute("aria-hidden", "false");
    }

    function closeModal() {
      modalBackdrop.classList.remove("is-open");
      modalBackdrop.setAttribute("aria-hidden", "true");
    }

    QUICK_PROMPTS.forEach((p) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "prompt-pill";
      b.textContent = p;
      b.addEventListener("click", () => runSimulatedPrompt(p));
      modalPrompts.appendChild(b);
    });

    document.querySelectorAll("[data-open-modal]").forEach((el) => {
      el.addEventListener("click", openModal);
    });
    modalCloseBtn.addEventListener("click", closeModal);
    modalBackdrop.addEventListener("click", (ev) => {
      if (ev.target === modalBackdrop) closeModal();
    });

    modalSendBtn.addEventListener("click", () => {
      runSimulatedPrompt(modalInput.value);
      modalInput.value = "";
      modalInput.focus();
    });
    modalInput.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") {
        ev.preventDefault();
        runSimulatedPrompt(modalInput.value);
        modalInput.value = "";
      }
    });

    modalCopyBtn.addEventListener("click", async () => {
      const cmd = "git clone https://github.com/abdullahkhalid0053/Olirm.git && cd Olirm && uv sync --python 3.12";
      try {
        await navigator.clipboard.writeText(cmd);
        const old = modalCopyBtn.textContent;
        modalCopyBtn.textContent = "Copied!";
        setTimeout(() => { modalCopyBtn.textContent = old; }, 1600);
      } catch (_) {
        modalCopyBtn.textContent = "Copy failed";
      }
    });

    // Hold-to-Confirm "Get Olirm" -> navigates directly to login page
    (function setupHoldToConfirm() {
      const btn = document.getElementById("getOlirmBtn");
      const fill = document.getElementById("getOlirmFill");
      const label = document.getElementById("getOlirmLabel");
      const toast = document.getElementById("getOlirmToast");
      if (!btn || !fill || !label) return;

      const HOLD_MS = 900;
      const targetHref = btn.dataset.holdHref || "./voice-app.html";
      const idleLabel = label.textContent || "Get Olirm";
      let rafId = null;
      let startTime = 0;
      let holding = false;
      let confirmed = false;
      let toastTimer = null;

      function playConfirmChime() {
        try {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (!AC) return;
          const ctx = new AC();
          const now = ctx.currentTime;
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = "triangle";
          osc.frequency.setValueAtTime(523.25, now);
          osc.frequency.exponentialRampToValueAtTime(783.99, now + 0.14);
          gain.gain.setValueAtTime(0.001, now);
          gain.gain.linearRampToValueAtTime(0.07, now + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.22);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(now);
          osc.stop(now + 0.24);
        } catch (_) {}
      }

      function showToast(msg) {
        if (!toast) return;
        toast.textContent = msg;
        toast.classList.add("is-visible");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => {
          toast.classList.remove("is-visible");
        }, 1300);
      }

      function resetHold(showHint) {
        if (confirmed) return;
        if (rafId !== null) {
          cancelAnimationFrame(rafId);
          rafId = null;
        }
        if (holding) {
          holding = false;
          btn.classList.remove("is-holding");
          fill.style.transition = "transform 0.22s cubic-bezier(0.22, 1, 0.36, 1)";
          fill.style.transform = "scaleX(0)";
          label.textContent = idleLabel;
          if (showHint) showToast("Hold to confirm");
        }
      }

      function step(now) {
        if (!holding || confirmed) return;
        const p = Math.min(1, (now - startTime) / HOLD_MS);
        fill.style.transform = "scaleX(" + p.toFixed(4) + ")";
        if (p >= 1) {
          confirmed = true;
          holding = false;
          rafId = null;
          btn.classList.remove("is-holding");
          btn.classList.add("is-confirmed");
          fill.style.transform = "scaleX(1)";
          label.textContent = "✓ Opening";
          if (toast) toast.classList.remove("is-visible");
          playConfirmChime();
          setTimeout(() => {
            window.location.href = targetHref;
          }, 180);
          return;
        }
        rafId = requestAnimationFrame(step);
      }

      function beginHold() {
        if (confirmed || holding) return;
        holding = true;
        startTime = performance.now();
        fill.style.transition = "none";
        fill.style.transform = "scaleX(0)";
        btn.classList.add("is-holding");
        label.textContent = "Hold…";
        if (toast) toast.classList.remove("is-visible");
        rafId = requestAnimationFrame(step);
      }

      btn.addEventListener("pointerdown", (ev) => {
        if (ev.button !== undefined && ev.button !== 0) return;
        try { btn.setPointerCapture(ev.pointerId); } catch (_) {}
        beginHold();
      });
      btn.addEventListener("pointerup", () => resetHold(true));
      btn.addEventListener("pointercancel", () => resetHold(false));
      btn.addEventListener("pointerleave", () => resetHold(false));
      btn.addEventListener("contextmenu", (ev) => ev.preventDefault());

      btn.addEventListener("keydown", (ev) => {
        if (ev.repeat) return;
        if (ev.key === " " || ev.key === "Enter") {
          ev.preventDefault();
          beginHold();
        }
      });
      btn.addEventListener("keyup", (ev) => {
        if (ev.key === " " || ev.key === "Enter") {
          resetHold(true);
        }
      });
      btn.addEventListener("blur", () => resetHold(false));
    })();

    // Keyboard shortcuts
    document.addEventListener("keydown", (ev) => {
      if (ev.target && /input|textarea|select/i.test(ev.target.tagName)) return;
      if (ev.key === "Escape") {
        closePopover();
        closeModal();
      } else if (ev.key.toLowerCase() === "s" || ev.key === "ArrowRight") {
        engine.swapSelected();
      } else if (ev.key.toLowerCase() === "m") {
        engine.mergeSelectedOrAll();
      }
    });
  });
})();
