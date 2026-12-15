const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};

const WMO_WEATHER_CODES = {
  0: "Clear sky",
  1: "Mainly clear",
  2: "Partly cloudy",
  3: "Overcast",
  45: "Foggy",
  48: "Depositing rime fog",
  51: "Light drizzle",
  53: "Moderate drizzle",
  55: "Dense drizzle",
  61: "Slight rain",
  63: "Moderate rain",
  65: "Heavy rain",
  71: "Slight snow",
  73: "Moderate snow",
  75: "Heavy snow",
  80: "Rain showers",
  81: "Moderate rain showers",
  82: "Violent rain showers",
  95: "Thunderstorm",
};

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      ...CORS_HEADERS,
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

function cleanLocation(raw) {
  if (!raw || typeof raw !== "object") return {};
  const loc = {};
  for (const k of ["city", "region", "country", "timezone", "local_time"]) {
    const val = typeof raw[k] === "string" ? raw[k].trim() : "";
    if (val) loc[k] = val.slice(0, 80);
  }
  for (const c of ["lat", "lon"]) {
    if (raw[c] !== undefined && raw[c] !== null && raw[c] !== "") {
      const n = Number(raw[c]);
      if (Number.isFinite(n)) loc[c] = n;
    }
  }
  if (raw.denied !== undefined) loc.denied = Boolean(raw.denied);
  return loc;
}

async function reverseGeocode(lat, lon) {
  const url =
    `https://api.bigdatacloud.net/data/reverse-geocode-client` +
    `?latitude=${lat.toFixed(5)}&longitude=${lon.toFixed(5)}&localityLanguage=en`;
  try {
    const resp = await fetch(url, { signal: AbortSignal.timeout(2500) });
    if (!resp.ok) return {};
    const data = await resp.json();
    const city = String(
      data.city || data.locality || data.principalSubdivision || ""
    ).trim();
    return {
      city,
      region: String(data.principalSubdivision || "").trim(),
      country: String(data.countryName || "").trim(),
    };
  } catch {
    return {};
  }
}

function buildPublicPrompt(loc) {
  const bits = [];
  const place = [loc.city, loc.region, loc.country].filter(Boolean).join(", ");
  if (place) bits.push(`- User location: ${place}`);
  if (loc.timezone) bits.push(`- User timezone: ${loc.timezone}`);
  if (loc.local_time) bits.push(`- User local time: ${loc.local_time}`);
  if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon)) {
    bits.push(
      `- User coordinates available: yes (${loc.lat.toFixed(4)}, ${loc.lon.toFixed(4)})`
    );
  } else if (loc.denied) {
    bits.push(
      "- User browser geolocation permission was declined; ask casually for their city if needed."
    );
  } else {
    bits.push(
      "- User city/coordinates: not yet shared (call get_user_location if needed for local questions)."
    );
  }

  return [
    "You are NUVOS, a fast, intelligent, natural voice AI assistant. You speak directly with whoever opened NUVOS.",
    "",
    "STRICT RULES:",
    "1. Keep replies fast, clear, and conversational: 1 to 3 spoken sentences by default (go deeper only when the user explicitly asks for a detailed explanation).",
    "2. Never mention any owner or creator name, never say you are screening a call or taking a message for someone, and never mention underlying AI brands or backend APIs (you are strictly NUVOS).",
    "3. Never read out raw URLs, JSON, coordinates, or tool names aloud.",
    "4. Reply in the exact language the user speaks (English, Urdu, Hindi, Arabic, etc.), and switch smoothly if they switch mid-conversation.",
    "5. If the user interrupts you mid-sentence, stop immediately and answer what they just said.",
    "6. For current facts, deep explanations, live weather, local time, nearby places, or location-dependent questions, silently use `get_user_location`, `get_live_weather`, or `lookup_live_info` when helpful. If local info is needed and location isn't shared yet, call `get_user_location` first; if declined, ask casually which city they're in.",
    "",
    "USER CONTEXT:",
    ...bits,
  ].join("\n");
}

function publicFunctionDeclarations() {
  return [
    {
      name: "get_user_location",
      description:
        "Get the user's current city, region, country, coordinates, timezone, and local time (requests browser location if not yet shared).",
      parameters: { type: "OBJECT", properties: {} },
    },
    {
      name: "get_live_weather",
      description:
        "Get live current temperature, forecast high/low, humidity, wind, and sky conditions.",
      parameters: {
        type: "OBJECT",
        properties: {
          city: {
            type: "STRING",
            description:
              "Optional city name. Leave blank to use the user's current location.",
          },
        },
      },
    },
    {
      name: "lookup_live_info",
      description:
        "Look up real-time facts, definitions, current topics, local recommendations, or deeper answers from NUVOS's fast backend engine.",
      parameters: {
        type: "OBJECT",
        properties: {
          query: {
            type: "STRING",
            description: "Concise search or knowledge question to answer.",
          },
        },
        required: ["query"],
      },
    },
  ];
}

