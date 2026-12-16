const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

const LOCKOUT_THRESHOLD = 4;
const LOCKOUT_DURATION_MS = 2 * 60 * 60 * 1000;
const LOCKOUT_MESSAGE =
  "Too many incorrect password attempts. Please try again after some time.";
const SESSION_TTL_MS = 30 * 24 * 60 * 60 * 1000;
const OAUTH_STATE_TTL_MS = 10 * 60 * 1000;
const DEFAULT_APP_RETURN_URL = "https://abdullahkhalid0053.github.io/NUVOS/";
const ALLOWED_RETURN_PREFIXES = ["https://abdullahkhalid0053.github.io/NUVOS"];
const PBKDF2_ITERATIONS = 100000;
const DUMMY_SALT_HEX = "00112233445566778899aabbccddeeff";
const LOGIN_ID_RE = /^[a-z0-9._@+-]{3,120}$/;

const JWKS_CACHE = new Map();
const JWKS_CACHE_TTL_MS = 60 * 60 * 1000;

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

async function readJsonBody(request) {
  try {
    const data = await request.json();
    return data && typeof data === "object" ? data : {};
  } catch {
    return null;
  }
}

function bytesToHex(bytes) {
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

function hexToBytes(hex) {
  const clean = String(hex || "").trim();
  if (!clean || clean.length % 2 !== 0) return new Uint8Array(0);
  const out = new Uint8Array(clean.length / 2);
  for (let i = 0; i < out.length; i++) {
    out[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
  }
  return out;
}

function bytesToBase64Url(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

function base64UrlToBytes(b64u) {
  const b64 = String(b64u || "")
    .replace(/-/g, "+")
    .replace(/_/g, "/")
    .padEnd(Math.ceil(String(b64u || "").length / 4) * 4, "=");
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function decodeJwtPart(b64u) {
  const jsonText = new TextDecoder().decode(base64UrlToBytes(b64u));
  return JSON.parse(jsonText);
}

async function sha256Hex(str) {
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(String(str || ""))
  );
  return bytesToHex(new Uint8Array(digest));
}

function timingSafeEqual(aBytes, bBytes) {
  if (!aBytes || !bBytes || aBytes.length !== bBytes.length) return false;
  let diff = 0;
  for (let i = 0; i < aBytes.length; i++) {
    diff |= aBytes[i] ^ bBytes[i];
  }
  return diff === 0;
}

async function hashPassword(password, saltHex) {
  let saltBytes;
  let resolvedSaltHex = saltHex;
  if (resolvedSaltHex) {
    saltBytes = hexToBytes(resolvedSaltHex);
  } else {
    saltBytes = crypto.getRandomValues(new Uint8Array(16));
    resolvedSaltHex = bytesToHex(saltBytes);
  }
  const keyMaterial = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(String(password || "")),
    "PBKDF2",
    false,
    ["deriveBits"]
  );
  const bits = await crypto.subtle.deriveBits(
    {
      name: "PBKDF2",
      salt: saltBytes,
      iterations: PBKDF2_ITERATIONS,
      hash: "SHA-256",
    },
    keyMaterial,
    256
  );
  return {
    hashHex: bytesToHex(new Uint8Array(bits)),
    saltHex: resolvedSaltHex,
  };
}

function normalizeLoginId(raw) {
  const cleaned = String(raw || "").trim().toLowerCase();
  if (!LOGIN_ID_RE.test(cleaned)) return "";
  return cleaned;
}

function publicUserShape(row) {
  return {
    id: row.id,
    login_id: row.login_id,
    full_name: row.full_name || "",
    provider: row.provider || "password",
  };
}

async function createSession(env, userId) {
  const now = Date.now();
  const expiresAt = now + SESSION_TTL_MS;
  const rawBytes = crypto.getRandomValues(new Uint8Array(32));
  const token = bytesToBase64Url(rawBytes);
  const tokenHash = await sha256Hex(token);

  await env.DB.prepare(
    "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)"
  )
    .bind(tokenHash, userId, now, expiresAt)
    .run();

  try {
    await env.DB.prepare("DELETE FROM sessions WHERE expires_at < ?")
      .bind(now)
      .run();
  } catch {
    // Non-critical session cleanup failure
  }

  return token;
}

function extractBearerToken(request) {
  const auth = String(request.headers.get("Authorization") || "").trim();
  if (!auth.toLowerCase().startsWith("bearer ")) return "";
  return auth.slice(7).trim();
}

async function requireAuth(request, env) {
  if (!env.DB) return null;
  const token = extractBearerToken(request);
  if (!token) return null;
  const tokenHash = await sha256Hex(token);
  const now = Date.now();
  const row = await env.DB.prepare(
    "SELECT u.id AS id, u.login_id AS login_id, u.full_name AS full_name, u.provider AS provider, s.token_hash AS token_hash " +
      "FROM sessions s INNER JOIN users u ON u.id = s.user_id " +
      "WHERE s.token_hash = ? AND s.expires_at > ?"
  )
    .bind(tokenHash, now)
    .first();
  if (!row) return null;
  return {
    user: publicUserShape(row),
    tokenHash: row.token_hash,
  };
}

async function fetchJwksKeys(jwksUrl, forceRefresh = false) {
  const now = Date.now();
  const cached = JWKS_CACHE.get(jwksUrl);
  if (!forceRefresh && cached && now < cached.expiresAt) {
    return cached.keys;
  }
  const resp = await fetch(jwksUrl, { signal: AbortSignal.timeout(5000) });
  if (!resp.ok) {
    throw new Error("JWKS fetch failed (" + resp.status + ")");
  }
  const data = await resp.json();
  const keys = Array.isArray(data.keys) ? data.keys : [];
  JWKS_CACHE.set(jwksUrl, { keys, expiresAt: now + JWKS_CACHE_TTL_MS });
  return keys;
}

async function verifyOidcJwt(idToken, { jwksUrl, validIssuers, expectedAud }) {
  const parts = String(idToken || "").trim().split(".");
  if (parts.length !== 3) {
    throw new Error("Invalid token format.");
  }
  const header = decodeJwtPart(parts[0]);
  const payload = decodeJwtPart(parts[1]);

  if (header.alg !== "RS256" || !header.kid) {
    throw new Error("Unsupported token algorithm.");
  }

  let keys = await fetchJwksKeys(jwksUrl, false);
  let jwk = keys.find((k) => k.kid === header.kid);
  if (!jwk) {
    keys = await fetchJwksKeys(jwksUrl, true);
    jwk = keys.find((k) => k.kid === header.kid);
  }
  if (!jwk) {
    throw new Error("Signing key not found.");
  }

  const cryptoKey = await crypto.subtle.importKey(
    "jwk",
    jwk,
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
    false,
    ["verify"]
  );
  const signedData = new TextEncoder().encode(parts[0] + "." + parts[1]);
  const signature = base64UrlToBytes(parts[2]);
  const verified = await crypto.subtle.verify(
    "RSASSA-PKCS1-v1_5",
    cryptoKey,
    signature,
    signedData
  );
  if (!verified) {
    throw new Error("Invalid token signature.");
  }

  const nowSec = Math.floor(Date.now() / 1000);
  if (!validIssuers.includes(String(payload.iss || ""))) {
    throw new Error("Invalid token issuer.");
  }
  const audMatches = Array.isArray(payload.aud)
    ? payload.aud.includes(expectedAud)
    : payload.aud === expectedAud;
  if (!expectedAud || !audMatches) {
    throw new Error("Invalid token audience.");
  }
  if (!payload.exp || Number(payload.exp) <= nowSec) {
    throw new Error("Token expired.");
  }
  if (!payload.sub) {
    throw new Error("Missing subject claim.");
  }
  return payload;
}

async function upsertOAuthUser(env, { provider, sub, email, fullName }) {
  const now = Date.now();
  const cleanEmail = normalizeLoginId(email);
  const fallbackId = normalizeLoginId(
    provider + "_" + String(sub).replace(/[^a-z0-9._+-]/gi, "_")
  );
  const preferredLoginId = cleanEmail || fallbackId;
  const displayName = String(fullName || "").trim().slice(0, 80);

  let user = await env.DB.prepare(
    "SELECT id, login_id, email, full_name, provider, provider_sub FROM users WHERE provider = ? AND provider_sub = ?"
  )
    .bind(provider, String(sub))
    .first();

  if (!user && cleanEmail) {
    user = await env.DB.prepare(
      "SELECT id, login_id, email, full_name, provider, provider_sub FROM users WHERE login_id = ?"
    )
      .bind(cleanEmail)
      .first();
    if (user) {
      const nextName = user.full_name || displayName;
      await env.DB.prepare(
        "UPDATE users SET provider = ?, provider_sub = ?, email = COALESCE(email, ?), full_name = ?, updated_at = ? WHERE id = ?"
      )
        .bind(provider, String(sub), cleanEmail, nextName, now, user.id)
        .run();
      user = await env.DB.prepare(
        "SELECT id, login_id, full_name, provider FROM users WHERE id = ?"
      )
        .bind(user.id)
        .first();
    }
  }

  if (!user) {
    const userId = crypto.randomUUID();
    await env.DB.prepare(
      "INSERT INTO users (id, login_id, email, full_name, password_hash, password_salt, provider, provider_sub, created_at, updated_at) " +
        "VALUES (?, ?, ?, ?, NULL, NULL, ?, ?, ?, ?)"
    )
      .bind(
        userId,
        preferredLoginId,
        cleanEmail || null,
        displayName || "NUVOS User",
        provider,
        String(sub),
        now,
        now
      )
      .run();
    user = {
      id: userId,
      login_id: preferredLoginId,
      full_name: displayName || "NUVOS User",
      provider,
    };
  }

  return publicUserShape(user);
}

function handleAuthProviders(env) {
  const googleClientId = String(env.GOOGLE_CLIENT_ID || "").trim();
  const googleClientSecret = String(env.GOOGLE_CLIENT_SECRET || "").trim();
  const appleClientId = String(env.APPLE_CLIENT_ID || "").trim();
  return jsonResponse({
    ok: true,
    google: {
      enabled: Boolean(googleClientId && googleClientSecret),
      client_id: googleClientId,
      start_url: "/api/auth/google/start",
    },
    apple: {
      enabled: Boolean(appleClientId),
      client_id: appleClientId,
      start_url: "/api/auth/apple/start",
    },
  });
}

function resolveReturnUrl(raw) {
  const candidate = String(raw || "").trim();
  if (!candidate) return DEFAULT_APP_RETURN_URL;
  for (const prefix of ALLOWED_RETURN_PREFIXES) {
    if (candidate.startsWith(prefix)) {
      return candidate.split("#")[0];
    }
  }
  return DEFAULT_APP_RETURN_URL;
}

function redirectWithHash(returnTo, paramsObj, status = 302) {
  const base = resolveReturnUrl(returnTo);
  const hashParams = new URLSearchParams();
  for (const [k, v] of Object.entries(paramsObj || {})) {
    if (v !== undefined && v !== null && String(v) !== "") {
      hashParams.set(k, String(v));
    }
  }
  const dest = base + "#" + hashParams.toString();
  return new Response(null, {
    status,
    headers: {
      Location: dest,
      "Cache-Control": "no-store",
    },
  });
}

async function sha256Base64Url(str) {
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(String(str || ""))
  );
  return bytesToBase64Url(new Uint8Array(digest));
}

async function createOAuthState(env, { provider, returnTo, withPkce }) {
  const now = Date.now();
  const expiresAt = now + OAUTH_STATE_TTL_MS;
  const state = bytesToBase64Url(crypto.getRandomValues(new Uint8Array(24)));
  const nonce = bytesToBase64Url(crypto.getRandomValues(new Uint8Array(16)));
  const codeVerifier = withPkce
    ? bytesToBase64Url(crypto.getRandomValues(new Uint8Array(32)))
    : null;
  const cleanReturnTo = resolveReturnUrl(returnTo);

  await env.DB.prepare(
    "INSERT INTO oauth_states (state, provider, nonce, code_verifier, return_to, created_at, expires_at) VALUES (?, ?, ?, ?, ?, ?, ?)"
  )
    .bind(state, provider, nonce, codeVerifier, cleanReturnTo, now, expiresAt)
    .run();

  try {
    await env.DB.prepare("DELETE FROM oauth_states WHERE expires_at < ?")
      .bind(now)
      .run();
  } catch {
    // Non-critical OAuth state cleanup failure
  }

  return { state, nonce, codeVerifier, returnTo: cleanReturnTo };
}

async function consumeOAuthState(env, state, expectedProvider) {
  const cleanState = String(state || "").trim();
  if (!cleanState || !env.DB) return null;
  const row = await env.DB.prepare(
    "SELECT state, provider, nonce, code_verifier, return_to, expires_at FROM oauth_states WHERE state = ?"
  )
    .bind(cleanState)
    .first();
  await env.DB.prepare("DELETE FROM oauth_states WHERE state = ?")
    .bind(cleanState)
    .run();
  if (!row) return null;
  if (row.provider !== expectedProvider) return null;
  if (Date.now() > Number(row.expires_at || 0)) return null;
  return row;
}

async function handleGoogleStart(request, env, url) {
  const returnTo = resolveReturnUrl(url.searchParams.get("return_to"));
  const clientId = String(env.GOOGLE_CLIENT_ID || "").trim();
  const clientSecret = String(env.GOOGLE_CLIENT_SECRET || "").trim();
  if (!clientId || !clientSecret) {
    return redirectWithHash(returnTo, {
      auth_error:
        "Google Sign-In is not connected yet. Please use your Login ID and password.",
    });
  }
  if (!env.DB) {
    return redirectWithHash(returnTo, {
      auth_error: "Database is temporarily unavailable.",
    });
  }

  const { state, nonce, codeVerifier } = await createOAuthState(env, {
    provider: "google",
    returnTo,
    withPkce: true,
  });
  const codeChallenge = await sha256Base64Url(codeVerifier);
  const redirectUri = url.origin + "/api/auth/google/callback";

  const authParams = new URLSearchParams({
    client_id: clientId,
    redirect_uri: redirectUri,
    response_type: "code",
    scope: "openid email profile",
    state,
    nonce,
    code_challenge: codeChallenge,
    code_challenge_method: "S256",
    prompt: "select_account",
  });

  return Response.redirect(
    "https://accounts.google.com/o/oauth2/v2/auth?" + authParams.toString(),
    302
  );
}

async function handleGoogleCallback(request, env, url) {
  const errorParam = String(url.searchParams.get("error") || "").trim();
  const stateParam = String(url.searchParams.get("state") || "").trim();
  const codeParam = String(url.searchParams.get("code") || "").trim();

  const stateRow = await consumeOAuthState(env, stateParam, "google");
  const returnTo = stateRow ? stateRow.return_to : DEFAULT_APP_RETURN_URL;

  if (errorParam) {
    const msg =
      errorParam === "access_denied"
        ? "Google Sign-In was cancelled."
        : "Google Sign-In could not be completed.";
    return redirectWithHash(returnTo, { auth_error: msg });
  }
  if (!stateRow || !codeParam) {
    return redirectWithHash(returnTo, {
      auth_error: "Google Sign-In session expired. Please try again.",
    });
  }

  const clientId = String(env.GOOGLE_CLIENT_ID || "").trim();
  const clientSecret = String(env.GOOGLE_CLIENT_SECRET || "").trim();
  if (!clientId || !clientSecret) {
    return redirectWithHash(returnTo, {
      auth_error: "Google Sign-In is not configured on the server.",
    });
  }

  try {
    const redirectUri = url.origin + "/api/auth/google/callback";
    const tokenForm = new URLSearchParams({
      code: codeParam,
      client_id: clientId,
      client_secret: clientSecret,
      redirect_uri: redirectUri,
      grant_type: "authorization_code",
      code_verifier: stateRow.code_verifier || "",
    });
    const tokenResp = await fetch("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: tokenForm.toString(),
      signal: AbortSignal.timeout(8000),
    });
    const tokenData = await tokenResp.json();
    if (!tokenResp.ok || !tokenData.id_token) {
      return redirectWithHash(returnTo, {
        auth_error: "Google verification failed. Please try again.",
      });
    }

    const payload = await verifyOidcJwt(tokenData.id_token, {
      jwksUrl: "https://www.googleapis.com/oauth2/v3/certs",
      validIssuers: ["https://accounts.google.com", "accounts.google.com"],
      expectedAud: clientId,
    });
    if (String(payload.nonce || "") !== String(stateRow.nonce || "")) {
      return redirectWithHash(returnTo, {
        auth_error: "Google security check failed. Please try again.",
      });
    }
    if (payload.email_verified !== true) {
      return redirectWithHash(returnTo, {
        auth_error: "Your Google email address is not verified.",
      });
    }

    const user = await upsertOAuthUser(env, {
      provider: "google",
      sub: payload.sub,
      email: payload.email || "",
      fullName: payload.name || payload.given_name || "",
    });
    const sessionToken = await createSession(env, user.id);
    return redirectWithHash(returnTo, { auth_token: sessionToken }, 302);
  } catch (err) {
    return redirectWithHash(returnTo, {
      auth_error:
        err instanceof Error && err.message
          ? err.message
          : "Google Sign-In failed.",
    });
  }
}

