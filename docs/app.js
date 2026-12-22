    if (window.top !== window.self) {
      try { window.top.location = window.self.location; } catch (_) { document.documentElement.textContent = ""; }
    }
    const INITIAL_CFG = JSON.parse((document.getElementById("kivqen-config") && document.getElementById("kivqen-config").textContent) || "{}");
    let selectedMode = INITIAL_CFG.mode || "owner_command";

    const _urlSecret = INITIAL_CFG.authRequired ? "" : (new URLSearchParams(location.search).get("secret") || "");
    if (_urlSecret) {
      try { localStorage.setItem("nuvos_mobile_secret", _urlSecret); } catch (_) {}
    }
    function getMobileSecret() {
      if (INITIAL_CFG.authRequired) return "";
      try {
        return _urlSecret || localStorage.getItem("nuvos_mobile_secret") || "";
      } catch (_) {
        return _urlSecret;
      }
    }

    const startBtn = document.getElementById("startBtn");
    const inCallRow = document.getElementById("inCallRow");
    const muteBtn = document.getElementById("muteBtn");
    const interruptBtn = document.getElementById("interruptBtn");
    const hangupBtn = document.getElementById("hangupBtn");
    const statusText = document.getElementById("statusText");
    const timerPill = document.getElementById("timerPill");
    const mobActionHost = document.getElementById("mobActionHost");
    const designPicker = document.getElementById("designPicker");
    const drawerBackdrop = document.getElementById("drawerBackdrop");
    const drawerCloseBtn = document.getElementById("drawerCloseBtn");
    const drawerAuthActions = document.getElementById("drawerAuthActions");
    const orbHudRing = document.getElementById("orbHudRing");
    const hudTicksGroup = document.getElementById("hudTicksGroup");

    const THEME_STORAGE_KEY = "nuvos_design_theme";
    const THEME_META_COLORS = {
      light: "#78c4f4",
      cosmic: "#9f7aea",
      aurora: "#a37cf2",
      midnight: "#4fd1a5",
      pink: "#f48a9b",
      ocean: "#5dd6b8",
      sunset: "#eba834",
      mint: "#88e224",
      gold: "#f2be42",
      wine: "#f48a9b",
    };
    const THEME_ORB_PALETTES = {
      light: {
        idleCore: 0x1a4ed8, liveCore: 0x059669,
        idleInner: 0x78c4f4, liveInner: 0x34d399,
        ring1: 0x1a4ed8, ring2: 0x7dd3fc,
        light1: 0x1a4ed8, light2: 0x0284c7,
        waveFrom: "#1a4ed8", waveTo: "#0284c7",
      },
      cosmic: {
        idleCore: 0x5b21b6, liveCore: 0x7c3aed,
        idleInner: 0x9f7aea, liveInner: 0xc4b5fd,
        ring1: 0x5b21b6, ring2: 0xd8b4fe,
        light1: 0x6d28d9, light2: 0x9f7aea,
        waveFrom: "#5b21b6", waveTo: "#8b5cf6",
      },
      aurora: {
        idleCore: 0x4c1d95, liveCore: 0x7c3aed,
        idleInner: 0xa37cf2, liveInner: 0xd8b4fe,
        ring1: 0x4c1d95, ring2: 0xc4b5fd,
        light1: 0x6d28d9, light2: 0xa37cf2,
        waveFrom: "#4c1d95", waveTo: "#7c3aed",
      },
      midnight: {
        idleCore: 0x047857, liveCore: 0x059669,
        idleInner: 0x4fd1a5, liveInner: 0x6ee7b7,
        ring1: 0x047857, ring2: 0x6ee7b7,
        light1: 0x059669, light2: 0x4fd1a5,
        waveFrom: "#047857", waveTo: "#10b981",
      },
      pink: {
        idleCore: 0xbe123c, liveCore: 0xe11d48,
        idleInner: 0xf48a9b, liveInner: 0xfda4af,
        ring1: 0xbe123c, ring2: 0xfda4af,
        light1: 0xe11d48, light2: 0xfb7185,
        waveFrom: "#be123c", waveTo: "#f43f5e",
      },
      ocean: {
        idleCore: 0x0f766e, liveCore: 0x0d9488,
        idleInner: 0x5dd6b8, liveInner: 0x99f6e4,
        ring1: 0x0f766e, ring2: 0x5eead4,
        light1: 0x0d9488, light2: 0x5dd6b8,
        waveFrom: "#0f766e", waveTo: "#14b8a6",
      },
      sunset: {
        idleCore: 0xa83b14, liveCore: 0xd97706,
        idleInner: 0xeba834, liveInner: 0xfde047,
        ring1: 0xa83b14, ring2: 0xfcd34d,
        light1: 0xd97706, light2: 0xf59e0b,
        waveFrom: "#a83b14", waveTo: "#f59e0b",
      },
      mint: {
        idleCore: 0x15803d, liveCore: 0x16a34a,
        idleInner: 0x88e224, liveInner: 0xbef264,
        ring1: 0x15803d, ring2: 0xbef264,
        light1: 0x16a34a, light2: 0x84cc16,
        waveFrom: "#15803d", waveTo: "#22c55e",
      },
      gold: {
        idleCore: 0x9a3412, liveCore: 0xd97706,
        idleInner: 0xf2be42, liveInner: 0xfef08a,
        ring1: 0x9a3412, ring2: 0xfde047,
        light1: 0xb45309, light2: 0xf59e0b,
        waveFrom: "#9a3412", waveTo: "#d97706",
      },
      wine: {
        idleCore: 0xbe123c, liveCore: 0xe11d48,
        idleInner: 0xf48a9b, liveInner: 0xfda4af,
        ring1: 0xbe123c, ring2: 0xfda4af,
        light1: 0xe11d48, light2: 0xfb7185,
        waveFrom: "#be123c", waveTo: "#e11d48",
      },
    };
    let activeTheme = "light";
    let knownMemoryCount = 0;

    function applyDesignTheme(themeName, persist = true) {
      if (themeName === "lavender") themeName = "wine";
      const chosen = THEME_ORB_PALETTES[themeName] ? themeName : "light";
      activeTheme = chosen;
      document.body.dataset.theme = chosen;
      const metaTheme = document.querySelector('meta[name="theme-color"]');
      if (metaTheme) metaTheme.setAttribute("content", THEME_META_COLORS[chosen] || "#ffffff");
      document.querySelectorAll("[data-theme-choice]").forEach((btn) => {
        const isCurrent = btn.getAttribute("data-theme-choice") === chosen;
        btn.classList.toggle("active", isCurrent);
        btn.setAttribute("aria-pressed", isCurrent ? "true" : "false");
      });
      if (persist) {
        saveScopedPreferences();
        syncUserPreferencesToServer();
      }
    }

    applyDesignTheme("light", false);

    if (designPicker) {
      designPicker.addEventListener("click", (e) => {
        e.stopPropagation();
        const opt = e.target.closest("[data-theme-choice]");
        if (!opt) return;
        applyDesignTheme(opt.getAttribute("data-theme-choice") || "light", true);
      });
    }
    document.addEventListener("click", () => {
      if (typeof toggleAccountPopover === "function") toggleAccountPopover(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (typeof toggleAccountPopover === "function") toggleAccountPopover(false);
      }
    });

    // Voice & mode preferences + Account popover (DOM nodes only)
    const VOICE_STORAGE_KEY = "nuvos_voice_v2";
    const MODE_STORAGE_KEY = "nuvos_call_mode";
    const ALLOWED_VOICE_LIST = ["Achernar", "Vindemiatrix", "Zephyr", "Aoede", "Leda", "Puck"];
    const ALLOWED_MODE_LIST = ["assistant", "translator", "tutor"];
    let selectedVoice = "Achernar";
    let selectedCallMode = "assistant";
    selectedVoice = "Achernar";
    selectedCallMode = "assistant";

    const accountBtn = document.getElementById("railHistoryBtn");
    const accountPopover = document.getElementById("accountPopover");
    const drawerPanelTitle = document.getElementById("drawerPanelTitle");
    const panelChats = document.getElementById("panelChats");
    const panelResources = document.getElementById("panelResources");
    const panelDesign = document.getElementById("panelDesign");
    const panelVoice = document.getElementById("panelVoice");
    const panelMode = document.getElementById("panelMode");
    const panelAccount = document.getElementById("panelAccount");
    const railHomeBtn = document.getElementById("railHomeBtn");
    const railResourcesBtn = document.getElementById("railResourcesBtn");
    const resSearchInput = document.getElementById("resSearchInput");
    const resFolderView = document.getElementById("resFolderView");
    const resFilesView = document.getElementById("resFilesView");
    const resBackBtn = document.getElementById("resBackBtn");
    const resFolderTitle = document.getElementById("resFolderTitle");
    const resFilesHost = document.getElementById("resFilesHost");
    const railDesignBtn = document.getElementById("railDesignBtn");
    const railVoiceBtn = document.getElementById("railVoiceBtn");
    const railHistoryBtn = document.getElementById("railHistoryBtn");
    const railModeBtn = document.getElementById("railModeBtn");
    const railLogoutBtn = document.getElementById("railLogoutBtn");
    const chatListView = document.getElementById("chatListView");
    const chatThreadView = document.getElementById("chatThreadView");
    const chatSearchInput = document.getElementById("chatSearchInput");
    const chatListHost = document.getElementById("chatListHost");
    const chatBackBtn = document.getElementById("chatBackBtn");
    const chatThreadDelBtn = document.getElementById("chatThreadDelBtn");
    const chatThreadTitle = document.getElementById("chatThreadTitle");
    const chatBubblesHost = document.getElementById("chatBubblesHost");
    const chatContinueBtn = document.getElementById("chatContinueBtn");
    const voicePicker = document.getElementById("voicePicker");
    const modePicker = document.getElementById("modePicker");
    const changePwSection = document.getElementById("changePwSection");
    const curPwInput = document.getElementById("curPwInput");
    const newPwInput = document.getElementById("newPwInput");
    const changePwSubmitBtn = document.getElementById("changePwSubmitBtn");
    const changePwMsg = document.getElementById("changePwMsg");
    const logoutAllBtn = document.getElementById("logoutAllBtn");

    let activePanelName = "";
    let activeConversationId = "";
    let viewingConversationId = "";
    let chatSearchTimer = null;
    let isConnectingCall = false;

    function getPrefsStorageKey(userId) {
      const uid = String(userId || (currentUser && currentUser.id) || "").trim();
      return uid ? "kivqen_prefs_" + uid : "";
    }

    function saveScopedPreferences(userId) {
      const key = getPrefsStorageKey(userId);
      if (!key) return;
      try {
        localStorage.setItem(key, JSON.stringify({
          design_theme: activeTheme || "light",
          voice_style: selectedVoice || "Achernar",
          call_mode: selectedCallMode || "assistant",
        }));
      } catch (_) {}
    }

    function loadScopedPreferences(userId) {
      const key = getPrefsStorageKey(userId);
      if (!key) return null;
      try {
        const raw = localStorage.getItem(key);
        if (!raw) return null;
        const parsed = JSON.parse(raw);
        return parsed && typeof parsed === "object" ? parsed : null;
      } catch (_) {
        return null;
      }
    }

    function applyUserPreferences(prefs, userId) {
      const p = prefs && typeof prefs === "object" ? prefs : null;
      if (!p) return;
      if (p.design_theme && THEME_ORB_PALETTES[p.design_theme]) {
        applyDesignTheme(p.design_theme, false);
      }
      if (p.voice_style && ALLOWED_VOICE_LIST.indexOf(p.voice_style) !== -1) {
        selectedVoice = p.voice_style;
      }
      if (p.call_mode && ALLOWED_MODE_LIST.indexOf(p.call_mode) !== -1) {
        selectedCallMode = p.call_mode;
      }
      refreshPickerChips();
      saveScopedPreferences(userId);
    }

    function syncUserPreferencesToServer() {
      if (!AUTH_REQUIRED || !authToken) return;
      const tok = authToken;
      const edgeBase = authEdgeBase || "https://kivqen.pages.dev";
      fetchWithTimeout(`${edgeBase}/api/user/preferences`, {
        method: "POST",
        credentials: "include",
        headers: buildApiHeaders(true, tok),
        body: JSON.stringify({
          design_theme: activeTheme || "light",
          voice_style: selectedVoice || "Achernar",
          call_mode: selectedCallMode || "assistant",
        }),
      }, 4500).catch(() => {});
    }

    function resetClientAccountState() {
      setStoredToken("");
      activeConversationId = "";
      viewingConversationId = "";
      currentUser = null;
      knownMemoryCount = 0;
      activeTheme = "light";
      selectedVoice = "Achernar";
      selectedCallMode = "assistant";
      try {
        localStorage.removeItem(THEME_STORAGE_KEY);
        localStorage.removeItem(VOICE_STORAGE_KEY);
        localStorage.removeItem(MODE_STORAGE_KEY);
      } catch (_) {}
      applyDesignTheme("light", false);
      refreshPickerChips();
      if (chatSearchInput) chatSearchInput.value = "";
      if (chatListHost) {
        chatListHost.textContent = "";
        const empty = document.createElement("div");
        empty.className = "chat-empty";
        empty.textContent = "Up to 10 recent call chats are saved here (Roman Urdu for Urdu, English for all other languages), private to your account.";
        chatListHost.appendChild(empty);
      }
      if (chatBubblesHost) chatBubblesHost.textContent = "";
      showChatListMode();
    }

    function refreshPickerChips() {
      if (voicePicker) {
        voicePicker.querySelectorAll("[data-voice-choice]").forEach((btn) => {
          btn.classList.toggle("active", btn.getAttribute("data-voice-choice") === selectedVoice);
        });
      }
      if (modePicker) {
        modePicker.querySelectorAll("[data-mode-choice]").forEach((btn) => {
          btn.classList.toggle("active", btn.getAttribute("data-mode-choice") === selectedCallMode);
        });
      }
      const modeWordEl = document.getElementById("callerBackdropWord");
      const modeChipEl = document.getElementById("topModeChip");
      const modeLabels = {
        assistant: { word: "Guide", chip: "FAST Guide" },
        tutor: { word: "Tutor", chip: "Past Papers" },
        translator: { word: "Translator", chip: "Translator" },
      };
      const meta = modeLabels[selectedCallMode] || modeLabels.assistant;
      if (modeWordEl && modeWordEl.textContent !== meta.word) modeWordEl.textContent = meta.word;
      if (modeChipEl && modeChipEl.textContent !== meta.chip) modeChipEl.textContent = meta.chip;
    }
    refreshPickerChips();

    function showAccountMsg(el, text, cls) {
      if (!el) return;
      el.textContent = text || "";
      el.classList.remove("hidden", "ok", "err");
      if (!text) { el.classList.add("hidden"); return; }
      if (cls) el.classList.add(cls);
    }

    function formatShortTime(ts) {
      const n = Number(ts || 0);
      if (!n) return "";
      try {
        const d = new Date(n);
        const sameDay = d.toDateString() === new Date().toDateString();
        return sameDay
          ? d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
          : d.toLocaleDateString([], { month: "short", day: "numeric" });
      } catch (_) {
        return "";
      }
    }

    function showChatListMode() {
      if (chatThreadView) chatThreadView.classList.add("hidden");
      if (chatListView) chatListView.classList.remove("hidden");
    }

    function showChatThreadMode() {
      if (chatListView) chatListView.classList.add("hidden");
      if (chatThreadView) chatThreadView.classList.remove("hidden");
    }

    function renderChatEmpty(msg) {
      if (!chatListHost) return;
      chatListHost.textContent = "";
      const empty = document.createElement("div");
      empty.className = "chat-empty";
      empty.textContent = msg;
      chatListHost.appendChild(empty);
    }

    function renderChatRows(items) {
      if (!chatListHost) return;
      chatListHost.textContent = "";
      if (!Array.isArray(items) || !items.length) {
        renderChatEmpty("No conversations yet. Tap Start Call to create your first chat.");
        return;
      }
      items.forEach((c, idx) => {
        const convId = String(c.id || "");
        const wrap = document.createElement("div");
        wrap.className = "chat-row-wrap";
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chat-row";
        const t = document.createElement("span");
        t.className = "chat-row-title";
        t.textContent = `#${idx + 1} · ${String(c.title || "Voice Conversation")}`;
        const p = document.createElement("span");
        p.className = "chat-row-preview";
        p.textContent = String(c.preview || "Open to view messages");
        const m = document.createElement("span");
        m.className = "chat-row-meta";
        const cnt = Number(c.message_count || 0);
        const dt = formatShortTime(c.updated_at || c.created_at);
        m.textContent = `${cnt} msg${cnt === 1 ? "" : "s"}${dt ? " · " + dt : ""}`;
        btn.appendChild(t);
        btn.appendChild(p);
        btn.appendChild(m);
        btn.addEventListener("click", () => openChatThread(convId, String(c.title || "Conversation")));

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "chat-del-btn";
        delBtn.title = "Delete chat";
        delBtn.setAttribute("aria-label", "Delete chat");
        delBtn.textContent = "🗑";
        delBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          deleteChatConversation(convId);
        });

        wrap.appendChild(btn);
        wrap.appendChild(delBtn);
        chatListHost.appendChild(wrap);
      });
    }

    async function deleteChatConversation(convId) {
      if (!convId || !AUTH_REQUIRED || !authToken) return;
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase) return;
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats/delete`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({ conversation_id: convId }),
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) return;
        if (activeConversationId === convId) activeConversationId = "";
        if (viewingConversationId === convId) {
          viewingConversationId = "";
          showChatListMode();
        }
        const q = (chatSearchInput && chatSearchInput.value || "").trim();
        loadChatConversations(q);
      } catch (_) {}
    }

    async function loadChatConversations(query = "") {
      if (!chatListHost) return;
      if (!AUTH_REQUIRED || !authToken) {
        renderChatEmpty("Sign in to view your personal conversation history.");
        return;
      }
      renderChatEmpty("Loading chats...");
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase) { renderChatEmpty("Unable to load chats right now."); return; }
        const qs = query ? `?q=${encodeURIComponent(query)}` : "";
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats${qs}`, {
          credentials: "include",
          headers: buildApiHeaders(false, authToken),
          cache: "no-store",
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) { renderChatEmpty("Unable to load chats right now."); return; }
        const data = await resp.json();
        renderChatRows(data.conversations || []);
      } catch (_) {
        renderChatEmpty("Unable to load chats right now.");
      }
    }

    async function openChatThread(convId, fallbackTitle) {
      if (!convId || !chatBubblesHost) return;
      viewingConversationId = convId;
      if (chatThreadTitle) chatThreadTitle.textContent = fallbackTitle || "Conversation";
      chatBubblesHost.textContent = "";
      const loading = document.createElement("div");
      loading.className = "chat-empty";
      loading.textContent = "Loading messages...";
      chatBubblesHost.appendChild(loading);
      showChatThreadMode();
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase || !authToken) return;
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats/messages?conversation_id=${encodeURIComponent(convId)}`, {
          credentials: "include",
          headers: buildApiHeaders(false, authToken),
          cache: "no-store",
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) {
          chatBubblesHost.textContent = "";
          const errDiv = document.createElement("div");
          errDiv.className = "chat-empty";
          errDiv.textContent = "Could not load this conversation.";
          chatBubblesHost.appendChild(errDiv);
          return;
        }
        const data = await resp.json();
        if (data.conversation && data.conversation.title && chatThreadTitle) {
          chatThreadTitle.textContent = String(data.conversation.title);
        }
        const msgs = Array.isArray(data.messages) ? data.messages : [];
        chatBubblesHost.textContent = "";
        if (!msgs.length) {
          const empty = document.createElement("div");
          empty.className = "chat-empty";
          empty.textContent = "No messages in this conversation yet.";
          chatBubblesHost.appendChild(empty);
          return;
        }
        msgs.forEach((msg) => {
          const b = document.createElement("div");
          b.className = "chat-bubble " + (msg.role === "user" ? "user" : "assistant");
          const txt = document.createElement("div");
          txt.textContent = String(msg.content || "");
          const meta = document.createElement("div");
          meta.className = "chat-bubble-meta";
          meta.textContent = (msg.role === "user" ? "You" : "Olirm") + (msg.created_at ? " · " + formatShortTime(msg.created_at) : "");
          b.appendChild(txt);
          b.appendChild(meta);
          chatBubblesHost.appendChild(b);
        });
        chatBubblesHost.scrollTop = chatBubblesHost.scrollHeight;
      } catch (_) {
        chatBubblesHost.textContent = "";
        const errDiv = document.createElement("div");
        errDiv.className = "chat-empty";
        errDiv.textContent = "Could not load this conversation.";
        chatBubblesHost.appendChild(errDiv);
      }
    }

    let resourcesManifest = null;
    let resourcesLoading = false;
    let activeResourceFolder = null;

    function formatPdfSize(kb) {
      const n = Number(kb) || 0;
      if (n >= 1024) return (n / 1024).toFixed(1) + " MB";
      return n + " KB";
    }

    function createFolderSvgIcon() {
      const ns = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(ns, "svg");
      svg.setAttribute("width", "17"); svg.setAttribute("height", "17");
      svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none");
      svg.setAttribute("stroke", "currentColor"); svg.setAttribute("stroke-width", "1.9");
      svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
      svg.setAttribute("aria-hidden", "true");
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d", "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z");
      svg.appendChild(path);
      return svg;
    }

    function buildPdfCard(fileItem, folderLabel) {
      const card = document.createElement("div"); card.className = "res-file-card";
      const title = document.createElement("div"); title.className = "res-file-title";
      title.textContent = String(fileItem.title || fileItem.file || "PDF"); card.appendChild(title);
      const meta = document.createElement("div"); meta.className = "res-file-meta";
      const info = document.createElement("span"); info.className = "res-file-info";
      info.textContent = (folderLabel ? folderLabel + " · " : "") + formatPdfSize(fileItem.size_kb); meta.appendChild(info);
      const actions = document.createElement("div"); actions.className = "res-actions";
      const href = String(fileItem.path || "");
      const openLink = document.createElement("a"); openLink.className = "res-btn res-btn-primary";
      openLink.href = href; openLink.target = "_blank"; openLink.rel = "noopener"; openLink.textContent = "Open";
      const dlLink = document.createElement("a"); dlLink.className = "res-btn";
      dlLink.href = href; dlLink.setAttribute("download", String(fileItem.file || "document.pdf")); dlLink.textContent = "Save";
      actions.appendChild(openLink); actions.appendChild(dlLink); meta.appendChild(actions); card.appendChild(meta);
      return card;
    }

    function showResourceFolders() { activeResourceFolder = null; renderResources(); }
    function openResourceFolder(folder) {
      activeResourceFolder = folder;
      if (resFolderTitle) resFolderTitle.textContent = String(folder.name || "Folder");
      renderResources();
    }

    function renderResources() {
      if (!resFolderView || !resFilesHost) return;
      if (!resourcesManifest || !Array.isArray(resourcesManifest.folders)) {
        resFolderView.textContent = "";
        const empty = document.createElement("div"); empty.className = "chat-empty";
        empty.textContent = resourcesLoading ? "Loading PDF folders..." : "No PDF library available yet.";
        resFolderView.appendChild(empty); return;
      }
      const q = (resSearchInput && resSearchInput.value || "").trim().toLowerCase();
      if (q) {
        resFolderView.classList.remove("hidden"); resFilesView.classList.add("hidden"); resFolderView.textContent = "";
        let matches = 0;
        for (const folder of resourcesManifest.folders) {
          const fname = String(folder.name || "");
          for (const f of (folder.files || [])) {
            const hay = (fname + " " + String(f.title || "") + " " + String(f.file || "")).toLowerCase();
            if (hay.includes(q)) { resFolderView.appendChild(buildPdfCard(f, fname)); matches += 1; }
          }
        }
        if (!matches) {
          const empty = document.createElement("div"); empty.className = "chat-empty";
          empty.textContent = "No PDFs match that filter."; resFolderView.appendChild(empty);
        }
        return;
      }
      if (activeResourceFolder) {
        resFolderView.classList.add("hidden"); resFilesView.classList.remove("hidden"); resFilesHost.textContent = "";
        for (const f of (activeResourceFolder.files || [])) resFilesHost.appendChild(buildPdfCard(f, ""));
        return;
      }
      resFilesView.classList.add("hidden"); resFolderView.classList.remove("hidden"); resFolderView.textContent = "";
      for (const folder of resourcesManifest.folders) {
        const card = document.createElement("button"); card.type = "button"; card.className = "res-folder-card";
        const iconWrap = document.createElement("span"); iconWrap.className = "res-folder-icon"; iconWrap.appendChild(createFolderSvgIcon()); card.appendChild(iconWrap);
        const meta = document.createElement("span"); meta.className = "res-folder-meta";
        const nm = document.createElement("span"); nm.className = "res-folder-name"; nm.textContent = String(folder.name || "Folder");
        const sub = document.createElement("span"); sub.className = "res-folder-sub"; sub.textContent = String(folder.subtitle || "");
        meta.appendChild(nm); meta.appendChild(sub); card.appendChild(meta);
        const pill = document.createElement("span"); pill.className = "res-count-pill"; pill.textContent = String((folder.files || []).length); card.appendChild(pill);
        const chev = document.createElement("span"); chev.className = "res-chev"; chev.setAttribute("aria-hidden", "true"); chev.textContent = "\u203A"; card.appendChild(chev);
        card.addEventListener("click", () => openResourceFolder(folder));
        resFolderView.appendChild(card);
      }
    }

    async function loadResourcesManifest() {
      if (resourcesManifest || resourcesLoading) { renderResources(); return; }
      resourcesLoading = true; renderResources();
      try {
        const resp = await fetch("./resources/manifest.json", { cache: "no-store" });
        if (!resp.ok) throw new Error("manifest " + resp.status);
        resourcesManifest = await resp.json();
      } catch (_) { resourcesManifest = null; }
      finally { resourcesLoading = false; renderResources(); }
    }

    function setRailActive(panelName) {
      const map = {
        chats: railHistoryBtn,
        resources: railResourcesBtn,
        design: railDesignBtn,
        voice: railVoiceBtn,
        mode: railModeBtn,
        account: railLogoutBtn,
      };
      [railResourcesBtn, railDesignBtn, railVoiceBtn, railHistoryBtn, railModeBtn, railLogoutBtn].forEach((b) => {
        if (b) b.classList.remove("active");
      });
      const activeBtn = map[panelName];
      if (activeBtn) activeBtn.classList.add("active");
    }

    function openRailPanel(panelName, focusSearch = false) {
      if (!accountPopover) return;
      if (activePanelName === panelName && !accountPopover.classList.contains("hidden") && !focusSearch) {
        toggleAccountPopover(false);
        return;
      }
      activePanelName = panelName;
      const titles = {
        chats: "CHAT HISTORY",
        resources: "PAST PAPERS & PDFS",
        design: "DESIGN",
        voice: "VOICE & SETTINGS",
        mode: "CALL MODE",
        account: "ACCOUNT",
      };
      if (drawerPanelTitle) drawerPanelTitle.textContent = titles[panelName] || "MENU";
      const isChat = panelName === "chats";
      if (panelChats) panelChats.classList.toggle("hidden", !isChat);
      if (panelResources) panelResources.classList.toggle("hidden", panelName !== "resources");
      if (panelDesign) panelDesign.classList.toggle("hidden", panelName !== "design");
      if (panelVoice) panelVoice.classList.toggle("hidden", panelName !== "voice");
      if (panelMode) panelMode.classList.toggle("hidden", panelName !== "mode");
      if (panelAccount) panelAccount.classList.toggle("hidden", panelName !== "account");

      accountPopover.classList.remove("hidden");
      if (drawerBackdrop) drawerBackdrop.classList.remove("hidden");
      setRailActive(panelName);

      if (panelName === "voice") {
        refreshPickerChips();
        if (changePwSection) {
          const isLocalPw = Boolean(currentUser && currentUser.provider === "password");
          changePwSection.classList.toggle("hidden", !isLocalPw);
        }
      } else if (panelName === "mode") {
        refreshPickerChips();
      } else if (panelName === "account") {
        if (drawerAuthActions) drawerAuthActions.classList.toggle("hidden", !AUTH_REQUIRED);
      } else if (panelName === "resources") {
        loadResourcesManifest();
      } else if (isChat) {
        showChatListMode();
        const q = (chatSearchInput && chatSearchInput.value || "").trim();
        loadChatConversations(q);
        if (focusSearch && chatSearchInput) {
          setTimeout(() => { try { chatSearchInput.focus(); } catch (_) {} }, 60);
        }
      }
    }

    function toggleAccountPopover(forceOpen) {
      if (!accountPopover) return;
      const open = typeof forceOpen === "boolean"
        ? forceOpen
        : accountPopover.classList.contains("hidden");
      if (!open) {
        accountPopover.classList.add("hidden");
        if (drawerBackdrop) drawerBackdrop.classList.add("hidden");
        activePanelName = "";
        setRailActive("");
        return;
      }
      openRailPanel(activePanelName || "chats", false);
    }

    if (railHomeBtn) railHomeBtn.addEventListener("click", (e) => { e.stopPropagation(); toggleAccountPopover(false); });
    if (railResourcesBtn) railResourcesBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("resources", false); });
    if (resBackBtn) resBackBtn.addEventListener("click", () => showResourceFolders());
    if (resSearchInput) resSearchInput.addEventListener("input", () => renderResources());
    if (railDesignBtn) railDesignBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("design", false); });
    if (railVoiceBtn) railVoiceBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("voice", false); });
    if (railHistoryBtn) railHistoryBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("chats", false); });
    if (railModeBtn) railModeBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("mode", false); });
    if (railLogoutBtn) railLogoutBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("account", false); });
    if (chatBackBtn) chatBackBtn.addEventListener("click", () => showChatListMode());
    if (chatThreadDelBtn) chatThreadDelBtn.addEventListener("click", () => { if (viewingConversationId) deleteChatConversation(viewingConversationId); });
    if (chatContinueBtn) {
      chatContinueBtn.addEventListener("click", () => {
        if (viewingConversationId) activeConversationId = viewingConversationId;
        toggleAccountPopover(false);
        if (!callLive) startCall();
      });
    }
    if (chatSearchInput) {
      chatSearchInput.addEventListener("input", () => {
        if (chatSearchTimer) clearTimeout(chatSearchTimer);
        chatSearchTimer = setTimeout(() => {
          loadChatConversations((chatSearchInput.value || "").trim());
        }, 220);
      });
    }
    if (drawerBackdrop) {
      drawerBackdrop.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleAccountPopover(false);
      });
    }
    if (drawerCloseBtn) {
      drawerCloseBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleAccountPopover(false);
      });
    }
    if (accountPopover) {
      accountPopover.addEventListener("click", (e) => e.stopPropagation());
    }
    if (voicePicker) {
      voicePicker.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-voice-choice]");
        if (!btn) return;
        const v = btn.getAttribute("data-voice-choice") || "Achernar";
        if (ALLOWED_VOICE_LIST.indexOf(v) === -1) return;
        selectedVoice = v;
        refreshPickerChips();
        saveScopedPreferences();
        syncUserPreferencesToServer();
      });
    }
    if (modePicker) {
      modePicker.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-mode-choice]");
        if (!btn) return;
        const m = btn.getAttribute("data-mode-choice") || "assistant";
        if (ALLOWED_MODE_LIST.indexOf(m) === -1) return;
        selectedCallMode = m;
        refreshPickerChips();
        saveScopedPreferences();
        syncUserPreferencesToServer();
      });
    }
    if (changePwSubmitBtn) {
      changePwSubmitBtn.addEventListener("click", async () => {
        const curPw = curPwInput ? curPwInput.value : "";
        const newPw = newPwInput ? newPwInput.value : "";
        if (!curPw || !newPw) {
          showAccountMsg(changePwMsg, "Enter both current and new password.", "err");
          return;
        }
        changePwSubmitBtn.disabled = true;
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase || !authToken) return;
          const resp = await fetch(`${edgeBase}/api/auth/change-password`, {
            method: "POST",
            credentials: "include",
            headers: buildApiHeaders(true, authToken),
            body: JSON.stringify({ current_password: curPw, new_password: newPw }),
          });
          const data = await resp.json().catch(() => ({}));
          if (!resp.ok || !data.ok) {
            showAccountMsg(changePwMsg, data.error || "Unable to update password.", "err");
          } else {
            if (curPwInput) curPwInput.value = "";
            if (newPwInput) newPwInput.value = "";
            showAccountMsg(changePwMsg, data.message || "Password updated.", "ok");
          }
        } catch (_) {
          showAccountMsg(changePwMsg, "Network error updating password.", "err");
        } finally {
          changePwSubmitBtn.disabled = false;
        }
      });
    }
    if (logoutAllBtn) {
      logoutAllBtn.addEventListener("click", async () => {
        const tok = authToken;
        toggleAccountPopover(false);
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (edgeBase && tok) {
            await fetch(`${edgeBase}/api/auth/logout-all`, {
              method: "POST",
              credentials: "include",
              headers: buildApiHeaders(false, tok),
            });
          }
        } catch (_) {}
        resetClientAccountState();
        teardownAudioAndMic("logout_all");
        showAuthScreen("login", "Signed out from all devices.", "info");
      });
    }

    // Live camera vision streaming (1 FPS 512x288 JPEG over edge WS, foreground-only)
    const camBtn = document.getElementById("camBtn");
    const camPreviewWrap = document.getElementById("camPreviewWrap");
    const camPreviewVideo = document.getElementById("camPreviewVideo");
    const camFlipBtn = document.getElementById("camFlipBtn");
    let camStream = null;
    let camInterval = null;
    let camFacing = "environment";
    const camCanvas = document.createElement("canvas");
    camCanvas.width = 512;
    camCanvas.height = 288;

    function stopCallCamera() {
      if (camInterval) { clearInterval(camInterval); camInterval = null; }
      if (camStream) {
        try { camStream.getTracks().forEach((t) => { try { t.stop(); } catch (_) {} }); } catch (_) {}
        camStream = null;
      }
      if (camPreviewVideo) camPreviewVideo.srcObject = null;
      if (camPreviewWrap) camPreviewWrap.classList.add("hidden");
      if (camBtn) {
        camBtn.classList.remove("on");
        camBtn.textContent = "Cam";
      }
    }

    function sendCameraFrame() {
      if (!camStream || !camPreviewVideo || !ws || ws.readyState !== WebSocket.OPEN) return;
      if (activeTransport !== "edge" || !callLive || document.hidden) return;
      if (camPreviewVideo.readyState < 2) return;
      try {
        const cctx = camCanvas.getContext("2d");
        if (!cctx) return;
        cctx.drawImage(camPreviewVideo, 0, 0, 512, 288);
        const dataUrl = camCanvas.toDataURL("image/jpeg", 0.62);
        const b64 = dataUrl.slice(dataUrl.indexOf(",") + 1);
        if (!b64) return;
        ws.send(JSON.stringify({
          realtimeInput: {
            video: { mimeType: "image/jpeg", data: b64 },
          },
        }));
      } catch (_) {}
    }

    async function startCallCamera() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return;
      stopCallCamera();
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: camFacing, width: { ideal: 640 }, height: { ideal: 360 } },
          audio: false,
        });
        if (!callLive || document.hidden || document.visibilityState !== "visible") {
          stream.getTracks().forEach((t) => { try { t.stop(); } catch (_) {} });
          return;
        }
        camStream = stream;
        if (camPreviewVideo) camPreviewVideo.srcObject = stream;
        if (camPreviewWrap) camPreviewWrap.classList.remove("hidden");
        if (camBtn) {
          camBtn.classList.add("on");
          camBtn.textContent = "Cam On";
        }
        camInterval = setInterval(sendCameraFrame, 1000);
        setTimeout(sendCameraFrame, 250);
      } catch (_) {
        if (statusText) statusText.textContent = "Camera permission unavailable.";
      }
    }

    if (camBtn) {
      camBtn.addEventListener("click", () => {
        if (camStream) stopCallCamera();
        else startCallCamera();
      });
    }
    if (camFlipBtn) {
      camFlipBtn.addEventListener("click", () => {
        camFacing = camFacing === "environment" ? "user" : "environment";
        if (camStream) startCallCamera();
      });
    }

    // Live conversation state: Listening -> Thinking -> Speaking
    const VOICE_STATE_LABELS = {
      listening: "Listening...",
      thinking: "Thinking...",
      speaking: "Speaking...",
      muted: "Muted",
    };
    let voiceState = "idle";
    let lastUserSpeechAt = 0;
    let userSpokeSinceTurn = false;
    let serverTurnDone = false;
    let thinkingSince = 0;
    let turnMonitorTimer = null;

    function setVoiceState(state) {
      if (state === voiceState) return;
      voiceState = state;
      if (state === "thinking") thinkingSince = Date.now();
      if (VOICE_STATE_LABELS[state]) {
        statusText.textContent = VOICE_STATE_LABELS[state];
        statusText.dataset.state = state;
      } else {
        delete statusText.dataset.state;
      }
    }

    function noteUserSpeech() {
      if (!callLive || isMuted) return;
      lastUserSpeechAt = Date.now();
      userSpokeSinceTurn = true;
      serverTurnDone = false;
      if (voiceState !== "speaking") setVoiceState("listening");
    }

    function isAgentPlaying() {
      return playbackWorkletActive || activeSources.length > 0;
    }

    function noteMicLevel(rms) {
      if (!isMuted && rms > 0.022 && !isAgentPlaying()) noteUserSpeech();
    }

    function checkSpeakingDone() {
      if (!callLive || voiceState !== "speaking") return;
      if (!isAgentPlaying() && (serverTurnDone || activeTransport === "ws")) {
        serverTurnDone = false;
        userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : "listening");
      }
    }

    function startTurnMonitor() {
      stopTurnMonitor();
      turnMonitorTimer = setInterval(() => {
        if (!callLive || isMuted) return;
        const now = Date.now();
        if (voiceState === "listening" && userSpokeSinceTurn && !isAgentPlaying() && now - lastUserSpeechAt > 360) {
          setVoiceState("thinking");
        } else if (voiceState === "thinking" && now - thinkingSince > 15000) {
          userSpokeSinceTurn = false;
          setVoiceState("listening");
        }
      }, 90);
    }

    function stopTurnMonitor() {
      if (turnMonitorTimer) { clearInterval(turnMonitorTimer); turnMonitorTimer = null; }
      voiceState = "idle";
      userSpokeSinceTurn = false;
      serverTurnDone = false;
      delete statusText.dataset.state;
    }

    if (hudTicksGroup) {
      const svgNs = "http://www.w3.org/2000/svg";
      hudTicksGroup.textContent = "";
      for (let i = 0; i < 36; i++) {
        const a = (i * 10) * Math.PI / 180;
        const r1 = i % 3 === 0 ? 102 : 106;
        const r2 = 110;
        const line = document.createElementNS(svgNs, "line");
        line.setAttribute("x1", (120 + Math.cos(a) * r1).toFixed(1));
        line.setAttribute("y1", (120 + Math.sin(a) * r1).toFixed(1));
        line.setAttribute("x2", (120 + Math.cos(a) * r2).toFixed(1));
        line.setAttribute("y2", (120 + Math.sin(a) * r2).toFixed(1));
        hudTicksGroup.appendChild(line);
      }
    }

    let ws = null;
    let micAudioCtx = null;
    let playbackAudioCtx = null;
    let analyserNode = null;
    let micStream = null;
    let micSourceNode = null;
    let workletNode = null;
    let processorNode = null;
    let playbackWorkletNode = null;
    let playbackGainNode = null;
    let playbackMediaDest = null;
    let playbackPc1 = null;
    let playbackPc2 = null;
    let playbackWorkletActive = false;
    let agentPlaybackRms = 0;
    let agentPlaybackPeakRms = 0;
    let agentPlaybackStartedAt = 0;
    let lastAgentPlaybackEndAt = 0;
    let usingMediaAudioSink = false;
    let ambientMicRms = 0.006;
    let bargeInHotFrames = 0;
    let bargeInPreRoll = [];
    const BARGE_IN_PREROLL_MAX = 8;
    let bargeInAwaitingServerInterrupt = false;
    let bargeInIgnoreUntil = 0;
    let cancelledToolCallIds = new Set();
    const playbackAudioEl = document.getElementById("nuvosPlaybackAudio");
    let silentGain = null;
    let torchTrack = null;
    let torchOn = false;
    let isMuted = false;
    let sessionReady = false;
    let manualEnd = false;
    let reconnectAttempts = 0;
    let reconnectTimer = null;
    let isReconnecting = false;
    const MAX_RECONNECTS = 2;
    let nextPlayTime = 0;
    let activeSources = [];
    let callTimer = null;
    let telemetryTimer = null;
    let startEpoch = 0;
    let audioEnergy = 0.0;
    let callLive = false;
    let callGeneration = 0;
    let activeSessionAbort = null;
    const MIC_PERM_STORAGE_KEY = "nuvos_mic_permission";
    let micPermissionState = "unknown";
    try { micPermissionState = localStorage.getItem(MIC_PERM_STORAGE_KEY) || "unknown"; } catch (_) { micPermissionState = "unknown"; }

    function setMicPermissionState(state) {
      micPermissionState = state || "unknown";
      try {
        if (micPermissionState && micPermissionState !== "unknown") {
          localStorage.setItem(MIC_PERM_STORAGE_KEY, micPermissionState);
        }
      } catch (_) {}
    }

    async function checkMicPermissionState() {
      if (navigator.permissions && navigator.permissions.query) {
        try {
          const status = await navigator.permissions.query({ name: "microphone" });
          setMicPermissionState(status.state);
          if (!status._nuvosBound) {
            status._nuvosBound = true;
            status.onchange = () => {
              setMicPermissionState(status.state);
              if (status.state === "denied") {
                teardownAudioAndMic("permission-revoked");
              }
            };
          }
          return status.state;
        } catch (_) {
          // Fallback to persisted permission state when browser omits microphone query support
        }
      }
      return micPermissionState;
    }

    function hasLiveMicStream() {
      return Boolean(
        micStream && micStream.getAudioTracks().some((t) => t.readyState === "live")
      );
    }

    function stopStreamTracks(stream) {
      if (!stream) return;
      try {
        stream.getTracks().forEach((t) => {
          try { t.enabled = false; } catch (_) {}
          try { t.stop(); } catch (_) {}
        });
      } catch (_) {}
    }

    async function acquireMicStream(gen) {
      if (hasLiveMicStream()) {
        micStream.getAudioTracks().forEach((t) => { t.enabled = !isMuted; });
        setMicPermissionState("granted");
        return micStream;
      }
      const perm = await checkMicPermissionState();
      if (perm === "denied") {
        throw new Error("Microphone permission is blocked in browser settings.");
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          channelCount: 1,
        },
      });
      if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
        stopStreamTracks(stream);
        return null;
      }
      stream.getAudioTracks().forEach((t) => {
        t.addEventListener("ended", () => {
          if (micStream === stream && !hasLiveMicStream()) {
            micStream = null;
          }
        });
      });
      micStream = stream;
      setMicPermissionState("granted");
      return stream;
    }

    checkMicPermissionState();

    function isSafeLaunchUri(rawUri) {
      const s = String(rawUri || "").trim();
      if (!s) return false;
      try {
        const u = new URL(s);
        return ["https:", "http:", "tel:", "mailto:", "sms:", "whatsapp:", "geo:"].includes(u.protocol);
      } catch (_) {
        return false;
      }
    }

    function showLaunchPill(label, uri) {
      mobActionHost.textContent = "";
      if (!uri || !isSafeLaunchUri(uri)) {
        mobActionHost.classList.add("hidden");
        return;
      }
      const a = document.createElement("a");
      a.className = "action-launch-btn";
      a.href = uri;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Tap to Open: " + (label || uri);
      mobActionHost.appendChild(a);
      mobActionHost.classList.remove("hidden");
    }

    async function toggleMobileTorch(desiredState) {
      try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return false;
        const targetOn = desiredState === "on" ? true : (desiredState === "off" ? false : !torchOn);
        if (!targetOn && torchTrack) {
          torchTrack.stop();
          torchTrack = null;
          torchOn = false;
          return true;
        }
        if (!torchTrack) {
          const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
          torchTrack = stream.getVideoTracks()[0];
        }
        await torchTrack.applyConstraints({ advanced: [{ torch: targetOn }] });
        torchOn = targetOn;
        return true;
      } catch (_) {
        return false;
      }
    }

    async function handleMobileCommand(cmd) {
      const action = cmd.action || "";
      const label = cmd.label || action;
      const uri = cmd.uri || "";
      statusText.textContent = label || "Action executed";

      if (action === "hardware") {
        const feat = (cmd.feature || "").toLowerCase();
        if (feat === "vibrate" && navigator.vibrate) {
          navigator.vibrate([180, 90, 220]);
        } else if (feat === "flashlight" || feat === "torch") {
          await toggleMobileTorch(cmd.state || "toggle");
        }
      } else if (action === "touch" && cmd.payload && cmd.payload.text && navigator.clipboard) {
        try { await navigator.clipboard.writeText(cmd.payload.text); } catch (_) {}
      }

      if (uri && isSafeLaunchUri(uri)) {
        showLaunchPill(label, uri);
        try {
          if (uri.startsWith("http")) {
            window.open(uri, "_blank", "noopener,noreferrer");
          } else {
            window.location.href = uri;
          }
        } catch (_) {}
      }

      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "mobile_action_ack", command_id: cmd.command_id || "", ok: true }));
      }
    }

    async function pushBatteryTelemetry() {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      const payload = {
        type: "mobile_telemetry",
        platform: navigator.platform || "mobile",
        torch_on: torchOn,
      };
      try {
        if (navigator.getBattery) {
          const bat = await navigator.getBattery();
          payload.battery_pct = Math.round((bat.level || 0) * 100);
          payload.charging = !!bat.charging;
        }
      } catch (_) {}
      try { ws.send(JSON.stringify(payload)); } catch (_) {}
    }

    function clearPlayback(immediate = false, preserveSpeech = false) {
      if (playbackWorkletNode) {
        try { playbackWorkletNode.port.postMessage({ type: "clear" }); } catch (_) {}
      }
      if (immediate && playbackGainNode && playbackAudioCtx) {
        try {
          const now = playbackAudioCtx.currentTime;
          playbackGainNode.gain.cancelScheduledValues(now);
          playbackGainNode.gain.setValueAtTime(playbackGainNode.gain.value, now);
          playbackGainNode.gain.linearRampToValueAtTime(0, now + 0.012);
        } catch (_) {}
      }
      playbackWorkletActive = false;
      agentPlaybackRms = 0;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      lastAgentPlaybackEndAt = (immediate && preserveSpeech) ? 0 : Date.now();
      for (const src of activeSources) {
        try { src.stop(); } catch (_) {}
      }
      activeSources = [];
      if (playbackAudioCtx) nextPlayTime = playbackAudioCtx.currentTime + 0.015;
      if (callLive) {
        serverTurnDone = false;
        if (!preserveSpeech) userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : "listening");
      }
    }

    function disconnectPlaybackNodes() {
      playbackWorkletActive = false;
      agentPlaybackRms = 0;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      usingMediaAudioSink = false;
      if (playbackWorkletNode) {
        try { playbackWorkletNode.port.postMessage({ type: "clear" }); } catch (_) {}
        try { playbackWorkletNode.port.onmessage = null; } catch (_) {}
        try { playbackWorkletNode.disconnect(); } catch (_) {}
        playbackWorkletNode = null;
      }
      if (playbackGainNode) {
        try { playbackGainNode.disconnect(); } catch (_) {}
        playbackGainNode = null;
      }
      if (playbackPc1) {
        try { playbackPc1.onicecandidate = null; } catch (_) {}
        try { playbackPc1.close(); } catch (_) {}
        playbackPc1 = null;
      }
      if (playbackPc2) {
        try { playbackPc2.onicecandidate = null; } catch (_) {}
        try { playbackPc2.ontrack = null; } catch (_) {}
        try { playbackPc2.close(); } catch (_) {}
        playbackPc2 = null;
      }
      if (playbackMediaDest) {
        playbackMediaDest = null;
      }
      if (playbackAudioEl) {
        try { playbackAudioEl.pause(); } catch (_) {}
        try { playbackAudioEl.srcObject = null; } catch (_) {}
      }
    }

    async function ensurePlaybackPipeline() {
      if (!playbackAudioCtx) return;
      if (!playbackGainNode) {
        playbackGainNode = playbackAudioCtx.createGain();
        playbackGainNode.gain.setValueAtTime(1.0, playbackAudioCtx.currentTime);
        const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
          (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
        let routedToAecSink = false;
        if (
          !isIOS &&
          playbackAudioEl &&
          typeof playbackAudioCtx.createMediaStreamDestination === "function" &&
          typeof window.RTCPeerConnection === "function"
        ) {
          try {
            playbackMediaDest = playbackAudioCtx.createMediaStreamDestination();
            playbackGainNode.connect(playbackMediaDest);
            playbackPc1 = new RTCPeerConnection({ iceServers: [] });
            playbackPc2 = new RTCPeerConnection({ iceServers: [] });
            const localPc1 = playbackPc1;
            const localPc2 = playbackPc2;
            localPc1.onicecandidate = (e) => {
              if (e && e.candidate && localPc2.signalingState !== "closed") {
                localPc2.addIceCandidate(e.candidate).catch(() => {});
              }
            };
            localPc2.onicecandidate = (e) => {
              if (e && e.candidate && localPc1.signalingState !== "closed") {
                localPc1.addIceCandidate(e.candidate).catch(() => {});
              }
            };
            const trackPromise = new Promise((resolve, reject) => {
              const tmr = setTimeout(() => reject(new Error("AEC loopback timeout")), 1500);
              localPc2.ontrack = (ev) => {
                clearTimeout(tmr);
                const stream = (ev && ev.streams && ev.streams[0]) || new MediaStream([ev.track]);
                playbackAudioEl.srcObject = stream;
                playbackAudioEl.muted = false;
                playbackAudioEl.volume = 1.0;
                playbackAudioEl.play().then(() => resolve()).catch(reject);
              };
            });
            playbackMediaDest.stream.getAudioTracks().forEach((track) => {
              localPc1.addTrack(track, playbackMediaDest.stream);
            });
            const offer = await localPc1.createOffer();
            await localPc1.setLocalDescription(offer);
            await localPc2.setRemoteDescription(offer);
            const answer = await localPc2.createAnswer();
            await localPc2.setLocalDescription(answer);
            await localPc1.setRemoteDescription(answer);
            await trackPromise;
            routedToAecSink = true;
            usingMediaAudioSink = true;
          } catch (_) {
            if (playbackPc1) { try { playbackPc1.close(); } catch (__) {} playbackPc1 = null; }
            if (playbackPc2) { try { playbackPc2.close(); } catch (__) {} playbackPc2 = null; }
            try { playbackGainNode.disconnect(); } catch (__) {}
            playbackMediaDest = null;
            if (playbackAudioEl) { try { playbackAudioEl.srcObject = null; } catch (__) {} }
            routedToAecSink = false;
            usingMediaAudioSink = false;
          }
        }
        if (!routedToAecSink) {
          playbackGainNode.connect(playbackAudioCtx.destination);
        }
      }

      if (
        !playbackWorkletNode &&
        playbackAudioCtx.audioWorklet &&
        typeof window.AudioWorkletNode === "function" &&
        INITIAL_CFG.authRequired
      ) {
        try {
          if (!playbackAudioCtx._nuvosPbWorkletLoaded) {
            await playbackAudioCtx.audioWorklet.addModule("./audio-worklet.js?v=5");
            playbackAudioCtx._nuvosPbWorkletLoaded = true;
          }
          if (!playbackAudioCtx || !playbackGainNode || document.hidden || document.visibilityState !== "visible") return;
          playbackWorkletNode = new AudioWorkletNode(playbackAudioCtx, "nuvos-playback-processor", {
            numberOfInputs: 0,
            numberOfOutputs: 1,
            outputChannelCount: [1],
          });
          playbackWorkletNode.port.onmessage = (ev) => {
            const data = ev && ev.data;
            if (!data || data.type !== "state") return;
            if (data.playing) {
              if (!playbackWorkletActive) {
                agentPlaybackStartedAt = Date.now();
              }
              playbackWorkletActive = true;
              const r = Number(data.rms);
              if (r >= 0) {
                agentPlaybackRms = r;
                if (r > 0) {
                  agentPlaybackPeakRms = Math.max(r, agentPlaybackPeakRms * 0.90);
                  audioEnergy = Math.max(audioEnergy * 0.8, Math.min(1.0, r * 4.5));
                }
              }
              if (callLive) setVoiceState("speaking");
            } else {
              playbackWorkletActive = false;
              agentPlaybackRms = 0;
              agentPlaybackStartedAt = 0;
              lastAgentPlaybackEndAt = Date.now();
              checkSpeakingDone();
            }
          };
          playbackWorkletNode.connect(playbackGainNode);
        } catch (_) {
          if (playbackWorkletNode) {
            try { playbackWorkletNode.port.onmessage = null; } catch (__) {}
            try { playbackWorkletNode.disconnect(); } catch (__) {}
            playbackWorkletNode = null;
          }
        }
      }
    }

    function resampleTo16kInt16(float32Input, inputRate) {
      const targetRate = 16000;
      const ratio = inputRate / targetRate;
      const outLen = Math.max(1, Math.floor(float32Input.length / ratio));
      const pcm16 = new Int16Array(outLen);
      for (let i = 0; i < outLen; i++) {
        const pos = i * ratio;
        const idx = Math.floor(pos);
        const frac = pos - idx;
        const s0 = float32Input[idx] || 0;
        const s1 = float32Input[Math.min(idx + 1, float32Input.length - 1)] || s0;
        const sample = Math.max(-1, Math.min(1, s0 + (s1 - s0) * frac));
        pcm16[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
      }
      return pcm16.buffer;
    }

    function playPcm24kChunk(arrayBuffer) {
      if (bargeInAwaitingServerInterrupt) {
        if (Date.now() < bargeInIgnoreUntil) return;
        bargeInAwaitingServerInterrupt = false;
        bargeInIgnoreUntil = 0;
      }
      if (!playbackAudioCtx) return;
      const view = new Int16Array(arrayBuffer);
      if (!view.length) return;
      const f32 = new Float32Array(view.length);
      let sumSq = 0;
      for (let i = 0; i < view.length; i++) {
        const v = view[i] / 32768.0;
        f32[i] = v;
        sumSq += v * v;
      }
      const chunkRms = Math.sqrt(sumSq / view.length);
      audioEnergy = Math.max(audioEnergy * 0.8, Math.min(1.0, chunkRms * 4.5));
      if (playbackGainNode && playbackAudioCtx) {
        try {
          playbackGainNode.gain.cancelScheduledValues(playbackAudioCtx.currentTime);
          playbackGainNode.gain.setValueAtTime(1.0, playbackAudioCtx.currentTime);
        } catch (_) {}
      }
      if (!isAgentPlaying()) {
        agentPlaybackStartedAt = Date.now();
      }
      agentPlaybackPeakRms = Math.max(chunkRms, agentPlaybackPeakRms * 0.92);

      if (playbackWorkletNode) {
        playbackWorkletActive = true;
        agentPlaybackRms = Math.max(agentPlaybackRms * 0.7, chunkRms);
        if (callLive) setVoiceState("speaking");
        playbackWorkletNode.port.postMessage({ type: "chunk", samples: f32.buffer }, [f32.buffer]);
        return;
      }

      // Fallback path when AudioWorklet isn't available: apply 3 ms edge fades and avoid gap injection.
      const fadeLen = Math.min(72, Math.floor(f32.length / 4));
      for (let i = 0; i < fadeLen; i++) {
        const g = i / fadeLen;
        f32[i] *= g;
        f32[f32.length - 1 - i] *= g;
      }
      const floatBuf = playbackAudioCtx.createBuffer(1, f32.length, 24000);
      floatBuf.getChannelData(0).set(f32);
      const src = playbackAudioCtx.createBufferSource();
      src.buffer = floatBuf;
      src.connect(playbackGainNode || playbackAudioCtx.destination);
      const now = playbackAudioCtx.currentTime;
      if (nextPlayTime < now) nextPlayTime = now + 0.015;
      src.start(nextPlayTime);
      nextPlayTime += floatBuf.duration;
      activeSources.push(src);
      if (callLive) setVoiceState("speaking");
      src.onended = () => {
        activeSources = activeSources.filter(s => s !== src);
        if (activeSources.length === 0) {
          agentPlaybackStartedAt = 0;
          lastAgentPlaybackEndAt = Date.now();
        }
        checkSpeakingDone();
      };
    }

    function updateTimer() {
      const sec = Math.floor((Date.now() - startEpoch) / 1000);
      const mm = String(Math.floor(sec / 60)).padStart(2, "0");
      const ss = String(sec % 60).padStart(2, "0");
      timerPill.textContent = mm + ":" + ss;
    }

    let cachedLocation = {
      timezone: (Intl.DateTimeFormat().resolvedOptions().timeZone || ""),
      local_time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    function sendUserLocationOverWs() {
      if (ws && ws.readyState === WebSocket.OPEN) {
        try { ws.send(JSON.stringify({ type: "user_location", ...cachedLocation })); } catch (_) {}
      }
    }

    function collectUserLocation(interactive = false) {
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      if (!navigator.geolocation) {
        if (interactive) sendUserLocationOverWs();
        return;
      }
      const runGeo = () => navigator.geolocation.getCurrentPosition(
        (pos) => {
          cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
          cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
          cachedLocation.denied = false;
          sendUserLocationOverWs();
        },
        () => {
          cachedLocation.denied = true;
          sendUserLocationOverWs();
        },
        { enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }
      );
      if (interactive) {
        runGeo();
      } else if (navigator.permissions && navigator.permissions.query) {
        navigator.permissions.query({ name: "geolocation" }).then((p) => {
          if (p.state === "granted") runGeo();
        }).catch(() => {});
      }
    }
    collectUserLocation(false);

    let activeTransport = "ws";
    let activeEdgeUrl = "";
    let turnUserTranscript = "";
    let turnAssistantTranscript = "";

    function saveTurnToChatHistory(uTxt, aTxt) {
      if (activeTransport !== "edge" || !activeEdgeUrl || !authToken) return;
      if (!uTxt && !aTxt) return;
      try {
        fetch(`${activeEdgeUrl}/api/chats/messages`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({
            conversation_id: activeConversationId || "",
            user_text: uTxt,
            assistant_text: aTxt,
          }),
          keepalive: true,
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && d.conversation_id) {
              activeConversationId = String(d.conversation_id);
            }
          })
          .catch(() => {});
      } catch (_) {}
    }

    function flushTurnMemoryExtraction() {
      const uTxt = turnUserTranscript.trim();
      const aTxt = turnAssistantTranscript.trim();
      turnUserTranscript = "";
      turnAssistantTranscript = "";
      saveTurnToChatHistory(uTxt, aTxt);
      if (activeTransport !== "edge" || !activeEdgeUrl || !authToken || uTxt.length < 6) return;
      try {
        fetch(`${activeEdgeUrl}/api/memory/extract`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({ user_text: uTxt, assistant_text: aTxt }),
          keepalive: true,
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && Number(d.saved_count) > 0) {
              knownMemoryCount += Number(d.saved_count);
            }
          })
          .catch(() => {});
      } catch (_) {}
    }

    function arrayBufferToBase64(buf) {
      const bytes = new Uint8Array(buf);
      let bin = "";
      const chunk = 0x8000;
      for (let i = 0; i < bytes.length; i += chunk) {
        bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
      }
      return btoa(bin);
    }

    function base64ToArrayBuffer(b64) {
      const bin = atob(b64);
      const out = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
      return out.buffer;
    }

    function collectUserLocationPromise(interactive = false) {
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      if (!navigator.geolocation) {
        return Promise.resolve({ ...cachedLocation });
      }
      return new Promise((resolve) => {
        const runGeo = () => navigator.geolocation.getCurrentPosition(
          (pos) => {
            cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
            cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
            cachedLocation.denied = false;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({ ...cachedLocation });
          },
          () => {
            cachedLocation.denied = true;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({ ...cachedLocation });
          },
          { enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }
        );
        if (interactive) {
          runGeo();
        } else if (navigator.permissions && navigator.permissions.query) {
          navigator.permissions.query({ name: "geolocation" }).then((p) => {
            if (p.state === "granted") runGeo();
            else resolve({ ...cachedLocation });
          }).catch(() => resolve({ ...cachedLocation }));
        } else {
          resolve({ ...cachedLocation });
        }
      });
    }

    async function callEdgeTool(sessionUrl, tool, args) {
      const r = await fetch(`${sessionUrl}/api/tool`, {
        method: "POST",
        credentials: "include",
        headers: buildApiHeaders(true, authToken),
        body: JSON.stringify({ tool, args: args || {}, location: cachedLocation }),
      });
      if (r.status === 401 && AUTH_REQUIRED) {
        handleExpiredSession();
        return { ok: false, error: "Please log in to continue." };
      }
      return r.json();
    }

    async function handleEdgeFunctionCalls(sessionUrl, functionCalls, targetWs) {
      const responses = [];
      for (const fc of functionCalls) {
        if (fc.id && cancelledToolCallIds.has(fc.id)) {
          cancelledToolCallIds.delete(fc.id);
          continue;
        }
        const name = fc.name || "";
        const args = fc.args || {};
        let result = { ok: false, error: "Tool unavailable" };
        try {
          if (name === "get_user_location") {
            if (!Number.isFinite(cachedLocation.lat)) {
              await collectUserLocationPromise(true);
            }
            if (Number.isFinite(cachedLocation.lat) && !cachedLocation.city) {
              const geo = await callEdgeTool(sessionUrl, "reverse_geocode", cachedLocation);
              if (geo.ok && geo.location) Object.assign(cachedLocation, geo.location);
            }
            result = { ok: Boolean(cachedLocation.lat || cachedLocation.city), location: cachedLocation };
          } else if (name === "get_live_weather") {
            if (!(args.city || "").trim() && !Number.isFinite(cachedLocation.lat)) {
              await collectUserLocationPromise(true);
            }
            result = await callEdgeTool(sessionUrl, "get_live_weather", args);
          } else if (name === "lookup_fast_nuces_guide") {
            result = await callEdgeTool(sessionUrl, "lookup_fast_nuces_guide", args);
          } else if (name === "lookup_live_info") {
            result = await callEdgeTool(sessionUrl, "lookup_live_info", args);
          } else if (name === "save_user_memory" || name === "get_user_memories" || name === "forget_user_memory") {
            result = await callEdgeTool(sessionUrl, name, args);
            if (name === "save_user_memory" && result && result.ok) {
              knownMemoryCount += 1;
            }
          }
        } catch (err) {
          result = { ok: false, error: err ? err.message : "Tool failed" };
        }
        if (fc.id && cancelledToolCallIds.has(fc.id)) {
          cancelledToolCallIds.delete(fc.id);
          continue;
        }
        responses.push({ id: fc.id, name, response: result });
      }
      if (targetWs === ws && ws && ws.readyState === WebSocket.OPEN && responses.length) {
        ws.send(JSON.stringify({ toolResponse: { functionResponses: responses } }));
      }
    }

    async function resolveEndpoint() {
      const qBackend = INITIAL_CFG.authRequired ? "" : (new URLSearchParams(location.search).get("backend") || "");
      let wsBase = (qBackend || INITIAL_CFG.backendUrl || "").trim();
      let sessionUrl = "";
      if (wsBase === "auto" || (!wsBase && location.hostname.endsWith("github.io"))) {
        try {
          const r = await fetch(`./backend.json?t=${Date.now()}`, { cache: "no-store" });
          if (r.ok) {
            const cfg = await r.json();
            const rawSessionUrl = String(cfg.session_url || "").trim().replace(new RegExp("/+$"), "");
            if (rawSessionUrl) {
              try {
                const parsedEp = new URL(rawSessionUrl);
                if (!INITIAL_CFG.authRequired || (parsedEp.protocol === "https:" && parsedEp.hostname === "kivqen.pages.dev")) {
                  sessionUrl = parsedEp.origin;
                }
              } catch (_) {}
            }
            wsBase = INITIAL_CFG.authRequired ? "" : String(cfg.backend_url || "").trim();
          }
        } catch (_) {
          wsBase = "";
        }
      }
      if (INITIAL_CFG.authRequired) {
        return { type: "edge", sessionUrl: sessionUrl || "https://kivqen.pages.dev" };
      }
      if (sessionUrl) {
        return { type: "edge", sessionUrl };
      }
      if (wsBase && wsBase !== "auto") {
        const clean = wsBase.replace(new RegExp("/+$"), "");
        if (clean.startsWith("https://")) return { type: "ws", wsUrl: "wss://" + clean.slice(8) + "/ws/mobile-call" };
        if (clean.startsWith("http://")) return { type: "ws", wsUrl: "ws://" + clean.slice(7) + "/ws/mobile-call" };
        if (clean.startsWith("wss://") || clean.startsWith("ws://")) return { type: "ws", wsUrl: clean + "/ws/mobile-call" };
      }
      if (location.hostname.endsWith("github.io")) {
        return null;
      }
      const proto = location.protocol === "https:" ? "wss:" : "ws:";
      return { type: "ws", wsUrl: `${proto}//${location.host}/ws/mobile-call` };
    }

    function transmitMicPcm(pcmBuf) {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      if (activeTransport === "edge") {
        ws.send(JSON.stringify({
          realtimeInput: {
            audio: { mimeType: "audio/pcm;rate=16000", data: arrayBufferToBase64(pcmBuf) },
          },
        }));
      } else {
        ws.send(pcmBuf);
      }
    }

    function triggerLocalBargeIn(fromVoice = true) {
      const wasTurnActive = !serverTurnDone && (isAgentPlaying() || voiceState === "speaking");
      clearPlayback(true, fromVoice);
      bargeInHotFrames = 0;
      if (wasTurnActive) {
        bargeInAwaitingServerInterrupt = true;
        bargeInIgnoreUntil = Date.now() + 800;
      }
      if (fromVoice) {
        if (bargeInPreRoll.length) {
          const frames = bargeInPreRoll;
          bargeInPreRoll = [];
          for (let i = 0; i < frames.length; i++) {
            transmitMicPcm(frames[i]);
          }
        }
        noteUserSpeech();
      }
    }

    function sendMicPcmFrame(pcmBuf, micRms) {
      if (isMuted || document.hidden) return;
      if (!sessionReady) return;
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      agentPlaybackPeakRms *= 0.94;
      if (agentPlaybackPeakRms < 0.001) agentPlaybackPeakRms = 0;
      const now = Date.now();
      const agentSpeaking = isAgentPlaying() || voiceState === "speaking";
      const inEchoTail = !agentSpeaking && lastAgentPlaybackEndAt > 0 && (now - lastAgentPlaybackEndAt < 240);
      if (agentSpeaking || inEchoTail) {
        const inAecWarmup = agentSpeaking && agentPlaybackStartedAt > 0 && (now - agentPlaybackStartedAt < 450);
        if (inAecWarmup) {
          bargeInHotFrames = 0;
          if (bargeInPreRoll.length) bargeInPreRoll = [];
          return;
        }
        const refPlayback = Math.max(agentPlaybackRms, agentPlaybackPeakRms);
        const thresh = usingMediaAudioSink
          ? Math.max(0.065, ambientMicRms * 3.8, refPlayback * 0.42)
          : Math.max(0.11, ambientMicRms * 4.5, refPlayback * 0.72);
        const neededFrames = usingMediaAudioSink ? 7 : 9;
        if (micRms >= thresh) {
          bargeInHotFrames += 1;
          bargeInPreRoll.push(pcmBuf);
          if (bargeInPreRoll.length > BARGE_IN_PREROLL_MAX) bargeInPreRoll.shift();
          if (bargeInHotFrames >= neededFrames) {
            triggerLocalBargeIn(true);
            audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, micRms * 5));
            return;
          }
          return;
        }
        bargeInHotFrames = 0;
        if (bargeInPreRoll.length) bargeInPreRoll = [];
        return;
      }
      bargeInHotFrames = 0;
      if (bargeInPreRoll.length) bargeInPreRoll = [];
      if (micRms < 0.03) {
        ambientMicRms = Math.max(0.002, Math.min(0.025, ambientMicRms * 0.96 + micRms * 0.04));
      }
      audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, micRms * 5));
      noteMicLevel(micRms);
      transmitMicPcm(pcmBuf);
    }

    function processMicSamples(input) {
      if (isMuted || document.hidden) return;
      if (!sessionReady) return;
      let sum = 0;
      for (let i = 0; i < input.length; i += 8) sum += input[i] * input[i];
      const micRms = Math.sqrt(sum / Math.max(1, input.length / 8));
      const pcmBuf = resampleTo16kInt16(input, micAudioCtx.sampleRate);
      sendMicPcmFrame(pcmBuf, micRms);
    }

    function disconnectMicNodes() {
      if (workletNode) {
        try { workletNode.port.onmessage = null; } catch (_) {}
        try { workletNode.disconnect(); } catch (_) {}
        workletNode = null;
      }
      if (processorNode) {
        try { processorNode.onaudioprocess = null; } catch (_) {}
        try { processorNode.disconnect(); } catch (_) {}
        processorNode = null;
      }
      if (micSourceNode) { try { micSourceNode.disconnect(); } catch (_) {} micSourceNode = null; }
      if (silentGain) { try { silentGain.disconnect(); } catch (_) {} silentGain = null; }
    }

    async function attachMicCapture() {
      disconnectMicNodes();
      if (!micAudioCtx || !micStream) return;
      micSourceNode = micAudioCtx.createMediaStreamSource(micStream);
      silentGain = micAudioCtx.createGain();
      silentGain.gain.setValueAtTime(0, micAudioCtx.currentTime);
      if (micAudioCtx.audioWorklet && typeof window.AudioWorkletNode === "function" && INITIAL_CFG.authRequired) {
        try {
          if (!micAudioCtx._nuvosMicWorkletLoaded) {
            await micAudioCtx.audioWorklet.addModule("./audio-worklet.js?v=5");
            micAudioCtx._nuvosMicWorkletLoaded = true;
          }
          if (!micAudioCtx || !micStream || document.hidden || document.visibilityState !== "visible") return;
          workletNode = new AudioWorkletNode(micAudioCtx, "nuvos-mic-processor");
          workletNode.port.onmessage = (ev) => {
            const data = ev && ev.data;
            if (!data) return;
            if (data.pcm) {
              sendMicPcmFrame(data.pcm, Number(data.rms || 0));
            } else {
              processMicSamples(new Float32Array(data));
            }
          };
          micSourceNode.connect(workletNode);
          workletNode.connect(silentGain);
          silentGain.connect(micAudioCtx.destination);
          return;
        } catch (_) {
          if (workletNode) {
            try { workletNode.port.onmessage = null; } catch (__) {}
            try { workletNode.disconnect(); } catch (__) {}
            workletNode = null;
          }
        }
      }
      processorNode = micAudioCtx.createScriptProcessor(1024, 1, 1);
      processorNode.onaudioprocess = (ev) => {
        processMicSamples(ev.inputBuffer.getChannelData(0));
      };
      micSourceNode.connect(processorNode);
      processorNode.connect(silentGain);
      silentGain.connect(micAudioCtx.destination);
    }

    async function fetchEdgeSession() {
      if (activeSessionAbort) {
        try { activeSessionAbort.abort(); } catch (_) {}
      }
      activeSessionAbort = window.AbortController ? new AbortController() : null;
      let sResp = null;
      let lastFetchErr = null;
      const sessionHeaders = buildApiHeaders(true, authToken);
      for (let attempt = 0; attempt < 2; attempt++) {
        try {
          const fetchOpts = {
            method: "POST",
            credentials: "include",
            headers: sessionHeaders,
            body: JSON.stringify({
              location: cachedLocation,
              voice: selectedVoice,
              mode: selectedCallMode,
            }),
          };
          if (activeSessionAbort) fetchOpts.signal = activeSessionAbort.signal;
          sResp = await fetch(`${activeEdgeUrl}/api/session`, fetchOpts);
          if (sResp.status === 401) break;
          if (sResp.ok) break;
        } catch (fetchErr) {
          if (fetchErr && fetchErr.name === "AbortError") {
            return { aborted: true };
          }
          lastFetchErr = fetchErr;
          sResp = null;
        }
        if (attempt === 0) await new Promise((r) => setTimeout(r, 250));
      }
      return { sResp, lastFetchErr };
    }

    function attemptEdgeReconnect(gen) {
      if (
        manualEnd ||
        isReconnecting ||
        reconnectAttempts >= MAX_RECONNECTS ||
        gen !== callGeneration ||
        document.hidden ||
        document.visibilityState !== "visible" ||
        !hasLiveMicStream()
      ) {
        endCall(false, "Tap Start Call to talk");
        return;
      }
      reconnectAttempts++;
      isReconnecting = true;
      sessionReady = false;
      statusText.textContent = "Reconnecting...";
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      reconnectTimer = setTimeout(async () => {
        reconnectTimer = null;
        if (
          manualEnd ||
          gen !== callGeneration ||
          document.hidden ||
          document.visibilityState !== "visible" ||
          !hasLiveMicStream()
        ) {
          return;
        }
        try {
          const sessionResult = await fetchEdgeSession();
          activeSessionAbort = null;
          if (
            manualEnd ||
            gen !== callGeneration ||
            document.hidden ||
            document.visibilityState !== "visible" ||
            (sessionResult && sessionResult.aborted)
          ) {
            return;
          }
          const sResp = sessionResult ? sessionResult.sResp : null;
          if (!sResp) throw (sessionResult && sessionResult.lastFetchErr) || new Error("Reconnect failed");
          if (sResp.status === 401 && AUTH_REQUIRED) {
            handleExpiredSession();
            return;
          }
          if (!sResp.ok) throw new Error("Reconnect failed");
          const sData = await sResp.json();
          if (!sData.ok || !sData.ws_url) throw new Error(sData.error || "Reconnect failed");
          if (typeof sData.memory_count === "number") knownMemoryCount = sData.memory_count;
          if (sData.location) Object.assign(cachedLocation, sData.location);
          openVoiceWebSocket(sData.ws_url, sData.model || "", gen, true);
        } catch (_) {
          isReconnecting = false;
          if (reconnectAttempts < MAX_RECONNECTS && !manualEnd && gen === callGeneration && !document.hidden) {
            attemptEdgeReconnect(gen);
          } else {
            endCall(false, "Connection lost. Tap Start Call to talk");
          }
        }
      }, 600);
    }

    function openVoiceWebSocket(wsUrl, edgeModel, gen, isReconnect) {
      if (ws) {
        const oldWs = ws;
        ws = null;
        oldWs.onclose = null;
        oldWs.onerror = null;
        oldWs.onmessage = null;
        try { oldWs.close(); } catch (_) {}
      }
      ws = new WebSocket(wsUrl);
      const thisWs = ws;
      cancelledToolCallIds.clear();
      thisWs.binaryType = "arraybuffer";

      thisWs.onopen = () => {
        if (ws !== thisWs) return;
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible" || !hasLiveMicStream()) {
          endCall(true, "Tap Start Call to talk", { releaseHardware: true });
          return;
        }
        if (activeTransport === "edge") {
          thisWs.send(JSON.stringify({ setup: { model: edgeModel } }));
        } else {
          thisWs.send(JSON.stringify({
            type: "start",
            token: INITIAL_CFG.token || "",
            mode: selectedMode,
            contact_name: INITIAL_CFG.contactName || "",
            purpose: INITIAL_CFG.purpose || "",
            secret: getMobileSecret(),
            location: cachedLocation,
          }));
        }

        if (!isReconnect) {
          attachMicCapture().catch(() => {});
          callLive = true;
          startBtn.classList.add("hidden");
          inCallRow.classList.remove("hidden");
          if (camBtn) {
            const showCam = activeTransport === "edge";
            camBtn.classList.toggle("hidden", !showCam);
            inCallRow.classList.toggle("has-cam", showCam);
          }
          startEpoch = Date.now();
          timerPill.textContent = "00:00";
          timerPill.classList.remove("hidden");
          if (callTimer) clearInterval(callTimer);
          callTimer = setInterval(updateTimer, 1000);
          if (activeTransport === "ws") {
            pushBatteryTelemetry();
            telemetryTimer = setInterval(pushBatteryTelemetry, 15000);
          }
        }
      };

      thisWs.onmessage = (ev) => {
        if (ws !== thisWs) return;
        if (activeTransport === "edge") {
          let msg;
          try {
            const rawText = typeof ev.data === "string"
              ? ev.data
              : new TextDecoder().decode(ev.data);
            msg = JSON.parse(rawText);
          } catch (_) {
            return;
          }
          if (msg.setupComplete) {
            sessionReady = true;
            isConnectingCall = false;
            isReconnecting = false;
            reconnectAttempts = 0;
            setVoiceState("listening");
            startTurnMonitor();
            if (!isReconnect) {
              thisWs.send(JSON.stringify({
                clientContent: {
                  turns: [{
                    role: "user",
                    parts: [{ text: "A user just connected to Olirm. Pronounce Olirm cleanly as 'Oh-lirm'. Say this exact greeting warmly and nothing else: 'Hey, I am Olirm, your FAST student AI guide. How can I help you?' Do NOT say the user's name or any other name." }],
                  }],
                  turnComplete: true,
                },
              }));
            }
            return;
          }
          if (msg.toolCallCancellation && Array.isArray(msg.toolCallCancellation.ids)) {
            for (const cid of msg.toolCallCancellation.ids) {
              if (cid) cancelledToolCallIds.add(cid);
            }
          }
          const sc = msg.serverContent;
          if (sc) {
            if (sc.interrupted) {
              bargeInAwaitingServerInterrupt = false;
              bargeInIgnoreUntil = 0;
              clearPlayback(true, Date.now() - lastUserSpeechAt < 1000);
              setVoiceState(isMuted ? "muted" : "listening");
            }
            if (sc.inputTranscription && sc.inputTranscription.text) {
              turnUserTranscript += sc.inputTranscription.text;
              noteUserSpeech();
            }
            if (sc.outputTranscription && sc.outputTranscription.text) {
              turnAssistantTranscript += sc.outputTranscription.text;
            }
            const parts = (sc.modelTurn && sc.modelTurn.parts) || [];
            for (const p of parts) {
              if (p.inlineData && p.inlineData.data) {
                playPcm24kChunk(base64ToArrayBuffer(p.inlineData.data));
              }
            }
            if (sc.turnComplete) {
              if (bargeInAwaitingServerInterrupt) {
                bargeInAwaitingServerInterrupt = false;
                bargeInIgnoreUntil = 0;
              }
              serverTurnDone = true;
              if (playbackWorkletNode) {
                try { playbackWorkletNode.port.postMessage({ type: "turnEnd" }); } catch (_) {}
              }
              checkSpeakingDone();
              flushTurnMemoryExtraction();
            }
          }
          if (msg.toolCall && Array.isArray(msg.toolCall.functionCalls)) {
            if (voiceState !== "speaking") setVoiceState("thinking");
            handleEdgeFunctionCalls(activeEdgeUrl, msg.toolCall.functionCalls, thisWs);
          }
          return;
        }

        if (typeof ev.data === "string") {
          let msg;
          try {
            msg = JSON.parse(ev.data);
          } catch (_) {
            return;
          }
          if (msg.type === "ready") {
            sessionReady = true;
            isReconnecting = false;
            reconnectAttempts = 0;
            setVoiceState("listening");
            startTurnMonitor();
          } else if (msg.type === "clear") {
            bargeInAwaitingServerInterrupt = false;
            bargeInIgnoreUntil = 0;
            clearPlayback(true, Date.now() - lastUserSpeechAt < 1000);
          } else if (msg.type === "request_location") {
            collectUserLocation(true);
          } else if (msg.type === "mobile_command") {
            handleMobileCommand(msg);
          } else if (msg.type === "mobile_confirm_prompt") {
            statusText.textContent = "Say 'Confirm' to continue";
          } else if (msg.type === "error") {
            statusText.textContent = msg.message || "Call error";
          }
        } else if (ev.data instanceof ArrayBuffer) {
          playPcm24kChunk(ev.data);
        }
      };

      let disconnected = false;
      const handleDisconnect = () => {
        if (disconnected || ws !== thisWs) return;
        disconnected = true;
        ws = null;
        thisWs.onclose = null;
        thisWs.onerror = null;
        thisWs.onmessage = null;
        if (
          activeTransport === "edge" &&
          callLive &&
          !manualEnd &&
          !isReconnecting &&
          reconnectAttempts < MAX_RECONNECTS &&
          gen === callGeneration &&
          !document.hidden &&
          document.visibilityState === "visible" &&
          hasLiveMicStream()
        ) {
          attemptEdgeReconnect(gen);
          return;
        }
        if (isReconnecting) return;
        endCall(false, sessionReady ? "Tap Start Call to talk" : "Connection issue. Tap Start Call to retry.");
      };
      thisWs.onclose = handleDisconnect;
      thisWs.onerror = () => {
        try { thisWs.close(); } catch (_) {}
        handleDisconnect();
      };
    }

    async function startCall() {
      if (callLive || isConnectingCall || document.hidden || document.visibilityState !== "visible") return;
      isConnectingCall = true;
      const gen = ++callGeneration;
      manualEnd = false;
      reconnectAttempts = 0;
      isReconnecting = false;
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      startBtn.disabled = true;
      isMuted = false;
      ambientMicRms = 0.006;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      bargeInHotFrames = 0;
      bargeInPreRoll = [];
      bargeInAwaitingServerInterrupt = false;
      bargeInIgnoreUntil = 0;
      cancelledToolCallIds.clear();
      muteBtn.classList.remove("on");
      muteBtn.textContent = "Mute";
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        statusText.textContent = "Microphone requires HTTPS on mobile browsers.";
        isConnectingCall = false;
        startBtn.disabled = false;
        return;
      }
      statusText.textContent = "Connecting...";
      sessionReady = false;
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!micAudioCtx || micAudioCtx.state === "closed") micAudioCtx = new AudioCtx();
        if (!playbackAudioCtx || playbackAudioCtx.state === "closed") {
          try {
            playbackAudioCtx = new AudioCtx({ sampleRate: 24000 });
          } catch (_) {
            playbackAudioCtx = new AudioCtx();
          }
        }
        await Promise.all([
          micAudioCtx.state === "suspended" ? micAudioCtx.resume() : Promise.resolve(),
          playbackAudioCtx.state === "suspended" ? playbackAudioCtx.resume() : Promise.resolve(),
        ]);
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        await ensurePlaybackPipeline();
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        analyserNode = micAudioCtx.createAnalyser();
        analyserNode.fftSize = 64;

        // Kick off microphone acquisition immediately inside the tap gesture,
        // in parallel with endpoint resolution and a capped location check.
        const micPromise = acquireMicStream(gen).catch((err) => ({ __micErr: err }));
        const endpointPromise = resolveEndpoint();
        const locPromise = Promise.race([
          collectUserLocationPromise(false),
          new Promise((r) => setTimeout(() => r(cachedLocation), 350)),
        ]);

        const [endpoint, _loc] = await Promise.all([endpointPromise, locPromise]);
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          const m = await micPromise;
          if (m && !m.__micErr) stopStreamTracks(m);
          startBtn.disabled = false;
          return;
        }
        if (!endpoint) {
          const m = await micPromise;
          if (m && !m.__micErr) stopStreamTracks(m);
          statusText.textContent = "Olirm server is offline right now. Try again shortly.";
          startBtn.disabled = false;
          return;
        }
        activeTransport = endpoint.type;
        activeEdgeUrl = endpoint.sessionUrl || "";

        let wsUrl = endpoint.wsUrl || "";
        let edgeModel = "";
        let stream = null;
        if (activeTransport === "edge") {
          if (AUTH_REQUIRED && !authToken) {
            const m = await micPromise;
            if (m && !m.__micErr) stopStreamTracks(m);
            showAuthScreen("login", "Please log in to continue.", "info");
            throw new Error("Please log in to continue.");
          }
          const [micResult, sessionResult] = await Promise.all([micPromise, fetchEdgeSession()]);
          activeSessionAbort = null;
          if (micResult && micResult.__micErr) {
            throw micResult.__micErr;
          }
          stream = micResult;
          if (!stream || gen !== callGeneration || document.hidden || document.visibilityState !== "visible" || (sessionResult && sessionResult.aborted)) {
            if (stream && (document.hidden || document.visibilityState !== "visible")) {
              stopStreamTracks(stream);
            }
            startBtn.disabled = false;
            return;
          }
          const sResp = sessionResult ? sessionResult.sResp : null;
          const lastFetchErr = sessionResult ? sessionResult.lastFetchErr : null;
          if (!sResp) throw lastFetchErr || new Error("Unable to reach voice server");
          if (sResp.status === 401 && AUTH_REQUIRED) {
            handleExpiredSession();
            throw new Error("Please log in to continue.");
          }
          if (!sResp.ok) throw new Error("Unable to initialize voice session");
          const sData = await sResp.json();
          if (!sData.ok || !sData.ws_url) throw new Error(sData.error || "Unable to initialize voice session");
          wsUrl = sData.ws_url;
          edgeModel = sData.model || "";
          if (typeof sData.memory_count === "number") knownMemoryCount = sData.memory_count;
          if (sData.location) Object.assign(cachedLocation, sData.location);
        } else {
          const micResult = await micPromise;
          if (micResult && micResult.__micErr) {
            throw micResult.__micErr;
          }
          stream = micResult;
          if (!stream || gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
            if (stream && (document.hidden || document.visibilityState !== "visible")) {
              stopStreamTracks(stream);
            }
            startBtn.disabled = false;
            return;
          }
        }

        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        openVoiceWebSocket(wsUrl, edgeModel, gen, false);
      } catch (err) {
        isConnectingCall = false;
        const errMsg = (err && err.message) ? err.message : "Unable to connect right now. Tap Start Call to retry.";
        const isMicErr = err && (err.name === "NotAllowedError" || err.name === "NotFoundError" || /microphone/i.test(errMsg));
        statusText.textContent = isMicErr ? ("Microphone blocked: " + errMsg) : errMsg;
        startBtn.disabled = false;
      }
    }

    function endCall(sendStop = true, endStatus = "Tap Start Call to talk", opts = {}) {
      const releaseHardware = Boolean(opts && opts.releaseHardware);
      manualEnd = true;
      isConnectingCall = false;
      isReconnecting = false;
      reconnectAttempts = 0;
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      callLive = false;
      sessionReady = false;
      isMuted = false;
      ambientMicRms = 0.006;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      bargeInHotFrames = 0;
      bargeInPreRoll = [];
      bargeInAwaitingServerInterrupt = false;
      bargeInIgnoreUntil = 0;
      cancelledToolCallIds.clear();
      flushTurnMemoryExtraction();
      activeConversationId = "";
      if (activeSessionAbort) {
        try { activeSessionAbort.abort(); } catch (_) {}
        activeSessionAbort = null;
      }
      clearPlayback();
      stopCallCamera();
      if (callTimer) { clearInterval(callTimer); callTimer = null; }
      stopTurnMonitor();
      if (telemetryTimer) { clearInterval(telemetryTimer); telemetryTimer = null; }
      if (torchTrack) { try { torchTrack.stop(); } catch (_) {} torchTrack = null; torchOn = false; }
      disconnectMicNodes();
      disconnectPlaybackNodes();
      if (analyserNode) { try { analyserNode.disconnect(); } catch (_) {} analyserNode = null; }
      if (ws) {
        const closingWs = ws;
        ws = null;
        closingWs.onclose = null;
        closingWs.onerror = null;
        closingWs.onmessage = null;
        if (sendStop && activeTransport === "ws" && closingWs.readyState === WebSocket.OPEN) {
          try { closingWs.send(JSON.stringify({ type: "stop" })); } catch (_) {}
        }
        try { closingWs.close(); } catch (_) {}
      }
      if (releaseHardware) {
        stopStreamTracks(micStream);
        micStream = null;
        if (micAudioCtx) {
          const ctxToClose = micAudioCtx;
          micAudioCtx = null;
          try {
            ctxToClose.suspend().catch(() => {});
            ctxToClose.close().catch(() => {});
          } catch (_) {}
        }
        if (playbackAudioCtx) {
          const ctxToClose = playbackAudioCtx;
          playbackAudioCtx = null;
          try {
            ctxToClose.suspend().catch(() => {});
            ctxToClose.close().catch(() => {});
          } catch (_) {}
        }
      } else {
        if (micStream) {
          try { micStream.getAudioTracks().forEach((t) => { t.enabled = false; }); } catch (_) {}
        }
        if (micAudioCtx && micAudioCtx.state === "running") {
          try { micAudioCtx.suspend().catch(() => {}); } catch (_) {}
        }
        if (playbackAudioCtx && playbackAudioCtx.state === "running") {
          try { playbackAudioCtx.suspend().catch(() => {}); } catch (_) {}
        }
      }
      try {
        if (window.speechSynthesis && window.speechSynthesis.speaking) {
          window.speechSynthesis.cancel();
        }
      } catch (_) {}
      inCallRow.classList.add("hidden");
      startBtn.classList.remove("hidden");
      startBtn.disabled = false;
      muteBtn.classList.remove("on");
      muteBtn.textContent = "Mute";
      timerPill.classList.add("hidden");
      statusText.textContent = endStatus || "Tap Start Call to talk";
    }

    function teardownAudioAndMic(_reason) {
      callGeneration++;
      endCall(true, "Tap Start Call to talk", { releaseHardware: true });
    }

    document.addEventListener("visibilitychange", () => {
      if (document.hidden || document.visibilityState !== "visible") {
        teardownAudioAndMic("visibilitychange");
      }
      // Strictly never auto-resume when returning to foreground.
    });
    window.addEventListener("pagehide", () => teardownAudioAndMic("pagehide"));
    window.addEventListener("beforeunload", () => teardownAudioAndMic("beforeunload"));
    window.addEventListener("freeze", () => teardownAudioAndMic("freeze"));

    startBtn.addEventListener("click", startCall);
    hangupBtn.addEventListener("click", () => endCall(true));
    muteBtn.addEventListener("click", () => {
      isMuted = !isMuted;
      muteBtn.classList.toggle("on", isMuted);
      muteBtn.textContent = isMuted ? "Unmute" : "Mute";
      if (callLive) {
        userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : (isAgentPlaying() ? "speaking" : "listening"));
      }
    });
    interruptBtn.addEventListener("click", () => triggerLocalBargeIn(false));

    const AUTH_REQUIRED = Boolean(INITIAL_CFG.authRequired);
    const TOKEN_STORAGE_KEY = "nuvos_auth_token";
    const USER_STORAGE_KEY = "nuvos_auth_user";
    const CSRF_STORAGE_KEY = "kivqen_csrf_token";
    const authShell = document.getElementById("authShell");
    const appShell = document.getElementById("appShell");
    const authChecking = document.getElementById("authChecking");
    const loginPane = document.getElementById("loginPane");
    const signupPane = document.getElementById("signupPane");
    const resetRequestPane = document.getElementById("resetRequestPane");
    const resetConfirmPane = document.getElementById("resetConfirmPane");
    const switchToSignupLink = document.getElementById("switchToSignupLink");
    const switchToLoginLink = document.getElementById("switchToLoginLink");
    const forgotPwLink = document.getElementById("forgotPwLink");
    const backToLoginFromReqLink = document.getElementById("backToLoginFromReqLink");
    const backToLoginFromConfLink = document.getElementById("backToLoginFromConfLink");
    const loginForm = document.getElementById("loginForm");
    const signupForm = document.getElementById("signupForm");
    const resetRequestForm = document.getElementById("resetRequestForm");
    const resetConfirmForm = document.getElementById("resetConfirmForm");
    const loginIdInput = document.getElementById("loginIdInput");
    const loginPasswordInput = document.getElementById("loginPasswordInput");
    const signupNameInput = document.getElementById("signupNameInput");
    const signupIdInput = document.getElementById("signupIdInput");
    const signupPasswordInput = document.getElementById("signupPasswordInput");
    const signupConfirmInput = document.getElementById("signupConfirmInput");
    const resetLoginIdInput = document.getElementById("resetLoginIdInput");
    const resetNewPwInput = document.getElementById("resetNewPwInput");
    const resetConfirmPwInput = document.getElementById("resetConfirmPwInput");
    const loginSubmitBtn = document.getElementById("loginSubmitBtn");
    const signupSubmitBtn = document.getElementById("signupSubmitBtn");
    const resetRequestSubmitBtn = document.getElementById("resetRequestSubmitBtn");
    const resetConfirmSubmitBtn = document.getElementById("resetConfirmSubmitBtn");
    const authMessage = document.getElementById("authMessage");
    const signupMessage = document.getElementById("signupMessage");
    const resetRequestMessage = document.getElementById("resetRequestMessage");
    const resetConfirmMessage = document.getElementById("resetConfirmMessage");
    const logoutBtn = document.getElementById("logoutBtn");
    const googleLoginBtn = document.getElementById("googleLoginBtn");
    const googleSignupBtn = document.getElementById("googleSignupBtn");
    const appleLoginBtn = document.getElementById("appleLoginBtn");
    const appleSignupBtn = document.getElementById("appleSignupBtn");

    let authToken = "";
    try { authToken = localStorage.getItem(TOKEN_STORAGE_KEY) || ""; } catch (_) { authToken = ""; }
    let csrfToken = "";
    try { csrfToken = localStorage.getItem(CSRF_STORAGE_KEY) || ""; } catch (_) { csrfToken = ""; }
    let pendingResetToken = "";
    let currentUser = null;
    let currentAuthPane = "login";
    let authEdgeBase = "";
    let oauthProviders = { google: { enabled: false, client_id: "" }, apple: { enabled: false, client_id: "" } };

    function setStoredCsrf(val) {
      csrfToken = String(val || "").trim();
      try {
        if (csrfToken) localStorage.setItem(CSRF_STORAGE_KEY, csrfToken);
        else localStorage.removeItem(CSRF_STORAGE_KEY);
      } catch (_) {}
    }

    function buildApiHeaders(withJson = false, tokOverride = null) {
      const headers = {};
      if (withJson) headers["Content-Type"] = "application/json";
      const tok = tokOverride === null ? authToken : tokOverride;
      if (tok) headers["Authorization"] = "Bearer " + tok;
      if (csrfToken) headers["X-CSRF-Token"] = csrfToken;
      return headers;
    }

    function setStoredToken(token) {
      authToken = token || "";
      try {
        if (authToken) localStorage.setItem(TOKEN_STORAGE_KEY, authToken);
        else {
          localStorage.removeItem(TOKEN_STORAGE_KEY);
          localStorage.removeItem(USER_STORAGE_KEY);
          localStorage.removeItem(CSRF_STORAGE_KEY);
          csrfToken = "";
        }
      } catch (_) {}
    }

    function setStoredUser(user) {
      try {
        if (user) localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
        else localStorage.removeItem(USER_STORAGE_KEY);
      } catch (_) {}
    }

    function getStoredUser() {
      try {
        const raw = localStorage.getItem(USER_STORAGE_KEY) || "";
        return raw ? JSON.parse(raw) : null;
      } catch (_) {
        return null;
      }
    }

    function showAuthBanner(el, text, kind = "error") {
      if (!el) return;
      if (!text) {
        el.textContent = "";
        el.classList.add("hidden");
        el.classList.remove("error", "info");
        return;
      }
      el.textContent = text;
      el.classList.remove("hidden", "error", "info");
      el.classList.add(kind === "info" ? "info" : "error");
    }

    function switchAuthPane(pane) {
      const allowed = ["login", "signup", "reset_request", "reset_confirm"];
      currentAuthPane = allowed.includes(pane) ? pane : "login";
      if (authChecking) authChecking.classList.add("hidden");
      if (loginPane) loginPane.classList.toggle("hidden", currentAuthPane !== "login");
      if (signupPane) signupPane.classList.toggle("hidden", currentAuthPane !== "signup");
      if (resetRequestPane) resetRequestPane.classList.toggle("hidden", currentAuthPane !== "reset_request");
      if (resetConfirmPane) resetConfirmPane.classList.toggle("hidden", currentAuthPane !== "reset_confirm");
      showAuthBanner(authMessage, "");
      showAuthBanner(signupMessage, "");
      showAuthBanner(resetRequestMessage, "");
      showAuthBanner(resetConfirmMessage, "");
    }

    function showAuthScreen(pane = "login", bannerMsg = "", bannerKind = "info") {
      if (appShell) appShell.classList.add("hidden");
      if (authShell) authShell.classList.remove("hidden");
      switchAuthPane(pane);
      const targetEl =
        pane === "signup"
          ? signupMessage
          : pane === "reset_request"
          ? resetRequestMessage
          : pane === "reset_confirm"
          ? resetConfirmMessage
          : authMessage;
      if (bannerMsg) showAuthBanner(targetEl, bannerMsg, bannerKind);
    }

    function handleExpiredSession() {
      resetClientAccountState();
      teardownAudioAndMic("session-expired");
      showAuthScreen("login", "Please log in to continue.", "info");
    }

    function enterApp(user, serverPrefs) {
      currentUser = user || null;
      if (user) setStoredUser(user);
      if (serverPrefs) {
        applyUserPreferences(serverPrefs, user && user.id);
      } else if (user && user.id) {
        const cachedPrefs = loadScopedPreferences(user.id);
        if (cachedPrefs) {
          applyUserPreferences(cachedPrefs, user.id);
        } else {
          applyDesignTheme("light", false);
          selectedVoice = "Achernar";
          selectedCallMode = "assistant";
          refreshPickerChips();
        }
      }
      if (authChecking) authChecking.classList.add("hidden");
      if (authShell) authShell.classList.add("hidden");
      if (appShell) appShell.classList.remove("hidden");
      if (drawerAuthActions) {
        drawerAuthActions.classList.toggle("hidden", !AUTH_REQUIRED);
      }
      if (railLogoutBtn) {
        railLogoutBtn.classList.toggle("hidden", !AUTH_REQUIRED);
      }
      if (!callLive && !isConnectingCall && statusText) {
        statusText.textContent = "Tap Start Call to talk";
      }
    }

    function fetchWithTimeout(url, opts = {}, timeoutMs = 4500) {
      if (!window.AbortController) return fetch(url, opts);
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), timeoutMs);
      return fetch(url, { ...opts, signal: ctrl.signal }).finally(() => clearTimeout(timer));
    }

    let edgeBaseRefreshStarted = false;
    async function ensureAuthEdgeBase() {
      if (authEdgeBase) return authEdgeBase;
      if (AUTH_REQUIRED) {
        authEdgeBase = "https://kivqen.pages.dev";
        if (!edgeBaseRefreshStarted) {
          edgeBaseRefreshStarted = true;
          fetchWithTimeout(`./backend.json?t=${Date.now()}`, { cache: "no-store" }, 2000)
            .then((r) => (r.ok ? r.json() : null))
            .then((cfg) => {
              if (cfg && cfg.session_url) {
                try {
                  const parsed = new URL(String(cfg.session_url).trim());
                  if (parsed.protocol === "https:" && parsed.hostname === "kivqen.pages.dev") {
                    authEdgeBase = parsed.origin;
                  }
                } catch (_) {}
              }
            })
            .catch(() => {});
        }
        return authEdgeBase;
      }
      const ep = await resolveEndpoint();
      if (ep && ep.type === "edge" && ep.sessionUrl) {
        authEdgeBase = ep.sessionUrl;
        return authEdgeBase;
      }
      return "";
    }

    async function loadOAuthProviders(edgeBase) {
      if (!edgeBase) return;
      for (let attempt = 0; attempt < 2; attempt++) {
        try {
          const r = await fetchWithTimeout(`${edgeBase}/api/auth/providers`, { cache: "no-store" }, 4000);
          if (r.ok) {
            const data = await r.json();
            if (data.google) oauthProviders.google = data.google;
            if (data.apple) oauthProviders.apple = data.apple;
            const showApple = Boolean(data.apple && data.apple.enabled);
            if (appleLoginBtn) appleLoginBtn.classList.toggle("hidden", !showApple);
            if (appleSignupBtn) appleSignupBtn.classList.toggle("hidden", !showApple);
            return;
          }
        } catch (_) {}
        if (attempt === 0) await new Promise((res) => setTimeout(res, 300));
      }
    }

    let socialAuthInFlight = false;
    function resetSocialButtons() {
      socialAuthInFlight = false;
      [googleLoginBtn, googleSignupBtn, appleLoginBtn, appleSignupBtn].forEach((b) => {
        if (!b) return;
        b.disabled = false;
        b.style.opacity = "";
      });
    }

    async function handleSocialAuthClick(providerName) {
      if (socialAuthInFlight) return;
      const bannerEl = currentAuthPane === "signup" ? signupMessage : authMessage;
      showAuthBanner(bannerEl, "");
      const edgeBase = await ensureAuthEdgeBase();
      if (!edgeBase) {
        showAuthBanner(bannerEl, "Authentication server is unreachable right now.", "error");
        return;
      }
      if (providerName === "apple") {
        if (!oauthProviders.apple || !oauthProviders.apple.enabled) {
          await loadOAuthProviders(edgeBase);
        }
        if (!oauthProviders.apple || !oauthProviders.apple.enabled) {
          showAuthBanner(
            bannerEl,
            "Apple Sign-In is not connected yet. Please use your Login ID and password.",
            "info"
          );
          return;
        }
      }
      socialAuthInFlight = true;
      [googleLoginBtn, googleSignupBtn, appleLoginBtn, appleSignupBtn].forEach((b) => {
        if (!b) return;
        b.disabled = true;
        b.style.opacity = "0.7";
      });
      teardownAudioAndMic("oauth-redirect");
      const returnTo = location.origin + location.pathname;
      const prov = oauthProviders[providerName] || {};
      const startPath = prov.start_url || `/api/auth/${providerName}/start`;
      const dest = `${edgeBase}${startPath}?return_to=${encodeURIComponent(returnTo)}`;
      window.location.assign(dest);
    }

    document.querySelectorAll("[data-pw-target]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = document.getElementById(btn.getAttribute("data-pw-target") || "");
        if (!target) return;
        const hidden = target.type === "password";
        target.type = hidden ? "text" : "password";
        btn.textContent = hidden ? "Hide" : "Show";
      });
    });

    if (switchToSignupLink) {
      switchToSignupLink.addEventListener("click", () => switchAuthPane("signup"));
    }
    if (switchToLoginLink) {
      switchToLoginLink.addEventListener("click", () => switchAuthPane("login"));
    }
    if (forgotPwLink) {
      forgotPwLink.addEventListener("click", () => switchAuthPane("reset_request"));
    }
    if (backToLoginFromReqLink) {
      backToLoginFromReqLink.addEventListener("click", () => switchAuthPane("login"));
    }
    if (backToLoginFromConfLink) {
      backToLoginFromConfLink.addEventListener("click", () => {
        pendingResetToken = "";
        switchAuthPane("login");
      });
    }
    if (googleLoginBtn) googleLoginBtn.addEventListener("click", () => handleSocialAuthClick("google"));
    if (googleSignupBtn) googleSignupBtn.addEventListener("click", () => handleSocialAuthClick("google"));
    if (appleLoginBtn) appleLoginBtn.addEventListener("click", () => handleSocialAuthClick("apple"));
    if (appleSignupBtn) appleSignupBtn.addEventListener("click", () => handleSocialAuthClick("apple"));

    if (loginForm) {
      loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(authMessage, "");
        const loginId = (loginIdInput.value || "").trim();
        const password = loginPasswordInput.value || "";
        if (!loginId || !password) {
          showAuthBanner(authMessage, "Please enter your login ID and password.", "error");
          return;
        }
        loginSubmitBtn.disabled = true;
        loginSubmitBtn.textContent = "Logging in...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach login server.");
          const res = await fetch(`${edgeBase}/api/auth/login`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ login_id: loginId, password }),
          });
          const data = await res.json();
          if (!res.ok || !data.ok || !data.token) {
            showAuthBanner(authMessage, data.error || "Incorrect login ID or password. Please try again.", "error");
            return;
          }
          setStoredToken(data.token);
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          loginPasswordInput.value = "";
          enterApp(data.user, data.preferences);
        } catch (err) {
          showAuthBanner(authMessage, err.message || "Unable to log in right now.", "error");
        } finally {
          loginSubmitBtn.disabled = false;
          loginSubmitBtn.textContent = "Log In";
        }
      });
    }

    const rpwReqLen = document.getElementById("rpwReqLen");
    const rpwReqUpper = document.getElementById("rpwReqUpper");
    const rpwReqLower = document.getElementById("rpwReqLower");
    const rpwReqSpecial = document.getElementById("rpwReqSpecial");

    function updateResetPasswordChecklist() {
      const val = resetNewPwInput ? resetNewPwInput.value || "" : "";
      const c = checkStrongPassword(val);
      if (rpwReqLen) rpwReqLen.classList.toggle("met", c.len);
      if (rpwReqUpper) rpwReqUpper.classList.toggle("met", c.upper);
      if (rpwReqLower) rpwReqLower.classList.toggle("met", c.lower);
      if (rpwReqSpecial) rpwReqSpecial.classList.toggle("met", c.special);
      return c.len && c.upper && c.lower && c.special;
    }
    if (resetNewPwInput) {
      resetNewPwInput.addEventListener("input", updateResetPasswordChecklist);
    }

    if (resetRequestForm) {
      resetRequestForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(resetRequestMessage, "");
        const loginId = (resetLoginIdInput && resetLoginIdInput.value || "").trim();
        if (!loginId || loginId.length < 3) {
          showAuthBanner(resetRequestMessage, "Please enter your email or Login ID.", "error");
          return;
        }
        resetRequestSubmitBtn.disabled = true;
        resetRequestSubmitBtn.textContent = "Sending...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach server.");
          const res = await fetch(`${edgeBase}/api/auth/password-reset/request`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ login_id: loginId }),
          });
          const data = await res.json().catch(() => ({}));
          showAuthBanner(
            resetRequestMessage,
            data.message || "If an account exists for that email or login ID, a password reset link has been prepared.",
            res.ok ? "info" : "error"
          );
        } catch (err) {
          showAuthBanner(resetRequestMessage, err.message || "Unable to send reset request right now.", "error");
        } finally {
          resetRequestSubmitBtn.disabled = false;
          resetRequestSubmitBtn.textContent = "Send Reset Link";
        }
      });
    }

    if (resetConfirmForm) {
      resetConfirmForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(resetConfirmMessage, "");
        const newPw = resetNewPwInput ? resetNewPwInput.value || "" : "";
        const confirmPw = resetConfirmPwInput ? resetConfirmPwInput.value || "" : "";
        if (!pendingResetToken) {
          showAuthBanner(resetConfirmMessage, "Reset link is missing or expired.", "error");
          return;
        }
        if (!updateResetPasswordChecklist()) {
          showAuthBanner(
            resetConfirmMessage,
            "Password must be at least 8 characters with 1 uppercase letter, 1 lowercase letter, and 1 special character.",
            "error"
          );
          return;
        }
        if (newPw !== confirmPw) {
          showAuthBanner(resetConfirmMessage, "Passwords do not match.", "error");
          return;
        }
        resetConfirmSubmitBtn.disabled = true;
        resetConfirmSubmitBtn.textContent = "Updating...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach server.");
          const res = await fetch(`${edgeBase}/api/auth/password-reset/confirm`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ token: pendingResetToken, new_password: newPw }),
          });
          const data = await res.json().catch(() => ({}));
          if (!res.ok || !data.ok) {
            showAuthBanner(resetConfirmMessage, data.error || "Reset link is invalid or expired.", "error");
            return;
          }
          pendingResetToken = "";
          if (resetNewPwInput) resetNewPwInput.value = "";
          if (resetConfirmPwInput) resetConfirmPwInput.value = "";
          updateResetPasswordChecklist();
          setStoredToken("");
          showAuthScreen("login", data.message || "Password updated. Please log in.", "info");
        } catch (err) {
          showAuthBanner(resetConfirmMessage, err.message || "Unable to update password right now.", "error");
        } finally {
          resetConfirmSubmitBtn.disabled = false;
          resetConfirmSubmitBtn.textContent = "Update Password";
        }
      });
    }

    const pwReqLen = document.getElementById("pwReqLen");
    const pwReqUpper = document.getElementById("pwReqUpper");
    const pwReqLower = document.getElementById("pwReqLower");
    const pwReqSpecial = document.getElementById("pwReqSpecial");

    function checkStrongPassword(pw) {
      const s = String(pw || "");
      return {
        len: s.length >= 8 && s.length <= 128,
        upper: /[A-Z]/.test(s),
        lower: /[a-z]/.test(s),
        special: /[^A-Za-z0-9]/.test(s),
      };
    }

    function updatePasswordChecklist() {
      const val = signupPasswordInput ? signupPasswordInput.value || "" : "";
      const c = checkStrongPassword(val);
      if (pwReqLen) pwReqLen.classList.toggle("met", c.len);
      if (pwReqUpper) pwReqUpper.classList.toggle("met", c.upper);
      if (pwReqLower) pwReqLower.classList.toggle("met", c.lower);
      if (pwReqSpecial) pwReqSpecial.classList.toggle("met", c.special);
      return c.len && c.upper && c.lower && c.special;
    }

    if (signupPasswordInput) {
      signupPasswordInput.addEventListener("input", updatePasswordChecklist);
    }

    if (signupForm) {
      signupForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(signupMessage, "");
        const fullName = (signupNameInput.value || "").trim();
        const loginId = (signupIdInput.value || "").trim();
        const password = signupPasswordInput.value || "";
        const confirmPw = signupConfirmInput.value || "";
        if (!fullName) {
          showAuthBanner(signupMessage, "Please enter your full name.", "error");
          return;
        }
        if (!loginId || loginId.length < 3) {
          showAuthBanner(signupMessage, "Please enter a valid email or Login ID (at least 3 characters).", "error");
          return;
        }
        if (!updatePasswordChecklist()) {
          showAuthBanner(
            signupMessage,
            "Password must be at least 8 characters with 1 uppercase letter, 1 lowercase letter, and 1 special character.",
            "error"
          );
          return;
        }
        if (password !== confirmPw) {
          showAuthBanner(signupMessage, "Passwords do not match.", "error");
          return;
        }
        signupSubmitBtn.disabled = true;
        signupSubmitBtn.textContent = "Creating account...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach signup server.");
          const res = await fetch(`${edgeBase}/api/auth/signup`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ full_name: fullName, login_id: loginId, password }),
          });
          const data = await res.json();
          if (!res.ok || !data.ok || !data.token) {
            showAuthBanner(signupMessage, data.error || "Unable to create account.", "error");
            return;
          }
          setStoredToken(data.token);
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          signupPasswordInput.value = "";
          signupConfirmInput.value = "";
          updatePasswordChecklist();
          enterApp(data.user, data.preferences);
        } catch (err) {
          showAuthBanner(signupMessage, err.message || "Unable to sign up right now.", "error");
        } finally {
          signupSubmitBtn.disabled = false;
          signupSubmitBtn.textContent = "Create Account";
        }
      });
    }

    if (logoutBtn) {
      logoutBtn.addEventListener("click", async () => {
        const tok = authToken;
        toggleAccountPopover(false);
        resetClientAccountState();
        teardownAudioAndMic("logout");
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (edgeBase && tok) {
            await fetchWithTimeout(`${edgeBase}/api/auth/logout`, {
              method: "POST",
              credentials: "include",
              headers: buildApiHeaders(false, tok),
            }, 4000);
          }
        } catch (_) {}
        showAuthScreen("login", "You have logged out.", "info");
      });
    }

    function consumeAuthHashParams() {
      const rawHash = String(location.hash || "").replace(/^#/, "");
      if (!rawHash) return { error: "", resetToken: "", hadFreshToken: false };
      const params = new URLSearchParams(rawHash);
      const hashToken = params.get("auth_token") || "";
      const hashError = params.get("auth_error") || "";
      const hashReset = params.get("reset_token") || "";
      if (hashToken || hashError || hashReset) {
        try {
          history.replaceState(null, "", location.pathname + location.search);
        } catch (_) {
          location.hash = "";
        }
      }
      if (hashToken) {
        setStoredToken(hashToken);
      }
      return { error: hashError, resetToken: hashReset, hadFreshToken: Boolean(hashToken) };
    }

    function hydrateSessionInBackground(edgeBase, expectedToken) {
      if (!edgeBase || !expectedToken) return;
      fetchWithTimeout(`${edgeBase}/api/auth/me`, {
        credentials: "include",
        headers: { "Authorization": "Bearer " + expectedToken },
        cache: "no-store",
      }, 4500)
        .then(async (res) => {
          if (authToken !== expectedToken) return;
          if (res.status === 401) {
            handleExpiredSession();
            return;
          }
          if (res.ok) {
            const data = await res.json();
            if (authToken !== expectedToken) return;
            if (data.csrf_token) setStoredCsrf(data.csrf_token);
            if (data.ok && data.user) {
              currentUser = data.user;
              setStoredUser(data.user);
              if (data.preferences) applyUserPreferences(data.preferences, data.user.id);
            }
          }
        })
        .catch(() => {});
    }

    function checkCookieSessionInBackground(edgeBase) {
      if (!edgeBase || !AUTH_REQUIRED || authToken) return;
      fetchWithTimeout(`${edgeBase}/api/auth/me`, {
        credentials: "include",
        cache: "no-store",
      }, 3500)
        .then(async (res) => {
          if (authToken || !res.ok) return;
          const data = await res.json();
          if (authToken) return;
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          if (data.ok && data.user) {
            enterApp(data.user, data.preferences);
          }
        })
        .catch(() => {});
    }

    function runAuthGate() {
      resetSocialButtons();
      if (!AUTH_REQUIRED) {
        enterApp(null);
        return;
      }
      const hashResult = consumeAuthHashParams();
      if (hashResult.resetToken) {
        pendingResetToken = hashResult.resetToken;
        showAuthScreen("reset_confirm");
        return;
      }
      // Compute edge base synchronously so Frame 0 renders immediately with ZERO blocking awaits or spinner lag
      const edgeBase = authEdgeBase || "https://kivqen.pages.dev";
      ensureAuthEdgeBase().then((eb) => loadOAuthProviders(eb || edgeBase)).catch(() => {});

      // Instant optimistic entry for returning signed-in users AND fresh OAuth returns (validate silently in background)
      if (authToken) {
        enterApp(getStoredUser());
        hydrateSessionInBackground(edgeBase, authToken);
        return;
      }

      // Instant login screen for signed-out visitors (check cookie session silently in background)
      if (hashResult.error) {
        showAuthScreen("login", hashResult.error, "error");
      } else {
        showAuthScreen("login");
      }
      checkCookieSessionInBackground(edgeBase);
    }

    window.addEventListener("pageshow", (ev) => {
      resetSocialButtons();
      const hr = consumeAuthHashParams();
      if (hr.hadFreshToken || hr.error || hr.resetToken) {
        if (hr.hadFreshToken && authToken) {
          ensureAuthEdgeBase().then((eb) => {
            enterApp(getStoredUser());
            hydrateSessionInBackground(eb, authToken);
          });
          return;
        }
        if (hr.resetToken) {
          pendingResetToken = hr.resetToken;
          showAuthScreen("reset_confirm");
          return;
        }
        if (hr.error) {
          showAuthScreen("login", hr.error, "error");
          return;
        }
      }
      const bothHidden =
        authShell &&
        appShell &&
        authShell.classList.contains("hidden") &&
        appShell.classList.contains("hidden");
      if (ev.persisted || bothHidden) {
        runAuthGate();
      }
    });

    window.addEventListener("hashchange", () => {
      const hr = consumeAuthHashParams();
      if (hr.hadFreshToken && authToken) {
        ensureAuthEdgeBase().then((eb) => {
          enterApp(getStoredUser());
          hydrateSessionInBackground(eb, authToken);
        });
        return;
      }
      if (hr.resetToken) {
        pendingResetToken = hr.resetToken;
        showAuthScreen("reset_confirm");
        return;
      }
      if (hr.error) {
        showAuthScreen("login", hr.error, "error");
      }
    });

    runAuthGate();

    (function handleQuickPopup() {
      const orbWrap = document.getElementById("orbWrap");
      let orbDownX = 0, orbDownY = 0;
      if (orbWrap) {
        orbWrap.addEventListener("pointerdown", (e) => { orbDownX = e.clientX; orbDownY = e.clientY; });
        orbWrap.addEventListener("pointerup", (e) => {
          if (!callLive && Math.hypot(e.clientX - orbDownX, e.clientY - orbDownY) < 8) {
            startCall();
          }
        });
      }
    })();

    // Reactive Live Audio Waveform Renderer
    (function initVoiceWaveform() {
      const waveCanvas = document.getElementById("voiceWaveCanvas");
      if (!waveCanvas) return;
      const ctx = waveCanvas.getContext("2d");
      if (!ctx) return;
      const bars = 36;
      let phase = 0;

      function drawWave() {
        requestAnimationFrame(drawWave);
        const w = waveCanvas.width;
        const h = waveCanvas.height;
        ctx.clearRect(0, 0, w, h);

        const pal = THEME_ORB_PALETTES[activeTheme] || THEME_ORB_PALETTES.light;
        const grad = ctx.createLinearGradient(0, 0, w, 0);
        grad.addColorStop(0, pal.waveFrom);
        grad.addColorStop(0.5, pal.waveTo);
        grad.addColorStop(1, pal.waveFrom);
        ctx.fillStyle = grad;

        phase += callLive ? (0.09 + audioEnergy * 0.16) : 0.032;
        const gap = w / bars;
        const barW = Math.max(2.6, gap * 0.48);
        const midY = h * 0.5;
        const amp = callLive ? (0.18 + Math.min(1, audioEnergy * 1.15) * 0.82) : 0.16;

        for (let i = 0; i < bars; i++) {
          const norm = (i / (bars - 1)) * 2 - 1;
          const envelope = Math.max(0.22, 1 - norm * norm * 0.78);
          const wave = Math.sin(phase + i * 0.46) * 0.5 + Math.cos(phase * 0.65 - i * 0.28) * 0.5;
          const barH = Math.max(4, (4 + (h - 10) * amp * envelope * (0.45 + 0.55 * Math.abs(wave))));
          const x = i * gap + (gap - barW) * 0.5;
          const y = midY - barH * 0.5;
          ctx.beginPath();
          if (ctx.roundRect) {
            ctx.roundRect(x, y, barW, barH, barW * 0.5);
          } else {
            ctx.rect(x, y, barW, barH);
          }
          ctx.fill();
        }
      }
      drawWave();
    })();

    // Studio-Shaded Audio-Reactive Glossy 3D Olirm Jelly Mascot (synced to Theme & Call Mode)
    (function initCall3DCore() {
      const canvas = document.getElementById("nuvosCall3dCanvas");
      if (!canvas) return;
      const ctx2d = canvas.getContext("2d");
      if (!ctx2d) return;

      const W = 268, H = 240;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
      ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);

      const JELLY_PALS = {
        light:    { hi: "#bce8ff", mid: "#1b76ff", deep: "#0b3ab8", rim: "#7dd3fc", pHi: "#76b9ff", pMid: "#1256e8", pDark: "#08298c" },
        sunset:   { hi: "#fff4b0", mid: "#f7a40a", deep: "#b84404", rim: "#fde047", pHi: "#ffd66b", pMid: "#dc6e04", pDark: "#8c3303" },
        mint:     { hi: "#e8ff9c", mid: "#28d422", deep: "#0d741c", rim: "#bef264", pHi: "#9ef86a", pMid: "#19a628", pDark: "#0a5719" },
        aurora:   { hi: "#efe0ff", mid: "#8245f8", deep: "#4214a4", rim: "#d8b4fe", pHi: "#c39bff", pMid: "#6529dc", pDark: "#311075" },
        cosmic:   { hi: "#efe0ff", mid: "#7c3aed", deep: "#3b0764", rim: "#d8b4fe", pHi: "#c39bff", pMid: "#6d28d9", pDark: "#2e1065" },
        pink:     { hi: "#ffd6dd", mid: "#f3274d", deep: "#9c092d", rim: "#fda4af", pHi: "#ff889d", pMid: "#d9163c", pDark: "#7b0722" },
        wine:     { hi: "#ffd6dd", mid: "#e11d48", deep: "#881337", rim: "#fda4af", pHi: "#ff889d", pMid: "#be123c", pDark: "#6b0a26" },
        ocean:    { hi: "#cbfff2", mid: "#0bb5a0", deep: "#06625c", rim: "#99f6e4", pHi: "#72f0dc", pMid: "#088f82", pDark: "#044a46" },
        midnight: { hi: "#d1fae5", mid: "#10b981", deep: "#065f46", rim: "#6ee7b7", pHi: "#6ee7b7", pMid: "#059669", pDark: "#064e3b" },
        gold:     { hi: "#fef9c3", mid: "#f59e0b", deep: "#9a3412", rim: "#fde047", pHi: "#fde68a", pMid: "#d97706", pDark: "#7c2d12" },
      };

      function jellySphere(x, y, r, pal, alpha) {
        ctx2d.save();
        ctx2d.globalAlpha = alpha === undefined ? 0.94 : alpha;
        const g = ctx2d.createRadialGradient(x - r * 0.28, y - r * 0.30, r * 0.08, x + r * 0.08, y + r * 0.12, r * 1.06);
        g.addColorStop(0, pal.hi);
        g.addColorStop(0.32, pal.mid);
        g.addColorStop(0.82, pal.deep);
        g.addColorStop(1, pal.rim);
        ctx2d.fillStyle = g;
        ctx2d.beginPath();
        ctx2d.arc(x, y, r, 0, Math.PI * 2);
        ctx2d.fill();

        ctx2d.strokeStyle = "rgba(255,255,255,0.58)";
        ctx2d.lineWidth = Math.max(1.8, r * 0.032);
        ctx2d.beginPath();
        ctx2d.arc(x, y, r * 0.985, 0, Math.PI * 2);
        ctx2d.stroke();

        ctx2d.save();
        ctx2d.translate(x - r * 0.40, y - r * 0.42);
        ctx2d.rotate(-0.6);
        ctx2d.fillStyle = "rgba(255,255,255,0.82)";
        ctx2d.beginPath();
        ctx2d.ellipse(0, 0, r * 0.24, r * 0.10, 0, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();

        ctx2d.fillStyle = "rgba(255,255,255,0.86)";
        ctx2d.beginPath();
        ctx2d.arc(x - r * 0.60, y - r * 0.14, r * 0.055, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();
      }

      function glossRoundRect(x, y, w, h, rad, pal) {
        ctx2d.save();
        ctx2d.beginPath();
        ctx2d.moveTo(x + rad, y);
        ctx2d.arcTo(x + w, y, x + w, y + h, rad);
        ctx2d.arcTo(x + w, y + h, x, y + h, rad);
        ctx2d.arcTo(x, y + h, x, y, rad);
        ctx2d.arcTo(x, y, x + w, y, rad);
        ctx2d.closePath();
        const g = ctx2d.createLinearGradient(x, y, x + w, y + h);
        g.addColorStop(0, pal.pHi);
        g.addColorStop(0.45, pal.pMid);
        g.addColorStop(1, pal.pDark);
        ctx2d.fillStyle = g;
        ctx2d.fill();
        ctx2d.strokeStyle = "rgba(255,255,255,0.58)";
        ctx2d.lineWidth = 2;
        ctx2d.stroke();
        ctx2d.fillStyle = "rgba(255,255,255,0.68)";
        ctx2d.beginPath();
        ctx2d.ellipse(x + w * 0.36, y + h * 0.20, Math.max(2, w * 0.22), Math.max(1.5, h * 0.08), -0.15, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();
      }

      function drawEyes(r, lx, ly, blink) {
        const sep = r * 0.30;
        const ey = -r * 0.05 + ly * r * 0.12;
        const ex = lx * r * 0.16;
        const rx = r * 0.125;
        const ry = Math.max(r * 0.025, r * 0.185 * (1 - blink * 0.92));
        [-1, 1].forEach((side) => {
          const cx = ex + side * sep;
          ctx2d.save();
          ctx2d.translate(cx, ey);
          ctx2d.fillStyle = "rgba(0,0,0,0.14)";
          ctx2d.beginPath();
          ctx2d.ellipse(0, ry * 0.08, rx * 1.16, ry * 1.12, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.fillStyle = "#06080d";
          ctx2d.beginPath();
          ctx2d.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
          ctx2d.fill();
          if (blink < 0.72) {
            ctx2d.fillStyle = "#ffffff";
            ctx2d.beginPath();
            ctx2d.ellipse(-rx * 0.28, -ry * 0.32, rx * 0.33, Math.max(1.2, ry * 0.25), -0.35, 0, Math.PI * 2);
            ctx2d.fill();
            ctx2d.fillStyle = "rgba(255,255,255,0.75)";
            ctx2d.beginPath();
            ctx2d.arc(rx * 0.28, ry * 0.32, Math.max(0.8, rx * 0.14), 0, Math.PI * 2);
            ctx2d.fill();
          }
          ctx2d.restore();
        });
      }

      let pointerX = W / 2, pointerY = H / 2, tilt = 0, squish = 0, phase = 0, elapsed = 0, blink = 0, nextBlink = 2.5;
      const wrap = document.getElementById("orbWrap");
      if (wrap) {
        wrap.addEventListener("pointerdown", () => { squish = 1.05; });
      }
      window.addEventListener("pointermove", (e) => {
        if (!wrap) return;
        const rect = wrap.getBoundingClientRect();
        pointerX = e.clientX - rect.left;
        pointerY = e.clientY - rect.top;
        tilt = Math.max(-0.16, Math.min(0.16, ((e.clientX - (rect.left + rect.width / 2)) / 360) * 0.18));
      });

      function renderFrame() {
        requestAnimationFrame(renderFrame);
        if (document.hidden || (appShell && appShell.classList.contains("hidden"))) return;
        elapsed += 0.016;
        phase += 0.24;
        squish *= 0.90;
        audioEnergy *= 0.90;
        if (elapsed > nextBlink) {
          const bp = (elapsed - nextBlink) / 0.16;
          if (bp < 1) blink = Math.sin(bp * Math.PI);
          else { blink = 0; nextBlink = elapsed + 2.4 + Math.random() * 2.8; }
        }

        const pal = JELLY_PALS[activeTheme] || JELLY_PALS.light;
        const r = 68 * (1 + (callLive ? audioEnergy * 0.14 : 0));
        const cx = W / 2;
        const cy = H / 2 - 4 + Math.sin(elapsed * 2.2) * 5;
        const lx = Math.max(-1, Math.min(1, (pointerX - cx) / 180));
        const ly = Math.max(-1, Math.min(1, (pointerY - cy) / 180));
        const wob = Math.sin(phase) * squish * 0.10 + (callLive ? Math.sin(elapsed * 10) * audioEnergy * 0.08 : 0);

        ctx2d.clearRect(0, 0, W, H);

        // Soft grounded shadow ellipse
        ctx2d.save();
        ctx2d.translate(cx, H / 2 + 82);
        ctx2d.scale(1, 0.24);
        const sg = ctx2d.createRadialGradient(0, 0, 8, 0, 0, 74);
        sg.addColorStop(0, "rgba(10, 22, 42, 0.22)");
        sg.addColorStop(1, "rgba(10, 22, 42, 0)");
        ctx2d.fillStyle = sg;
        ctx2d.beginPath();
        ctx2d.arc(0, 0, 74, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();

        // Voice-reactive expanding halo pulse when call is live
        if (callLive || audioEnergy > 0.05) {
          const pulse = (elapsed * 1.4) % 1;
          ctx2d.save();
          ctx2d.strokeStyle = "rgba(255,255,255," + ((1 - pulse) * (0.45 + audioEnergy * 0.45)).toFixed(2) + ")";
          ctx2d.lineWidth = 4;
          ctx2d.beginPath();
          ctx2d.arc(cx, cy, r * (1.05 + pulse * (0.55 + audioEnergy * 0.35)), 0, Math.PI * 2);
          ctx2d.stroke();
          ctx2d.restore();
        }

        ctx2d.save();
        ctx2d.translate(cx, cy);
        ctx2d.rotate(tilt * 0.65);
        ctx2d.scale(1 + wob, 1 - wob);

        if (selectedCallMode === "tutor") {
          // Magnifying glass handle behind ring
          ctx2d.save();
          ctx2d.rotate(-0.56);
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.34;
          ctx2d.beginPath(); ctx2d.moveTo(0, r * 0.96); ctx2d.lineTo(0, r * 1.72); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.26;
          ctx2d.beginPath(); ctx2d.moveTo(0, r * 0.96); ctx2d.lineTo(0, r * 1.72); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(0, 0, r * 0.95, pal, 0.90);
          drawEyes(r * 0.94, lx, ly, blink);
          ctx2d.save();
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.24;
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.07, 0, Math.PI * 2); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.17;
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.07, 0, Math.PI * 2); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255,0.8)"; ctx2d.lineWidth = 3.5; ctx2d.lineCap = "round";
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.09, Math.PI * 1.1, Math.PI * 1.52); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(Math.cos(elapsed * 1.4) * r * 1.32, -r * 0.80, r * 0.11, pal, 0.94);
        } else if (selectedCallMode === "translator") {
          // Handle + animated soundwave arcs + megaphone cone
          ctx2d.save();
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.24;
          ctx2d.beginPath(); ctx2d.moveTo(r * 0.30, r * 0.36); ctx2d.lineTo(r * 0.12, r * 1.14); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.18;
          ctx2d.beginPath(); ctx2d.moveTo(r * 0.30, r * 0.36); ctx2d.lineTo(r * 0.12, r * 1.14); ctx2d.stroke();
          const wp = (elapsed * (callLive ? 2.6 : 1.4)) % 1;
          for (let i = 0; i < 2; i++) {
            const p = (wp + i * 0.5) % 1;
            ctx2d.strokeStyle = "rgba(255,255,255," + ((1 - p) * 0.78).toFixed(2) + ")";
            ctx2d.lineWidth = 4;
            ctx2d.beginPath();
            ctx2d.arc(r * 1.24, -r * 0.24, r * (0.28 + p * 0.55), -0.78, 0.58);
            ctx2d.stroke();
          }
          ctx2d.restore();
          ctx2d.save();
          ctx2d.rotate(-0.22);
          ctx2d.beginPath();
          ctx2d.moveTo(r * 0.08, -r * 0.34);
          ctx2d.lineTo(r * 1.18, -r * 0.72);
          ctx2d.quadraticCurveTo(r * 1.40, 0, r * 1.18, r * 0.68);
          ctx2d.lineTo(r * 0.08, r * 0.32);
          ctx2d.closePath();
          const mg = ctx2d.createLinearGradient(0, -r * 0.6, r * 0.4, r * 0.6);
          mg.addColorStop(0, pal.hi); mg.addColorStop(0.38, pal.mid); mg.addColorStop(1, pal.deep);
          ctx2d.fillStyle = mg; ctx2d.fill();
          ctx2d.strokeStyle = "rgba(255,255,255,0.6)"; ctx2d.lineWidth = 2.5; ctx2d.stroke();
          ctx2d.fillStyle = pal.pDark;
          ctx2d.beginPath(); ctx2d.ellipse(r * 1.18, -r * 0.02, r * 0.22, r * 0.69, 0, 0, Math.PI * 2); ctx2d.fill();
          ctx2d.strokeStyle = "rgba(255,255,255,0.75)"; ctx2d.lineWidth = 2.5; ctx2d.stroke();
          ctx2d.restore();
          jellySphere(-r * 0.10, r * 0.04, r * 0.92, pal, 0.95);
          ctx2d.save(); ctx2d.translate(-r * 0.10, r * 0.04); drawEyes(r * 0.90, lx, ly, blink); ctx2d.restore();
        } else {
          // Support Headphones + Curved Boom Mic
          ctx2d.save();
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.28;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.04, Math.PI * 1.96); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.21;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.05, Math.PI * 1.95); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255,0.78)"; ctx2d.lineWidth = 4;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.06, r * 1.21, Math.PI * 1.22, Math.PI * 1.72); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(0, 0, r, pal, 0.94);
          drawEyes(r, lx, ly, blink);
          glossRoundRect(-r * 1.30, -r * 0.34, r * 0.42, r * 0.72, r * 0.20, pal);
          glossRoundRect(r * 0.88, -r * 0.34, r * 0.42, r * 0.72, r * 0.20, pal);
          ctx2d.save();
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.14;
          ctx2d.beginPath(); ctx2d.moveTo(r * 1.04, r * 0.24); ctx2d.quadraticCurveTo(r * 0.94, r * 0.68, r * 0.30, r * 0.62); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pHi; ctx2d.lineWidth = r * 0.08;
          ctx2d.beginPath(); ctx2d.moveTo(r * 1.04, r * 0.22); ctx2d.quadraticCurveTo(r * 0.94, r * 0.65, r * 0.30, r * 0.59); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(r * 0.24, r * 0.60, r * 0.145, pal, 0.98);
        }

        ctx2d.restore();
      }
      renderFrame();
    })();

    (function initThemeAmbientArt() {
      const ambCanvas = document.getElementById("themeAmbientCanvas");
      if (!ambCanvas || !ambCanvas.getContext) return;
      const ctx = ambCanvas.getContext("2d");
      let w = 0, h = 0, dpr = 1, t = 0;

      function resize() {
        dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        w = window.innerWidth || document.documentElement.clientWidth || 390;
        h = window.innerHeight || document.documentElement.clientHeight || 844;
        ambCanvas.width = Math.max(1, Math.floor(w * dpr));
        ambCanvas.height = Math.max(1, Math.floor(h * dpr));
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      resize();
      window.addEventListener("resize", resize);

      // Deterministic PRNG so layout looks balanced on every load
      let seed = 1337;
      function rand() {
        seed = (seed * 16807) % 2147483647;
        return (seed - 1) / 2147483646;
      }

      const items = [];
      for (let i = 0; i < 42; i++) {
        items.push({
          x: rand(),
          y: rand(),
          size: 4 + rand() * 14,
          speed: 0.00018 + rand() * 0.00055,
          drift: (rand() - 0.5) * 0.00032,
          phase: rand() * Math.PI * 2,
          rot: rand() * Math.PI * 2,
          rotSpd: (rand() - 0.5) * 0.022,
          kind: Math.floor(rand() * 3),
          edgeBias: i % 5 !== 0,
        });
      }

      const stars = [];
      for (let i = 0; i < 72; i++) {
        stars.push({
          x: rand(),
          y: rand(),
          r: 0.7 + rand() * 2.1,
          phase: rand() * Math.PI * 2,
          spd: 0.015 + rand() * 0.035,
        });
      }

      const shooters = [];
      const ripples = [
        { x: 0.14, y: 0.24, r: 0.0, max: 110, spd: 0.45 },
        { x: 0.86, y: 0.72, r: 45, max: 120, spd: 0.38 },
        { x: 0.82, y: 0.20, r: 80, max: 95, spd: 0.32 },
        { x: 0.18, y: 0.78, r: 20, max: 105, spd: 0.41 },
      ];

      const nodes = [];
      for (let i = 0; i < 24; i++) {
        const side = i % 2 === 0 ? rand() * 0.30 : 0.70 + rand() * 0.30;
        nodes.push({
          x: side,
          y: rand(),
          vx: (rand() - 0.5) * 0.00025,
          vy: (rand() - 0.5) * 0.00025,
          r: 2 + rand() * 2.5,
        });
      }

      function edgeX(normX, avoidCenter) {
        if (!avoidCenter || w < 640) return normX * w;
        if (normX > 0.34 && normX < 0.66) {
          return normX < 0.5 ? (normX - 0.18) * w : (normX + 0.18) * w;
        }
        return normX * w;
      }

      function drawSparkle(x, y, r, color, alpha, rot) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot || 0);
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        for (let i = 0; i < 4; i++) {
          const a = (i * Math.PI) / 2;
          ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
          const a2 = a + Math.PI / 4;
          ctx.lineTo(Math.cos(a2) * (r * 0.22), Math.sin(a2) * (r * 0.22));
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }

      function drawHexagon(x, y, r, rot, stroke, alpha, lineW) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.strokeStyle = stroke;
        ctx.globalAlpha = alpha;
        ctx.lineWidth = lineW || 1.2;
        ctx.beginPath();
        for (let i = 0; i < 6; i++) {
          const a = (i * Math.PI) / 3;
          const px = Math.cos(a) * r, py = Math.sin(a) * r;
          if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        }
        ctx.closePath();
        ctx.stroke();
        ctx.restore();
      }

      function drawPetal(x, y, size, rot, color, alpha) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.moveTo(0, -size * 0.5);
        ctx.bezierCurveTo(size * 0.65, -size * 0.35, size * 0.55, size * 0.48, 0, size * 0.6);
        ctx.bezierCurveTo(-size * 0.55, size * 0.48, -size * 0.65, -size * 0.35, 0, -size * 0.5);
        ctx.fill();
        ctx.restore();
      }

      function drawLeaf(x, y, size, rot, color, alpha) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.moveTo(0, -size);
        ctx.quadraticCurveTo(size * 0.72, -size * 0.1, 0, size);
        ctx.quadraticCurveTo(-size * 0.72, -size * 0.1, 0, -size);
        ctx.fill();
        ctx.strokeStyle = color;
        ctx.globalAlpha = Math.min(1, alpha * 1.4);
        ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(0, -size * 0.8);
        ctx.lineTo(0, size * 0.85);
        ctx.stroke();
        ctx.restore();
      }

      function drawMoon(x, y, r, color, alpha, rot) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.arc(0, 0, r, 0.25 * Math.PI, 1.75 * Math.PI, false);
        ctx.arc(r * 0.36, 0, r * 0.82, 1.68 * Math.PI, 0.32 * Math.PI, true);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }

      function drawCornerArcs(color, alpha, rads) {
        ctx.save();
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.2;
        const corners = [[0, 0], [w, 0], [0, h], [w, h]];
        corners.forEach(([cx, cy]) => {
          rads.forEach((r, idx) => {
            ctx.globalAlpha = alpha * (1 - idx * 0.22);
            ctx.beginPath();
            ctx.arc(cx, cy, r + Math.sin(t * 0.5 + idx) * 6, 0, Math.PI * 2);
            ctx.stroke();
          });
        });
        ctx.restore();
      }

      function drawWaveBand(baseY, amp, freq, spd, color, alpha) {
        ctx.save();
        ctx.fillStyle = color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.moveTo(0, h);
        for (let x = 0; x <= w + 24; x += 24) {
          const y = baseY + Math.sin(x * freq + t * spd) * amp + Math.cos(x * freq * 0.55 - t * spd * 0.7) * (amp * 0.45);
          ctx.lineTo(x, y);
        }
        ctx.lineTo(w, h);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }

      function renderAmbient() {
        requestAnimationFrame(renderAmbient);
        if (document.hidden) return;
        const energyBoost = typeof audioEnergy === "number" ? audioEnergy * 0.6 : 0;
        t += 0.014 + energyBoost * 0.03;
        ctx.clearRect(0, 0, w, h);

        const theme = typeof activeTheme === "string" ? activeTheme : "light";

        if (theme === "pink") {
          drawCornerArcs("#ec4899", 0.14, [90, 150, 215]);
          // Floating pastel bokeh orbs
          items.slice(0, 10).forEach((it, idx) => {
            const x = edgeX(it.x, true) + Math.sin(t * 0.55 + it.phase) * 18;
            const y = ((it.y * h + t * 8 * (idx % 2 === 0 ? 1 : -0.6)) % (h + 120) + h + 120) % (h + 120) - 60;
            const grad = ctx.createRadialGradient(x, y, 2, x, y, it.size * 3.8);
            grad.addColorStop(0, idx % 2 === 0 ? "rgba(244,114,182,0.22)" : "rgba(251,113,133,0.18)");
            grad.addColorStop(1, "rgba(244,114,182,0)");
            ctx.fillStyle = grad;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.arc(x, y, it.size * 3.8, 0, Math.PI * 2);
            ctx.fill();
          });
          // Soft bottom rose wave silhouette
          drawWaveBand(h * 0.87, 16, 0.005, 0.85, "#fbcfe8", 0.24);
          drawWaveBand(h * 0.92, 12, 0.007, -0.7, "#f9a8d4", 0.20);
          // Tumbling cherry-blossom petals
          const petalCols = ["#f472b6", "#fb7185", "#f9a8d4"];
          items.slice(0, 26).forEach((it) => {
            it.y = (it.y + it.speed * 1.15) % 1.08;
            it.x = (it.x + it.drift + Math.sin(t * 0.9 + it.phase) * 0.00035 + 1) % 1;
            it.rot += it.rotSpd;
            const x = it.x * w;
            const y = (it.y - 0.04) * h;
            drawPetal(x, y, it.size * 1.15, it.rot, petalCols[it.kind], 0.34);
          });
          // Twinkling 4-point rose-gold sparkles
          stars.slice(0, 22).forEach((s) => {
            const tw = 0.22 + 0.58 * Math.pow(0.5 + 0.5 * Math.sin(t * 2.1 + s.phase), 2);
            drawSparkle(edgeX(s.x, true), s.y * h, 4.5 + s.r * 3.2, "#ec4899", tw * 0.55, t * 0.25 + s.phase);
          });
        } else if (theme === "light") {
          // Subtle architectural blueprint dot grid
          ctx.fillStyle = "rgba(37, 99, 235, 0.11)";
          const step = w < 640 ? 42 : 52;
          ctx.globalAlpha = 1;
          for (let gx = 26; gx < w; gx += step) {
            for (let gy = 26; gy < h; gy += step) {
              const dist = Math.hypot(gx - w / 2, gy - h / 2);
              if (dist < Math.min(w, h) * 0.24) continue;
              ctx.fillRect(gx, gy, 1.8, 1.8);
            }
          }
          // Edge neural constellation network
          nodes.forEach((n) => {
            n.x += n.vx;
            n.y += n.vy;
            if (n.x < 0.02 || n.x > 0.98) n.vx *= -1;
            if (n.y < 0.03 || n.y > 0.97) n.vy *= -1;
          });
          ctx.strokeStyle = "#2563eb";
          ctx.lineWidth = 1;
          for (let i = 0; i < nodes.length; i++) {
            for (let j = i + 1; j < nodes.length; j++) {
              const d = Math.hypot((nodes[i].x - nodes[j].x) * w, (nodes[i].y - nodes[j].y) * h);
              if (d < 155) {
                ctx.globalAlpha = (1 - d / 155) * 0.18;
                ctx.beginPath();
                ctx.moveTo(nodes[i].x * w, nodes[i].y * h);
                ctx.lineTo(nodes[j].x * w, nodes[j].y * h);
                ctx.stroke();
              }
            }
            ctx.fillStyle = i % 2 === 0 ? "#2563eb" : "#0891b2";
            ctx.globalAlpha = 0.26;
            ctx.beginPath();
            ctx.arc(nodes[i].x * w, nodes[i].y * h, nodes[i].r, 0, Math.PI * 2);
            ctx.fill();
          }
          // Floating geometric glass hexagons & rings
          drawCornerArcs("#2563eb", 0.10, [110, 185]);
          items.slice(0, 10).forEach((it, idx) => {
            const x = edgeX(it.x, true) + Math.sin(t * 0.45 + it.phase) * 14;
            const y = it.y * h + Math.cos(t * 0.35 + it.phase) * 16;
            if (idx % 2 === 0) {
              drawHexagon(x, y, it.size * 1.9, t * 0.12 + it.phase, "#2563eb", 0.16, 1.2);
            } else {
              ctx.strokeStyle = "#0891b2";
              ctx.globalAlpha = 0.14;
              ctx.lineWidth = 1.4;
              ctx.beginPath();
              ctx.arc(x, y, it.size * 1.7, 0, Math.PI * 2);
              ctx.stroke();
            }
          });
        } else if (theme === "cosmic") {
          // Nebula glow clouds
          const neb = [
            [w * 0.15, h * 0.22, 220, "rgba(139,92,246,0.16)"],
            [w * 0.86, h * 0.28, 200, "rgba(34,211,238,0.13)"],
            [w * 0.80, h * 0.82, 240, "rgba(245,158,11,0.10)"],
            [w * 0.20, h * 0.80, 210, "rgba(168,85,247,0.14)"],
          ];
          neb.forEach(([nx, ny, nr, col]) => {
            const g = ctx.createRadialGradient(nx, ny, 8, nx, ny, nr);
            g.addColorStop(0, col);
            g.addColorStop(1, "rgba(0,0,0,0)");
            ctx.globalAlpha = 1;
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(nx, ny, nr, 0, Math.PI * 2);
            ctx.fill();
          });
          drawCornerArcs("#a855f7", 0.14, [130, 220]);
          // Twinkling starfield
          stars.forEach((s, idx) => {
            const tw = 0.25 + 0.75 * Math.pow(0.5 + 0.5 * Math.sin(t * 1.8 * s.spd * 30 + s.phase), 2);
            ctx.fillStyle = idx % 7 === 0 ? "#fde68a" : (idx % 5 === 0 ? "#67e8f9" : "#f5f3ff");
            ctx.globalAlpha = tw * 0.78;
            ctx.beginPath();
            ctx.arc(s.x * w, s.y * h, s.r, 0, Math.PI * 2);
            ctx.fill();
            if (idx % 9 === 0) {
              drawSparkle(s.x * w, s.y * h, 5 + s.r * 2.5, "#c4b5fd", tw * 0.55, 0);
            }
          });
          // Occasional shooting stars
          if (shooters.length < 2 && Math.random() < 0.008) {
            shooters.push({ x: Math.random() * w * 0.7, y: Math.random() * h * 0.45, vx: 6.5 + Math.random() * 4, vy: 3.2 + Math.random() * 2, life: 1 });
          }
          for (let i = shooters.length - 1; i >= 0; i--) {
            const sh = shooters[i];
            sh.x += sh.vx; sh.y += sh.vy; sh.life -= 0.022;
            if (sh.life <= 0) { shooters.splice(i, 1); continue; }
            const sg = ctx.createLinearGradient(sh.x, sh.y, sh.x - sh.vx * 11, sh.y - sh.vy * 11);
            sg.addColorStop(0, "rgba(255,255,255," + (sh.life * 0.85).toFixed(2) + ")");
            sg.addColorStop(1, "rgba(168,85,247,0)");
            ctx.strokeStyle = sg;
            ctx.lineWidth = 2;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.moveTo(sh.x, sh.y);
            ctx.lineTo(sh.x - sh.vx * 11, sh.y - sh.vy * 11);
            ctx.stroke();
          }
        } else if (theme === "aurora") {
          // Flowing northern-lights ribbons
          const ribbons = [
            { y: h * 0.14, amp: 26, freq: 0.0042, spd: 0.7, col: "rgba(236,72,153,0.14)", lw: 52 },
            { y: h * 0.22, amp: 32, freq: 0.0036, spd: -0.55, col: "rgba(139,92,246,0.13)", lw: 60 },
            { y: h * 0.82, amp: 24, freq: 0.0048, spd: 0.62, col: "rgba(56,189,248,0.14)", lw: 54 },
            { y: h * 0.89, amp: 20, freq: 0.0055, spd: -0.8, col: "rgba(168,85,247,0.12)", lw: 42 },
          ];
          ribbons.forEach((rb) => {
            ctx.save();
            ctx.strokeStyle = rb.col;
            ctx.lineWidth = rb.lw;
            ctx.lineCap = "round";
            ctx.globalAlpha = 1;
            ctx.beginPath();
            for (let x = -20; x <= w + 20; x += 28) {
              const y = rb.y + Math.sin(x * rb.freq + t * rb.spd) * rb.amp;
              if (x === -20) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }
            ctx.stroke();
            ctx.restore();
          });
          // Floating prism diamonds & sparkles
          items.slice(0, 16).forEach((it, idx) => {
            const x = edgeX(it.x, true) + Math.sin(t * 0.5 + it.phase) * 16;
            const y = it.y * h + Math.cos(t * 0.4 + it.phase) * 14;
            const col = idx % 3 === 0 ? "#ec4899" : (idx % 3 === 1 ? "#8b5cf6" : "#0ea5e9");
            drawSparkle(x, y, 5 + it.size * 0.55, col, 0.34, t * 0.25 + it.phase);
          });
          drawCornerArcs("#a855f7", 0.12, [95, 160]);
        } else if (theme === "midnight") {
          // Perspective cyber grid
          ctx.save();
          ctx.strokeStyle = "#10b981";
          ctx.lineWidth = 1;
          const gyStep = 56;
          for (let x = 0; x < w; x += 64) {
            ctx.globalAlpha = 0.06;
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, h);
            ctx.stroke();
          }
          for (let y = (t * 14) % gyStep; y < h; y += gyStep) {
            ctx.globalAlpha = 0.05;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(w, y);
            ctx.stroke();
          }
          ctx.restore();
          // Corner radar arcs & cyber brackets
          drawCornerArcs("#10b981", 0.16, [85, 145, 210]);
          // Rising data-stream light pulses on sides
          items.slice(0, 18).forEach((it, idx) => {
            it.y = (it.y - it.speed * 1.6 + 1) % 1;
            const x = edgeX(it.x, true);
            const y = it.y * h;
            const len = 26 + it.size * 2.4;
            const col = idx % 2 === 0 ? "rgba(16,185,129," : "rgba(6,182,212,";
            const g = ctx.createLinearGradient(x, y, x, y + len);
            g.addColorStop(0, col + "0.48)");
            g.addColorStop(1, col + "0)");
            ctx.strokeStyle = g;
            ctx.lineWidth = 2;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x, y + len);
            ctx.stroke();
            ctx.fillStyle = idx % 2 === 0 ? "#34d399" : "#22d3ee";
            ctx.globalAlpha = 0.65;
            ctx.beginPath();
            ctx.arc(x, y, 2.2, 0, Math.PI * 2);
            ctx.fill();
          });
        } else if (theme === "ocean") {
          // Sunlit water caustic rays from top
          ctx.save();
          for (let i = 0; i < 5; i++) {
            const rx = w * (0.12 + i * 0.20) + Math.sin(t * 0.4 + i) * 28;
            const g = ctx.createLinearGradient(rx, 0, rx + 70, h * 0.68);
            g.addColorStop(0, "rgba(56,189,248,0.16)");
            g.addColorStop(1, "rgba(56,189,248,0)");
            ctx.fillStyle = g;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.moveTo(rx - 22, 0);
            ctx.lineTo(rx + 28, 0);
            ctx.lineTo(rx + 125, h * 0.72);
            ctx.lineTo(rx + 18, h * 0.72);
            ctx.closePath();
            ctx.fill();
          }
          ctx.restore();
          // Layered translucent ocean waves
          drawWaveBand(h * 0.80, 18, 0.0045, 0.9, "#7dd3fc", 0.22);
          drawWaveBand(h * 0.86, 15, 0.0060, -0.75, "#38bdf8", 0.20);
          drawWaveBand(h * 0.92, 11, 0.0078, 1.05, "#0284c7", 0.16);
          // Rising shimmering bubbles
          items.slice(0, 24).forEach((it) => {
            it.y = (it.y - it.speed * 1.15 + 1.08) % 1.08;
            const x = edgeX(it.x, true) + Math.sin(t * 1.1 + it.phase) * 14;
            const y = it.y * h;
            const r = 3 + it.size * 0.72;
            ctx.strokeStyle = "#0284c7";
            ctx.fillStyle = "rgba(186,230,253,0.34)";
            ctx.globalAlpha = 0.48;
            ctx.lineWidth = 1.2;
            ctx.beginPath();
            ctx.arc(x, y, r, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
            ctx.fillStyle = "#ffffff";
            ctx.globalAlpha = 0.7;
            ctx.beginPath();
            ctx.arc(x - r * 0.32, y - r * 0.32, Math.max(1.2, r * 0.24), 0, Math.PI * 2);
            ctx.fill();
          });
        } else if (theme === "sunset") {
          // Warm golden-hour sun halos
          const sx = w * 0.5, sy = h * 0.16;
          [260, 180, 115].forEach((r, idx) => {
            const g = ctx.createRadialGradient(sx, sy, 6, sx, sy, r);
            g.addColorStop(0, idx === 2 ? "rgba(251,146,60,0.20)" : "rgba(251,113,133,0.12)");
            g.addColorStop(1, "rgba(251,146,60,0)");
            ctx.fillStyle = g;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.arc(sx, sy, r + Math.sin(t * 0.6 + idx) * 8, 0, Math.PI * 2);
            ctx.fill();
          });
          // Layered horizon sunset waves
          drawWaveBand(h * 0.80, 15, 0.0042, 0.6, "#fed7aa", 0.34);
          drawWaveBand(h * 0.86, 13, 0.0056, -0.5, "#fdba74", 0.28);
          drawWaveBand(h * 0.92, 10, 0.0072, 0.7, "#fb7185", 0.20);
          // Rising warm glowing firefly embers & coral bokeh
          items.slice(0, 24).forEach((it, idx) => {
            it.y = (it.y - it.speed * 0.9 + 1.06) % 1.06;
            const x = edgeX(it.x, true) + Math.sin(t * 0.8 + it.phase) * 18;
            const y = it.y * h;
            const col = idx % 2 === 0 ? "#f97316" : "#fb7185";
            ctx.fillStyle = col;
            ctx.globalAlpha = 0.26 + 0.18 * Math.sin(t * 2 + it.phase);
            ctx.beginPath();
            ctx.arc(x, y, 2.5 + it.size * 0.45, 0, Math.PI * 2);
            ctx.fill();
            if (idx % 4 === 0) {
              drawSparkle(x, y, 6.5, "#f97316", 0.30, t * 0.2 + it.phase);
            }
          });
        } else if (theme === "mint") {
          // Zen water-droplet concentric ripples
          ripples.forEach((rp) => {
            rp.r += rp.spd;
            if (rp.r > rp.max) rp.r = 0;
            const fade = 1 - rp.r / rp.max;
            ctx.strokeStyle = "#10b981";
            ctx.lineWidth = 1.3;
            ctx.globalAlpha = fade * 0.28;
            ctx.beginPath();
            ctx.arc(rp.x * w, rp.y * h, rp.r, 0, Math.PI * 2);
            ctx.stroke();
            if (rp.r > 22) {
              ctx.globalAlpha = fade * 0.16;
              ctx.beginPath();
              ctx.arc(rp.x * w, rp.y * h, rp.r - 20, 0, Math.PI * 2);
              ctx.stroke();
            }
          });
          drawWaveBand(h * 0.88, 12, 0.005, 0.7, "#a7f3d0", 0.26);
          drawWaveBand(h * 0.93, 9, 0.007, -0.6, "#6ee7b7", 0.20);
          // Swaying botanical leaves
          const leafCols = ["#10b981", "#14b8a6", "#34d399"];
          items.slice(0, 22).forEach((it) => {
            it.y = (it.y + it.speed * 0.85) % 1.08;
            it.rot += it.rotSpd * 0.7;
            const x = edgeX(it.x, true) + Math.sin(t * 0.75 + it.phase) * 20;
            const y = (it.y - 0.04) * h;
            drawLeaf(x, y, it.size * 0.95, it.rot, leafCols[it.kind], 0.28);
          });
        } else if (theme === "gold") {
          // Luxury Art-Deco sunburst rays from corners + delicate corner filigree
          ctx.save();
          ctx.strokeStyle = "#eab308";
          ctx.lineWidth = 1;
          [[0, 0], [w, 0]].forEach(([cx, cy], ci) => {
            for (let i = 0; i < 8; i++) {
              const ang = (ci === 0 ? 0.12 : Math.PI - 0.12) + (ci === 0 ? 1 : -1) * i * 0.18;
              ctx.globalAlpha = 0.09 + (i % 2 === 0 ? 0.04 : 0);
              ctx.beginPath();
              ctx.moveTo(cx, cy);
              ctx.lineTo(cx + Math.cos(ang) * 320, cy + Math.sin(ang) * 320);
              ctx.stroke();
            }
          });
          ctx.restore();
          drawCornerArcs("#facc15", 0.17, [80, 140, 205]);
          // Drifting champagne gold-dust particles & diamond glints
          stars.slice(0, 48).forEach((s, idx) => {
            const tw = 0.20 + 0.72 * Math.pow(0.5 + 0.5 * Math.sin(t * 1.9 + s.phase), 2);
            const y = ((s.y * h - t * 6 * (idx % 3 === 0 ? 1 : 0.45)) % h + h) % h;
            const x = edgeX(s.x, true) + Math.sin(t * 0.5 + s.phase) * 10;
            ctx.fillStyle = idx % 3 === 0 ? "#fde68a" : "#eab308";
            ctx.globalAlpha = tw * 0.65;
            ctx.beginPath();
            ctx.arc(x, y, s.r * 1.15, 0, Math.PI * 2);
            ctx.fill();
            if (idx % 6 === 0) {
              drawSparkle(x, y, 5.5 + s.r * 2.8, "#facc15", tw * 0.60, t * 0.2);
            }
          });
        } else if (theme === "wine") {
          // Rich wine-red velvet glow clouds
          const clouds = [
            [w * 0.14, h * 0.20, 210, "rgba(159,18,57,0.22)"],
            [w * 0.86, h * 0.26, 200, "rgba(190,18,60,0.18)"],
            [w * 0.20, h * 0.82, 220, "rgba(136,19,55,0.20)"],
            [w * 0.82, h * 0.78, 215, "rgba(225,29,72,0.16)"],
          ];
          clouds.forEach(([cx, cy, cr, col], idx) => {
            const ox = cx + Math.sin(t * 0.34 + idx) * 16;
            const g = ctx.createRadialGradient(ox, cy, 8, ox, cy, cr);
            g.addColorStop(0, col);
            g.addColorStop(1, "rgba(136,19,55,0)");
            ctx.fillStyle = g;
            ctx.globalAlpha = 1;
            ctx.beginPath();
            ctx.arc(ox, cy, cr, 0, Math.PI * 2);
            ctx.fill();
          });
          // Concentric ruby corner filigree arcs
          drawCornerArcs("#e11d48", 0.16, [85, 145, 210]);
          // Silky merlot bottom wave bands
          drawWaveBand(h * 0.84, 15, 0.0046, 0.72, "#881337", 0.30);
          drawWaveBand(h * 0.90, 12, 0.0064, -0.60, "#9f1239", 0.26);
          drawWaveBand(h * 0.95, 9, 0.0080, 0.82, "#be123c", 0.20);
          // Gently tumbling dark-crimson & ruby rose petals
          const winePetals = ["#be123c", "#e11d48", "#fb7185"];
          items.slice(0, 26).forEach((it) => {
            it.y = (it.y + it.speed * 1.05) % 1.08;
            it.x = (it.x + it.drift + Math.sin(t * 0.85 + it.phase) * 0.00032 + 1) % 1;
            it.rot += it.rotSpd;
            const x = it.x * w;
            const y = (it.y - 0.04) * h;
            drawPetal(x, y, it.size * 1.15, it.rot, winePetals[it.kind], 0.34);
          });
          // Twinkling champagne-rose 4-point sparkles
          stars.slice(0, 28).forEach((s, idx) => {
            const tw = 0.20 + 0.72 * Math.pow(0.5 + 0.5 * Math.sin(t * 1.9 + s.phase), 2);
            const spCol = idx % 3 === 0 ? "#fde68a" : "#fda4af";
            drawSparkle(edgeX(s.x, true), s.y * h, 4.6 + s.r * 3.1, spCol, tw * 0.58, t * 0.22 + s.phase);
          });
        }
        ctx.globalAlpha = 1;
      }
      renderAmbient();
    })();

    if (INITIAL_CFG.authRequired && "serviceWorker" in navigator && location.protocol === "https:") {
      window.addEventListener("load", () => {
        navigator.serviceWorker.register("./sw.js").catch(() => {});
      });
    }

    // Keyboard typewriter + backspace erase loop for login backdrop watermark
    (function () {
      const textEl = document.getElementById("authTypeText");
      const caretEl = document.getElementById("authTypeCaret");
      const shellEl = document.getElementById("authShell");
      if (!textEl || !shellEl) return;

      const words = ["Coder", "Researcher", "Support", "Designer", "Translator", "Analyst", "Olirm"];
      let wordIdx = 0;
      let charIdx = 0;
      let isDeleting = false;

      function tick() {
        if (shellEl.classList.contains("hidden")) {
          setTimeout(tick, 400);
          return;
        }
        const word = words[wordIdx];
        if (!isDeleting) {
          charIdx++;
          textEl.textContent = word.slice(0, charIdx);
          if (caretEl) caretEl.classList.add("is-typing");
          if (charIdx >= word.length) {
            if (caretEl) caretEl.classList.remove("is-typing");
            isDeleting = true;
            setTimeout(tick, 1450);
          } else {
            setTimeout(tick, 95 + Math.floor(Math.random() * 45));
          }
        } else {
          charIdx--;
          textEl.textContent = word.slice(0, Math.max(0, charIdx));
          if (caretEl) caretEl.classList.add("is-typing");
          if (charIdx <= 0) {
            if (caretEl) caretEl.classList.remove("is-typing");
            isDeleting = false;
            wordIdx = (wordIdx + 1) % words.length;
            setTimeout(tick, 320);
          } else {
            setTimeout(tick, 58 + Math.floor(Math.random() * 24));
          }
        }
      }

      tick();
    })();