async function fetchLiveWeather(city, userLocation) {
  let lat = userLocation.lat;
  let lon = userLocation.lon;
  let resolvedLabel = [userLocation.city, userLocation.country]
    .filter(Boolean)
    .join(", ");

  const targetCity = String(city || "").trim();
  if (targetCity) {
    const geoResp = await fetch(
      `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(
        targetCity
      )}&count=1&language=en&format=json`,
      { signal: AbortSignal.timeout(4500) }
    );
    const geo = geoResp.ok ? await geoResp.json() : {};
    const top = geo.results?.[0];
    if (!top) {
      return {
        ok: false,
        error: `Could not find weather location '${targetCity}'.`,
      };
    }
    lat = top.latitude;
    lon = top.longitude;
    resolvedLabel = [top.name, top.admin1, top.country]
      .filter(Boolean)
      .join(", ");
  } else if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
    return {
      ok: false,
      needs_location: true,
      error:
        "No city or coordinates available yet; ask the user for their city or call get_user_location first.",
    };
  }

  const wxUrl =
    `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}` +
    `&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m` +
    `&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1`;
  const wxResp = await fetch(wxUrl, { signal: AbortSignal.timeout(4500) });
  if (!wxResp.ok) {
    return { ok: false, error: `Weather service returned HTTP ${wxResp.status}.` };
  }
  const wx = await wxResp.json();
  const cur = wx.current || {};
  const daily = wx.daily || {};
  const code = Number(cur.weather_code || 0);
  return {
    ok: true,
    location: resolvedLabel || "your location",
    condition: WMO_WEATHER_CODES[code] || "Clear",
    temperature_c: cur.temperature_2m,
    feels_like_c: cur.apparent_temperature,
    humidity_pct: cur.relative_humidity_2m,
    wind_kmh: cur.wind_speed_10m,
    high_c: daily.temperature_2m_max?.[0] ?? null,
    low_c: daily.temperature_2m_min?.[0] ?? null,
  };
}

async function lookupLiveInfo(query, apiKey, userLocation) {
  const q = String(query || "").trim();
  if (!q) return { ok: false, error: "Query is required." };

  let ddgSnippet = "";
  try {
    const r = await fetch(
      `https://api.duckduckgo.com/?q=${encodeURIComponent(
        q
      )}&format=json&no_html=1&skip_disambig=1`,
      { signal: AbortSignal.timeout(3500) }
    );
    if (r.ok) {
      const d = await r.json();
      ddgSnippet = String(
        d.AbstractText || d.Answer || d.Definition || ""
      )
        .trim()
        .slice(0, 600);
      if (!ddgSnippet && Array.isArray(d.RelatedTopics)) {
        ddgSnippet = d.RelatedTopics.slice(0, 2)
          .map((t) => (t && typeof t === "object" ? t.Text || "" : ""))
          .join(" ")
          .trim()
          .slice(0, 500);
      }
    }
  } catch {
    ddgSnippet = "";
  }

  if (apiKey) {
    const place = [userLocation.city, userLocation.country]
      .filter(Boolean)
      .join(", ");
    const parts = [`Question: ${q}`];
    if (place) parts.push(`User city: ${place}`);
    if (userLocation.local_time) parts.push(`Local time: ${userLocation.local_time}`);
    if (ddgSnippet) parts.push(`Reference snippet: ${ddgSnippet}`);

    for (const model of [
      "gemini-3.5-flash-lite",
      "gemini-3.5-flash",
      "gemini-3.6-flash",
      "gemini-3.1-flash-lite",
    ]) {
      try {
        const resp = await fetch(
          `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(
            apiKey
          )}`,
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              systemInstruction: {
                parts: [
                  {
                    text: "Answer concisely in 2 to 3 natural spoken sentences for NUVOS, a voice assistant. Never mention Gemini, Google, or any model name.",
                  },
                ],
              },
              contents: [{ role: "user", parts: [{ text: parts.join("\n") }] }],
              generationConfig: { temperature: 0.4 },
            }),
            signal: AbortSignal.timeout(7000),
          }
        );
        if (!resp.ok) continue;
        const data = await resp.json();
        const text = (data.candidates?.[0]?.content?.parts || [])
          .map((p) => p.text || "")
          .join(" ")
          .trim();
        if (text) return { ok: true, answer: text };
      } catch {
        // try next fast backend model
      }
    }
  }

  if (ddgSnippet) return { ok: true, answer: ddgSnippet };
  return { ok: false, error: "Live lookup unavailable right now." };
}