async function handleAppleStart(request, env, url) {
  const returnTo = resolveReturnUrl(url.searchParams.get("return_to"));
  const clientId = String(env.APPLE_CLIENT_ID || "").trim();
  if (!clientId) {
    return redirectWithHash(returnTo, {
      auth_error:
        "Apple Sign-In is not connected yet. Please use Google or your Login ID and password.",
    });
  }
  if (!env.DB) {
    return redirectWithHash(returnTo, {
      auth_error: "Database is temporarily unavailable.",
    });
  }

  const { state, nonce } = await createOAuthState(env, {
    provider: "apple",
    returnTo,
    withPkce: false,
  });
  const redirectUri = url.origin + "/api/auth/apple/callback";

  const authParams = new URLSearchParams({
    client_id: clientId,
    redirect_uri: redirectUri,
    response_type: "code id_token",
    scope: "name email",
    response_mode: "form_post",
    state,
    nonce,
  });

  return Response.redirect(
    "https://appleid.apple.com/auth/authorize?" + authParams.toString(),
    302
  );
}

async function handleAppleCallback(request, env) {
  let formData;
  try {
    formData = await request.formData();
  } catch {
    return redirectWithHash(DEFAULT_APP_RETURN_URL, {
      auth_error: "Invalid Apple callback payload.",
    }, 303);
  }

  const errorParam = String(formData.get("error") || "").trim();
  const stateParam = String(formData.get("state") || "").trim();
  const idToken = String(formData.get("id_token") || "").trim();
  const userJsonRaw = String(formData.get("user") || "").trim();

  const stateRow = await consumeOAuthState(env, stateParam, "apple");
  const returnTo = stateRow ? stateRow.return_to : DEFAULT_APP_RETURN_URL;

  if (errorParam) {
    const msg =
      errorParam === "user_cancelled_authorize"
        ? "Apple Sign-In was cancelled."
        : "Apple Sign-In could not be completed.";
    return redirectWithHash(returnTo, { auth_error: msg }, 303);
  }
  if (!stateRow || !idToken) {
    return redirectWithHash(returnTo, {
      auth_error: "Apple Sign-In session expired. Please try again.",
    }, 303);
  }

  const clientId = String(env.APPLE_CLIENT_ID || "").trim();
  if (!clientId) {
    return redirectWithHash(returnTo, {
      auth_error: "Apple Sign-In is not configured on the server.",
    }, 303);
  }

  try {
    const payload = await verifyOidcJwt(idToken, {
      jwksUrl: "https://appleid.apple.com/auth/keys",
      validIssuers: ["https://appleid.apple.com"],
      expectedAud: clientId,
    });
    if (String(payload.nonce || "") !== String(stateRow.nonce || "")) {
      return redirectWithHash(returnTo, {
        auth_error: "Apple security check failed. Please try again.",
      }, 303);
    }

    let fullName = "";
    if (userJsonRaw) {
      try {
        const parsedUser = JSON.parse(userJsonRaw);
        const nameObj = parsedUser && parsedUser.name ? parsedUser.name : {};
        fullName = [nameObj.firstName || "", nameObj.lastName || ""]
          .filter(Boolean)
          .join(" ");
      } catch {
        fullName = "";
      }
    }

    const user = await upsertOAuthUser(env, {
      provider: "apple",
      sub: payload.sub,
      email: payload.email || "",
      fullName,
    });
    const sessionToken = await createSession(env, user.id);
    return redirectWithHash(returnTo, { auth_token: sessionToken }, 303);
  } catch (err) {
    return redirectWithHash(returnTo, {
      auth_error:
        err instanceof Error && err.message
          ? err.message
          : "Apple Sign-In failed.",
    }, 303);
  }
}

async function handleSignup(request, env) {
  if (!env.DB) {
    return jsonResponse({ ok: false, error: "Database binding missing." }, 500);
  }
  const body = await readJsonBody(request);
  if (!body) {
    return jsonResponse({ ok: false, error: "Invalid request payload." }, 400);
  }

  const fullName = String(body.full_name || "").trim();
  const loginId = normalizeLoginId(body.login_id);
  const password = String(body.password || "");

  if (fullName.length < 1 || fullName.length > 80) {
    return jsonResponse(
      { ok: false, error: "Please enter your full name (1 to 80 characters)." },
      400
    );
  }
  if (!loginId) {
    return jsonResponse(
      {
        ok: false,
        error: "Login ID must be 3-120 characters (letters, numbers, or email characters).",
      },
      400
    );
  }
  if (password.length < 8 || password.length > 128) {
    return jsonResponse(
      { ok: false, error: "Password must be 8 to 128 characters long." },
      400
    );
  }

  const existing = await env.DB.prepare("SELECT id FROM users WHERE login_id = ?")
    .bind(loginId)
    .first();
  if (existing) {
    return jsonResponse(
      {
        ok: false,
        error: "This login ID is already registered. Please log in instead.",
      },
      409
    );
  }

  const now = Date.now();
  const userId = crypto.randomUUID();
  const email = loginId.includes("@") ? loginId : null;
  const { hashHex, saltHex } = await hashPassword(password);

  await env.DB.prepare(
    "INSERT INTO users (id, login_id, email, full_name, password_hash, password_salt, provider, provider_sub, created_at, updated_at) " +
      "VALUES (?, ?, ?, ?, ?, ?, 'password', NULL, ?, ?)"
  )
    .bind(userId, loginId, email, fullName, hashHex, saltHex, now, now)
    .run();

  await env.DB.prepare("DELETE FROM login_attempts WHERE login_id = ?")
    .bind(loginId)
    .run();

  const token = await createSession(env, userId);
  return jsonResponse(
    {
      ok: true,
      token,
      user: {
        id: userId,
        login_id: loginId,
        full_name: fullName,
        provider: "password",
      },
    },
    201
  );
}