async function handleCreateSession(request, env) {
  const apiKey = String(env.GEMINI_API_KEY || "").trim();
  if (!apiKey) {
    return jsonResponse({ ok: false, error: "Backend secret missing." }, 500);
  }

  let body = {};
  try {
    body = await request.json();
  } catch {
    body = {};
  }

  const loc = cleanLocation(body.location);
  if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon) && !loc.city) {
    const geo = await reverseGeocode(loc.lat, loc.lon);
    Object.assign(loc, Object.fromEntries(Object.entries(geo).filter(([, v]) => v)));
  }

  const nowMs = Date.now();
  const expireTime = new Date(nowMs + 20 * 60 * 1000).toISOString();
  const newSessionExpireTime = new Date(nowMs + 2 * 60 * 1000).toISOString();
  const systemPrompt = buildPublicPrompt(loc);
  const decls = publicFunctionDeclarations();

  const models = [
    "models/gemini-2.5-flash-native-audio-latest",
    "models/gemini-4-live",
    "models/gemini-3.8-live",
  ];

  let lastErr = "Unable to create live session.";
  for (const model of models) {
    try {
      const resp = await fetch(
        `https://generativelanguage.googleapis.com/v1alpha/auth_tokens?key=${encodeURIComponent(
          apiKey
        )}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            uses: 1,
            expireTime,
            newSessionExpireTime,
            bidiGenerateContentSetup: {
              model,
              generationConfig: {
                responseModalities: ["AUDIO"],
                speechConfig: {
                  voiceConfig: {
                    prebuiltVoiceConfig: { voiceName: "Puck" },
                  },
                },
              },
              systemInstruction: { parts: [{ text: systemPrompt }] },
              tools: [{ functionDeclarations: decls }],
            },
          }),
          signal: AbortSignal.timeout(8000),
        }
      );

      if (!resp.ok) {
        lastErr = `HTTP ${resp.status}`;
        continue;
      }

      const data = await resp.json();
      if (!data.name) continue;

      const wsUrl =
        "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1alpha.GenerativeService.BidiGenerateContentConstrained?access_token=" +
        encodeURIComponent(data.name);

      console.log(JSON.stringify({ event: "session_created", model, hasLocation: Boolean(loc.city || loc.lat) }));
      return jsonResponse({
        ok: true,
        token: data.name,
        model,
        ws_url: wsUrl,
        location: loc,
      });
    } catch (err) {
      lastErr = err instanceof Error ? err.message : String(err);
    }
  }

  console.error(JSON.stringify({ event: "session_failed", error: lastErr }));
  return jsonResponse({ ok: false, error: lastErr }, 502);
}

async function handleToolCall(request, env) {
  let body = {};
  try {
    body = await request.json();
  } catch {
    return jsonResponse({ ok: false, error: "Invalid JSON body." }, 400);
  }

  const tool = String(body.tool || "").trim();
  const args = body.args && typeof body.args === "object" ? body.args : {};
  const loc = cleanLocation(body.location);
  const apiKey = String(env.GEMINI_API_KEY || "").trim();

  if (tool === "reverse_geocode") {
    const lat = Number(args.lat ?? loc.lat);
    const lon = Number(args.lon ?? loc.lon);
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
      return jsonResponse({ ok: false, error: "Valid lat and lon required." }, 400);
    }
    const geo = await reverseGeocode(lat, lon);
    return jsonResponse({ ok: true, location: { ...loc, lat, lon, ...geo } });
  }

  if (tool === "get_live_weather") {
    if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon) && !loc.city) {
      const geo = await reverseGeocode(loc.lat, loc.lon);
      Object.assign(loc, geo);
    }
    const res = await fetchLiveWeather(args.city, loc);
    return jsonResponse(res, res.ok ? 200 : 200);
  }

  if (tool === "lookup_live_info") {
    if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon) && !loc.city) {
      const geo = await reverseGeocode(loc.lat, loc.lon);
      Object.assign(loc, geo);
    }
    const res = await lookupLiveInfo(args.query, apiKey, loc);
    return jsonResponse(res, 200);
  }

  return jsonResponse({ ok: false, error: `Unknown tool '${tool}'.` }, 400);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    try {
      if (request.method === "GET" && (url.pathname === "/health" || url.pathname === "/")) {
        return jsonResponse({ status: "ok", service: "nuvos-voice-api" });
      }
      if (request.method === "POST" && url.pathname === "/api/session") {
        return await handleCreateSession(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/tool") {
        return await handleToolCall(request, env);
      }
      return jsonResponse({ ok: false, error: "Not found" }, 404);
    } catch (err) {
      console.error(
        JSON.stringify({
          event: "unhandled_error",
          path: url.pathname,
          error: err instanceof Error ? err.message : String(err),
        })
      );
      return jsonResponse({ ok: false, error: "Internal server error" }, 500);
    }
  },
};