async function handleLogin(request, env) {
  if (!env.DB) {
    return jsonResponse({ ok: false, error: "Database binding missing." }, 500);
  }
  const body = await readJsonBody(request);
  if (!body) {
    return jsonResponse({ ok: false, error: "Invalid request payload." }, 400);
  }

  const loginId = normalizeLoginId(body.login_id);
  const password = String(body.password || "");
  if (!loginId || !password) {
    return jsonResponse(
      { ok: false, locked: false, error: "Please enter your login ID and password." },
      400
    );
  }

  const now = Date.now();
  const attemptRow = await env.DB.prepare(
    "SELECT failed_attempts, locked_until FROM login_attempts WHERE login_id = ?"
  )
    .bind(loginId)
    .first();

  if (attemptRow && attemptRow.locked_until && now < Number(attemptRow.locked_until)) {
    return jsonResponse({ ok: false, locked: true, error: LOCKOUT_MESSAGE }, 429);
  }

  const user = await env.DB.prepare(
    "SELECT id, login_id, full_name, password_hash, password_salt, provider FROM users WHERE login_id = ?"
  )
    .bind(loginId)
    .first();

  let passwordValid = false;
  if (user && user.password_hash && user.password_salt) {
    const derived = await hashPassword(password, user.password_salt);
    passwordValid = timingSafeEqual(
      hexToBytes(derived.hashHex),
      hexToBytes(user.password_hash)
    );
  } else {
    // Perform uniform PBKDF2 work to avoid user-enumeration timing leaks.
    await hashPassword(password, DUMMY_SALT_HEX);
  }

  if (passwordValid && user) {
    await env.DB.prepare("DELETE FROM login_attempts WHERE login_id = ?")
      .bind(loginId)
      .run();
    const token = await createSession(env, user.id);
    return jsonResponse({
      ok: true,
      token,
      user: publicUserShape(user),
    });
  }

  const prev =
    attemptRow && (!attemptRow.locked_until || now >= Number(attemptRow.locked_until))
      ? attemptRow.locked_until && now >= Number(attemptRow.locked_until)
        ? 0
        : Number(attemptRow.failed_attempts || 0)
      : 0;
  const nextAttempts = prev + 1;
  const isNowLocked = nextAttempts >= LOCKOUT_THRESHOLD;
  const nextLockedUntil = isNowLocked ? now + LOCKOUT_DURATION_MS : null;

  await env.DB.prepare(
    "INSERT INTO login_attempts (login_id, failed_attempts, locked_until, updated_at) " +
      "VALUES (?, ?, ?, ?) " +
      "ON CONFLICT(login_id) DO UPDATE SET failed_attempts = excluded.failed_attempts, locked_until = excluded.locked_until, updated_at = excluded.updated_at"
  )
    .bind(loginId, nextAttempts, nextLockedUntil, now)
    .run();

  if (isNowLocked) {
    return jsonResponse({ ok: false, locked: true, error: LOCKOUT_MESSAGE }, 429);
  }
  return jsonResponse(
    {
      ok: false,
      locked: false,
      error: "Incorrect login ID or password. Please try again.",
    },
    401
  );
}

async function handleGoogleAuth(request, env) {
  const clientId = String(env.GOOGLE_CLIENT_ID || "").trim();
  if (!clientId) {
    return jsonResponse(
      {
        ok: false,
        not_configured: true,
        error: "Google Sign-In is not connected yet. Please use your Login ID and password.",
      },
      503
    );
  }
  if (!env.DB) {
    return jsonResponse({ ok: false, error: "Database binding missing." }, 500);
  }

  const body = await readJsonBody(request);
  if (!body || !body.credential) {
    return jsonResponse({ ok: false, error: "Missing Google credential." }, 400);
  }

  try {
    const payload = await verifyOidcJwt(body.credential, {
      jwksUrl: "https://www.googleapis.com/oauth2/v3/certs",
      validIssuers: ["https://accounts.google.com", "accounts.google.com"],
      expectedAud: clientId,
    });
    if (payload.email_verified !== true) {
      return jsonResponse({ ok: false, error: "Google email is not verified." }, 401);
    }
    const user = await upsertOAuthUser(env, {
      provider: "google",
      sub: payload.sub,
      email: payload.email || "",
      fullName: payload.name || payload.given_name || "",
    });
    const token = await createSession(env, user.id);
    return jsonResponse({ ok: true, token, user });
  } catch (err) {
    return jsonResponse(
      { ok: false, error: err instanceof Error ? err.message : "Google Sign-In failed." },
      401
    );
  }
}

async function handleAppleAuth(request, env) {
  const clientId = String(env.APPLE_CLIENT_ID || "").trim();
  if (!clientId) {
    return jsonResponse(
      {
        ok: false,
        not_configured: true,
        error: "Apple Sign-In is not connected yet. Please use your Login ID and password.",
      },
      503
    );
  }
  if (!env.DB) {
    return jsonResponse({ ok: false, error: "Database binding missing." }, 500);
  }

  const body = await readJsonBody(request);
  if (!body || !body.id_token) {
    return jsonResponse({ ok: false, error: "Missing Apple ID token." }, 400);
  }

  try {
    const payload = await verifyOidcJwt(body.id_token, {
      jwksUrl: "https://appleid.apple.com/auth/keys",
      validIssuers: ["https://appleid.apple.com"],
      expectedAud: clientId,
    });
    const user = await upsertOAuthUser(env, {
      provider: "apple",
      sub: payload.sub,
      email: payload.email || "",
      fullName: body.full_name || "",
    });
    const token = await createSession(env, user.id);
    return jsonResponse({ ok: true, token, user });
  } catch (err) {
    return jsonResponse(
      { ok: false, error: err instanceof Error ? err.message : "Apple Sign-In failed." },
      401
    );
  }
}

async function handleAuthMe(request, env) {
  const auth = await requireAuth(request, env);
  if (!auth) {
    return jsonResponse({ ok: false, error: "Unauthorized" }, 401);
  }
  return jsonResponse({ ok: true, user: auth.user });
}

async function handleLogout(request, env) {
  const token = extractBearerToken(request);
  if (token && env.DB) {
    const tokenHash = await sha256Hex(token);
    await env.DB.prepare("DELETE FROM sessions WHERE token_hash = ?")
      .bind(tokenHash)
      .run();
  }
  return jsonResponse({ ok: true });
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
    "https://api.bigdatacloud.net/data/reverse-geocode-client" +
    "?latitude=" +
    lat.toFixed(5) +
    "&longitude=" +
    lon.toFixed(5) +
    "&localityLanguage=en";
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
  if (place) bits.push("- User location: " + place);
  if (loc.timezone) bits.push("- User timezone: " + loc.timezone);
  if (loc.local_time) bits.push("- User local time: " + loc.local_time);
  if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon)) {
    bits.push(
      "- User coordinates available: yes (" +
        loc.lat.toFixed(4) +
        ", " +
        loc.lon.toFixed(4) +
        ")"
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
    "6. For current facts, deep explanations, live weather, local time, nearby places, or location-dependent questions, silently use get_user_location, get_live_weather, or lookup_live_info when helpful. If local info is needed and location isn't shared yet, call get_user_location first; if declined, ask casually which city they're in.",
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
      "https://geocoding-api.open-meteo.com/v1/search?name=" +
        encodeURIComponent(targetCity) +
        "&count=1&language=en&format=json",
      { signal: AbortSignal.timeout(4500) }
    );
    const geo = geoResp.ok ? await geoResp.json() : {};
    const top = geo.results?.[0];
    if (!top) {
      return {
        ok: false,
        error: "Could not find weather location '" + targetCity + "'.",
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
    "https://api.open-meteo.com/v1/forecast?latitude=" +
    lat +
    "&longitude=" +
    lon +
    "&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m" +
    "&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1";
  const wxResp = await fetch(wxUrl, { signal: AbortSignal.timeout(4500) });
  if (!wxResp.ok) {
    return { ok: false, error: "Weather service returned HTTP " + wxResp.status + "." };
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
      "https://api.duckduckgo.com/?q=" +
        encodeURIComponent(q) +
        "&format=json&no_html=1&skip_disambig=1",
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
    const parts = ["Question: " + q];
    if (place) parts.push("User city: " + place);
    if (userLocation.local_time) parts.push("Local time: " + userLocation.local_time);
    if (ddgSnippet) parts.push("Reference snippet: " + ddgSnippet);

    for (const model of [
      "gemini-3.5-flash-lite",
      "gemini-3.5-flash",
      "gemini-3.6-flash",
      "gemini-3.1-flash-lite",
    ]) {
      try {
        const resp = await fetch(
          "https://generativelanguage.googleapis.com/v1beta/models/" +
            model +
            ":generateContent?key=" +
            encodeURIComponent(apiKey),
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
  const auth = await requireAuth(request, env);
  if (!auth) {
    return jsonResponse({ ok: false, error: "Please log in to use NUVOS." }, 401);
  }

  const apiKey = String(env.GEMINI_API_KEY || "").trim();
  if (!apiKey) {
    return jsonResponse({ ok: false, error: "Backend secret missing." }, 500);
  }

  const body = (await readJsonBody(request)) || {};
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
        "https://generativelanguage.googleapis.com/v1alpha/auth_tokens?key=" +
          encodeURIComponent(apiKey),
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
        lastErr = "HTTP " + resp.status;
        continue;
      }

      const data = await resp.json();
      if (!data.name) continue;

      const wsUrl =
        "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1alpha.GenerativeService.BidiGenerateContentConstrained?access_token=" +
        encodeURIComponent(data.name);

      console.log(
        JSON.stringify({
          event: "session_created",
          model,
          userId: auth.user.id,
          hasLocation: Boolean(loc.city || loc.lat),
        })
      );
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
  const auth = await requireAuth(request, env);
  if (!auth) {
    return jsonResponse({ ok: false, error: "Please log in to use NUVOS." }, 401);
  }

  const body = await readJsonBody(request);
  if (!body) {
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
    return jsonResponse(res, 200);
  }

  if (tool === "lookup_live_info") {
    if (Number.isFinite(loc.lat) && Number.isFinite(loc.lon) && !loc.city) {
      const geo = await reverseGeocode(loc.lat, loc.lon);
      Object.assign(loc, geo);
    }
    const res = await lookupLiveInfo(args.query, apiKey, loc);
    return jsonResponse(res, 200);
  }

  return jsonResponse({ ok: false, error: "Unknown tool '" + tool + "'." }, 400);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    try {
      if (request.method === "GET" && (url.pathname === "/health" || url.pathname === "/")) {
        return jsonResponse({ status: "ok", service: "nuvos-voice-api", auth: true });
      }
      if (request.method === "GET" && url.pathname === "/api/auth/providers") {
        return handleAuthProviders(env);
      }
      if (request.method === "GET" && url.pathname === "/api/auth/google/start") {
        return await handleGoogleStart(request, env, url);
      }
      if (request.method === "GET" && url.pathname === "/api/auth/google/callback") {
        return await handleGoogleCallback(request, env, url);
      }
      if (request.method === "GET" && url.pathname === "/api/auth/apple/start") {
        return await handleAppleStart(request, env, url);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/apple/callback") {
        return await handleAppleCallback(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/signup") {
        return await handleSignup(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/login") {
        return await handleLogin(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/google") {
        return await handleGoogleAuth(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/apple") {
        return await handleAppleAuth(request, env);
      }
      if (request.method === "GET" && url.pathname === "/api/auth/me") {
        return await handleAuthMe(request, env);
      }
      if (request.method === "POST" && url.pathname === "/api/auth/logout") {
        return await handleLogout(request, env);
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
