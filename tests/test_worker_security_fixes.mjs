import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const workerPath = path.resolve("cloudflare-worker/worker.js");
const src = fs.readFileSync(workerPath, "utf8");

// Load worker source in an isolated VM context (strip export default for eval inspection)
const stripped = src.replace(/export\s+default\s*\{[\s\S]*\}\s*;?\s*$/, "");
const ctx = vm.createContext({
  URL,
  URLSearchParams,
  Headers,
  Response,
  Request,
  TextEncoder,
  TextDecoder,
  Map,
  Set,
  Math,
  Date,
  Number,
  String,
  Boolean,
  Array,
  Object,
  JSON,
  Error,
  RegExp,
  Promise,
  console,
  crypto: globalThis.crypto,
  btoa: globalThis.btoa,
  atob: globalThis.atob,
  fetch: async () => {
    throw new Error("Unexpected network fetch");
  },
  AbortSignal: globalThis.AbortSignal,
});

vm.runInContext(
  stripped +
    "\nglobalThis.__exports = { SESSION_TTL_MS, SESSION_COOKIE_MAX_AGE_SEC, resolveReturnUrl, enforceRateLimit, upsertOAuthUser, deriveSessionCsrfToken, verifyCsrfAndOrigin, createSession, isAdminUser, handleSignup, handleLogin, handleVerifyEmail, handleAuthProviders, wantsBearerTokenResponse, computeLockoutDurationMs, hashPassword, handleChatList, handleChatMessages, handleChatDelete, handleChatSaveTurn, handleUpdatePreferences, handleMemoryList };",
  ctx,
  { filename: "worker.js" }
);

const {
  SESSION_TTL_MS,
  SESSION_COOKIE_MAX_AGE_SEC,
  resolveReturnUrl,
  enforceRateLimit,
  upsertOAuthUser,
  deriveSessionCsrfToken,
  verifyCsrfAndOrigin,
  createSession,
  isAdminUser,
  handleSignup,
  handleLogin,
  handleVerifyEmail,
  handleAuthProviders,
  wantsBearerTokenResponse,
  computeLockoutDurationMs,
  hashPassword,
  handleChatList,
  handleChatMessages,
  handleChatDelete,
  handleChatSaveTurn,
  handleUpdatePreferences,
  handleMemoryList,
} = ctx.__exports;

// M8: 30-day session cap and no sliding renewal in requireAuth
assert.equal(SESSION_TTL_MS, 30 * 24 * 60 * 60 * 1000, "SESSION_TTL_MS must be 30 days");
assert.equal(SESSION_COOKIE_MAX_AGE_SEC, 30 * 24 * 60 * 60, "SESSION_COOKIE_MAX_AGE_SEC must be 30 days");
assert.ok(!src.includes("UPDATE sessions SET expires_at"), "Sliding session renewal must be removed");

// L1: resolveReturnUrl honors ALLOWED_RETURN_PREFIXES
assert.equal(resolveReturnUrl("https://olirm.pages.dev/"), "https://olirm.pages.dev/");
assert.equal(resolveReturnUrl("https://olirm.pages.dev/app"), "https://olirm.pages.dev/app");
assert.equal(
  resolveReturnUrl("https://abdullahkhalid0053.github.io/ZYVU/"),
  "https://abdullahkhalid0053.github.io/ZYVU/"
);
assert.equal(resolveReturnUrl("https://evil.example/steal"), "https://olirm.pages.dev/");
assert.equal(resolveReturnUrl("http://zyvu.pages.dev/"), "https://olirm.pages.dev/");
assert.equal(resolveReturnUrl("https://olirm.pages.dev.evil.com/"), "https://olirm.pages.dev/");

// L2: enforceRateLimit fails closed on auth/admin buckets when D1 throws
const brokenEnv = {
  DB: {
    prepare() {
      throw new Error("D1 unavailable");
    },
  },
};
const rlLogin = await enforceRateLimit(brokenEnv, "rl:login:abc", 10, 60000);
assert.equal(rlLogin.allowed, false, "Auth rate limit must fail closed on D1 error");
const rlAdmin = await enforceRateLimit(brokenEnv, "rl:admin:u1", 10, 60000);
assert.equal(rlAdmin.allowed, false, "Admin rate limit must fail closed on D1 error");

// M7: upsertOAuthUser must NOT auto-link existing email account when emailVerified=false
const users = [
  {
    id: "existing-user-1",
    login_id: "victim@example.com",
    email: "victim@example.com",
    full_name: "Victim",
    provider: "password",
    provider_sub: null,
  },
];
let updateCount = 0;
const mockDb = {
  prepare(sql) {
    return {
      bind(...params) {
        return {
          async first() {
            if (sql.includes("WHERE provider = ? AND provider_sub = ?")) {
              return users.find((u) => u.provider === params[0] && u.provider_sub === params[1]) || null;
            }
            if (sql.includes("WHERE login_id = ?")) {
              return users.find((u) => u.login_id === params[0]) || null;
            }
            if (sql.includes("WHERE id = ?")) {
              return users.find((u) => u.id === params[0]) || null;
            }
            return null;
          },
          async run() {
            if (sql.startsWith("UPDATE users SET")) {
              updateCount += 1;
              const targetId = params[params.length - 1];
              const u = users.find((x) => x.id === targetId);
              if (u) {
                u.provider = params[0];
                u.provider_sub = params[1];
                u.email_verified = params[4];
              }
            }
            if (sql.startsWith("INSERT INTO users")) {
              users.push({
                id: params[0],
                login_id: params[1],
                email: params[2],
                full_name: params[3],
                provider: params[4],
                provider_sub: params[5],
                email_verified: params[6],
              });
            }
            return { meta: { changes: 1 } };
          },
        };
      },
    };
  },
};

const unverifiedUser = await upsertOAuthUser(
  { DB: mockDb },
  {
    provider: "apple",
    sub: "apple-sub-1",
    email: "victim@example.com",
    fullName: "Attacker",
    emailVerified: false,
  }
);
assert.notEqual(unverifiedUser.id, "existing-user-1", "Unverified OAuth email must not hijack existing account");
assert.equal(updateCount, 0, "Existing password account must not be overwritten");

const verifiedUser = await upsertOAuthUser(
  { DB: mockDb },
  {
    provider: "apple",
    sub: "apple-sub-2",
    email: "victim@example.com",
    fullName: "Victim",
    emailVerified: true,
  }
);
assert.equal(verifiedUser.id, "existing-user-1", "Verified OAuth email should link existing account");
assert.equal(updateCount, 1);

// H1: OAuth linking clears prior password credentials and revokes sessions/reset tokens
assert.ok(
  src.includes("password_hash = NULL, password_salt = NULL"),
  "OAuth linking must clear existing password hash and salt to prevent pre-hijacking"
);
assert.ok(
  src.includes("user.provider === \"password\" && user.password_hash && user.password_salt"),
  "handleLogin must restrict password auth to provider === 'password'"
);

// H2: Wrangler disables workers.dev & preview URLs
const wranglerSrc = fs.readFileSync(path.resolve("cloudflare-worker/wrangler.jsonc"), "utf8");
assert.ok(wranglerSrc.includes('"workers_dev": false'), "workers_dev must be disabled");
assert.ok(wranglerSrc.includes('"preview_urls": false'), "preview_urls must be disabled");

// H3: Session-bound HMAC CSRF rejects cookie-tossed tokens and accepts bound tokens
const csrfEnv = { CSRF_SECRET: "test-csrf-secret-value-123" };
const sessA = "session-token-alice-xyz";
const boundCsrfA = await deriveSessionCsrfToken(sessA, csrfEnv);
const badCsrfReq = new Request("https://olirm.pages.dev/api/user/preferences", {
  method: "POST",
  headers: {
    Origin: "https://olirm.pages.dev",
    Cookie: `olirm_session=${sessA}; olirm_csrf=forged-random-token`,
    "X-CSRF-Token": "forged-random-token",
  },
});
const badCheck = await verifyCsrfAndOrigin(badCsrfReq, new URL(badCsrfReq.url), csrfEnv);
assert.equal(badCheck.ok, false, "Forged cookie-tossed CSRF token must be rejected");

const goodCsrfReq = new Request("https://olirm.pages.dev/api/user/preferences", {
  method: "POST",
  headers: {
    Origin: "https://olirm.pages.dev",
    Cookie: `olirm_session=${sessA}; olirm_csrf=${boundCsrfA}`,
    "X-CSRF-Token": boundCsrfA,
  },
});
const goodCheck = await verifyCsrfAndOrigin(goodCsrfReq, new URL(goodCsrfReq.url), csrfEnv);
assert.equal(goodCheck.ok, true, "Session-bound HMAC CSRF token must be accepted");

// H4: Two-account cross-user IDOR isolation test (User A vs User B)
const dbState = {
  users: [
    { id: "user-a", login_id: "alice@example.com", email: "alice@example.com", full_name: "Alice", provider: "password", role: "user" },
    { id: "user-b", login_id: "bob@example.com", email: "bob@example.com", full_name: "Bob", provider: "password", role: "user" },
  ],
  sessions: [],
  conversations: [
    { id: "conv-a-1", user_id: "user-a", title: "Alice Private Chat", created_at: 1000, updated_at: 1000 },
  ],
  messages: [
    { id: "msg-a-1", conversation_id: "conv-a-1", user_id: "user-a", role: "user", content: "Alice secret note", created_at: 1000 },
  ],
  preferences: [
    { user_id: "user-a", design_theme: "aurora", voice_style: "Zephyr", call_mode: "tutor", updated_at: 1000 },
  ],
  memories: [
    { id: "mem-a-1", user_id: "user-a", category: "personal", fact_key: "secret", fact_text: "Alice likes tea", updated_at: 1000 },
  ],
};
const idorDb = {
  prepare(sql) {
    return {
      bind(...params) {
        return {
          async first() {
            if (sql.includes("INSERT INTO rate_limits")) {
              return { hit_count: 1, window_start: params[1], blocked_until: null };
            }
            if (sql.includes("FROM sessions s INNER JOIN users u")) {
              const s = dbState.sessions.find((x) => x.token_hash === params[0] && x.expires_at > params[1]);
              if (!s) return null;
              const u = dbState.users.find((x) => x.id === s.user_id);
              return u ? { ...u, token_hash: s.token_hash, expires_at: s.expires_at } : null;
            }
            if (sql.includes("FROM chat_conversations WHERE id = ? AND user_id = ?")) {
              return dbState.conversations.find((c) => c.id === params[0] && c.user_id === params[1]) || null;
            }
            if (sql.includes("FROM user_preferences WHERE user_id = ?")) {
              return dbState.preferences.find((p) => p.user_id === params[0]) || null;
            }
            if (sql.includes("MAX(created_at)")) {
              const own = dbState.conversations.filter((c) => c.user_id === params[0]);
              return { max_ts: own.length ? Math.max(...own.map((c) => c.created_at)) : 0 };
            }
            return null;
          },
          async all() {
            if (sql.includes("FROM chat_conversations c")) {
              const uid = params[2];
              return { results: dbState.conversations.filter((c) => c.user_id === uid) };
            }
            if (sql.includes("FROM chat_messages WHERE conversation_id = ? AND user_id = ?")) {
              return { results: dbState.messages.filter((m) => m.conversation_id === params[0] && m.user_id === params[1]) };
            }
            if (sql.includes("FROM user_memories WHERE user_id = ?")) {
              return { results: dbState.memories.filter((m) => m.user_id === params[0]) };
            }
            return { results: [] };
          },
          async run() {
            if (sql.startsWith("INSERT INTO sessions")) {
              dbState.sessions.push({ token_hash: params[0], user_id: params[1], created_at: params[2], expires_at: params[3] });
            } else if (sql.startsWith("DELETE FROM chat_conversations WHERE id = ? AND user_id = ?")) {
              dbState.conversations = dbState.conversations.filter((c) => !(c.id === params[0] && c.user_id === params[1]));
            } else if (sql.startsWith("DELETE FROM chat_messages WHERE conversation_id = ? AND user_id = ?")) {
              dbState.messages = dbState.messages.filter((m) => !(m.conversation_id === params[0] && m.user_id === params[1]));
            } else if (sql.startsWith("INSERT INTO chat_conversations")) {
              dbState.conversations.push({ id: params[0], user_id: params[1], title: params[2], created_at: params[3], updated_at: params[4] });
            } else if (sql.startsWith("INSERT INTO chat_messages")) {
              dbState.messages.push({ id: params[0], conversation_id: params[1], user_id: params[2], content: params[3], created_at: params[4] });
            } else if (sql.startsWith("INSERT INTO user_preferences")) {
              const existing = dbState.preferences.find((p) => p.user_id === params[0]);
              if (existing) {
                existing.design_theme = params[1]; existing.voice_style = params[2]; existing.call_mode = params[3]; existing.updated_at = params[4];
              } else {
                dbState.preferences.push({ user_id: params[0], design_theme: params[1], voice_style: params[2], call_mode: params[3], updated_at: params[4] });
              }
            }
            return { meta: { changes: 1 } };
          },
        };
      },
    };
  },
};

const idorEnv = { DB: idorDb, CSRF_SECRET: "test-csrf-secret-value-123" };
const bobToken = await createSession(idorEnv, "user-b");
const bobHdrs = { Authorization: "Bearer " + bobToken, "Content-Type": "application/json" };

// Bob lists chats -> must NOT see Alice's chat
const listResp = await handleChatList(new Request("https://olirm.pages.dev/api/chats", { headers: bobHdrs }), idorEnv, new URL("https://olirm.pages.dev/api/chats"));
const listJson = await listResp.json();
assert.equal(listJson.conversations.length, 0, "Bob must not see Alice's conversations");

// Bob tries to read Alice's chat messages -> must return 404
const readResp = await handleChatMessages(
  new Request("https://olirm.pages.dev/api/chats/messages?conversation_id=conv-a-1", { headers: bobHdrs }),
  idorEnv,
  new URL("https://olirm.pages.dev/api/chats/messages?conversation_id=conv-a-1")
);
assert.equal(readResp.status, 404, "Bob must get 404 when reading Alice's conversation");

// Bob tries to delete Alice's chat -> must return 404 & leave Alice's chat intact
const delResp = await handleChatDelete(
  new Request("https://olirm.pages.dev/api/chats/delete", { method: "POST", headers: bobHdrs, body: JSON.stringify({ conversation_id: "conv-a-1" }) }),
  idorEnv
);
assert.equal(delResp.status, 404, "Bob must get 404 when deleting Alice's conversation");
assert.equal(dbState.conversations.some((c) => c.id === "conv-a-1"), true, "Alice's chat must still exist");

// Bob tries to append into Alice's conversation_id -> must NOT mutate Alice's conversation
const saveResp = await handleChatSaveTurn(
  new Request("https://olirm.pages.dev/api/chats/messages", { method: "POST", headers: bobHdrs, body: JSON.stringify({ conversation_id: "conv-a-1", user_text: "injected" }) }),
  idorEnv
);
const saveJson = await saveResp.json();
assert.notEqual(saveJson.conversation_id, "conv-a-1", "Bob must not append into Alice's conversation");

// Bob updates preferences -> Alice's preferences must remain untouched
await handleUpdatePreferences(
  new Request("https://olirm.pages.dev/api/user/preferences", { method: "POST", headers: bobHdrs, body: JSON.stringify({ design_theme: "pink" }) }),
  idorEnv
);
assert.equal(dbState.preferences.find((p) => p.user_id === "user-a").design_theme, "aurora", "Alice's theme must not change");

// Bob lists memories -> must NOT see Alice's memories
const memResp = await handleMemoryList(new Request("https://olirm.pages.dev/api/memory", { headers: bobHdrs }), idorEnv);
const memJson = await memResp.json();
assert.equal((memJson.memories || []).length, 0, "Bob must not see Alice's memories");

// ===== Audit Item 8: CSRF fail-closed when neither CSRF_SECRET nor PASSWORD_PEPPER is set =====
await assert.rejects(
  () => deriveSessionCsrfToken(sessA, {}),
  /CSRF signing secret is not configured/,
  "deriveSessionCsrfToken must throw when no secret is configured"
);
const missingSecretCsrfCheck = await verifyCsrfAndOrigin(goodCsrfReq, new URL(goodCsrfReq.url), {});
assert.equal(missingSecretCsrfCheck.ok, false, "verifyCsrfAndOrigin must fail closed without secret");
assert.equal(missingSecretCsrfCheck.status, 503, "verifyCsrfAndOrigin must return 503 when secret is missing");

// Pre-auth endpoints accept stale session cookies from trusted Origin without X-CSRF-Token (prevents post-cleanup lockout)
const staleCookieLoginReq = new Request("https://olirm.pages.dev/api/auth/login", {
  method: "POST",
  headers: { Origin: "https://olirm.pages.dev", Cookie: "olirm_session=expired-revoked-cookie" },
});
assert.equal(
  (await verifyCsrfAndOrigin(staleCookieLoginReq, new URL(staleCookieLoginReq.url), csrfEnv)).ok,
  true,
  "Pre-auth login must not be blocked by a stale session cookie from trusted Origin"
);
const evilOriginLoginReq = new Request("https://olirm.pages.dev/api/auth/login", {
  method: "POST",
  headers: { Origin: "https://evil.example", Cookie: "olirm_session=expired-revoked-cookie" },
});
assert.equal(
  (await verifyCsrfAndOrigin(evilOriginLoginReq, new URL(evilOriginLoginReq.url), csrfEnv)).ok,
  false,
  "Pre-auth login from untrusted Origin must still be blocked"
);
const noCsrfPrefsReq = new Request("https://olirm.pages.dev/api/user/preferences", {
  method: "POST",
  headers: { Origin: "https://olirm.pages.dev", Cookie: `olirm_session=${sessA}` },
});
assert.equal(
  (await verifyCsrfAndOrigin(noCsrfPrefsReq, new URL(noCsrfPrefsReq.url), csrfEnv)).ok,
  false,
  "Authenticated state-changing POST without X-CSRF-Token must still be blocked"
);

// ===== Audit Item 4: Atomic single-statement enforceRateLimit concurrency test =====
const rlStore = new Map();
let rlSqlCalls = 0;
const atomicRlEnv = {
  DB: {
    prepare(sql) {
      return {
        bind(...params) {
          return {
            async first() {
              rlSqlCalls += 1;
              assert.ok(sql.includes("INSERT INTO rate_limits"), "Rate limit must use single INSERT..ON CONFLICT..RETURNING statement");
              assert.ok(sql.includes("RETURNING"), "Rate limit statement must use RETURNING");
              // Yield asynchronously BEFORE atomic SQLite execution step to prove no JS TOCTOU read-then-write
              await Promise.resolve();
              const [bucketKey, now, maxHits, windowMs] = params;
              const existing = rlStore.get(bucketKey);
              let next;
              if (!existing) {
                next = {
                  hit_count: 1,
                  window_start: now,
                  blocked_until: 1 > maxHits ? now + windowMs : null,
                  updated_at: now,
                };
              } else if (existing.blocked_until !== null && now < existing.blocked_until) {
                next = { ...existing, updated_at: now };
              } else if (now - existing.window_start >= windowMs) {
                next = {
                  hit_count: 1,
                  window_start: now,
                  blocked_until: 1 > maxHits ? now + windowMs : null,
                  updated_at: now,
                };
              } else {
                const hit = existing.hit_count + 1;
                next = {
                  hit_count: hit,
                  window_start: existing.window_start,
                  blocked_until: hit > maxHits ? existing.window_start + windowMs : null,
                  updated_at: now,
                };
              }
              rlStore.set(bucketKey, next);
              await Promise.resolve();
              return { hit_count: next.hit_count, window_start: next.window_start, blocked_until: next.blocked_until };
            },
            async run() {
              return { meta: { changes: 0 } };
            },
          };
        },
      };
    },
  },
};
const parallelResults = await Promise.all(
  Array.from({ length: 20 }, () => enforceRateLimit(atomicRlEnv, "rl:gemini:u1", 5, 60000))
);
const allowedCount = parallelResults.filter((r) => r.allowed).length;
const deniedCount = parallelResults.filter((r) => !r.allowed).length;
assert.equal(allowedCount, 5, "Exactly 5 of 20 parallel requests must be allowed");
assert.equal(deniedCount, 15, "Exactly 15 of 20 parallel requests must be denied");
assert.equal(rlSqlCalls, 20, "Each enforceRateLimit call must execute exactly one SQL statement");

// ===== Audit Item 2: Admin takeover fix & email verification rollout =====
const adminEnv = { ADMIN_EMAILS: "boss@example.com" };
assert.equal(
  isAdminUser({ email: "boss@example.com", login_id: "boss@example.com", email_verified: false, role: "user" }, adminEnv),
  false,
  "Unverified email must NEVER grant admin via ADMIN_EMAILS"
);
assert.equal(
  isAdminUser({ email: "", login_id: "boss@example.com", email_verified: true, role: "user" }, adminEnv),
  false,
  "login_id alone must NEVER grant admin via ADMIN_EMAILS"
);
assert.equal(
  isAdminUser({ email: "boss@example.com", login_id: "boss@example.com", email_verified: true, role: "user" }, adminEnv),
  true,
  "Verified email matching ADMIN_EMAILS should grant admin"
);
assert.equal(
  isAdminUser({ email: "other@example.com", login_id: "other@example.com", email_verified: false, role: "admin" }, adminEnv),
  true,
  "Explicit admin role in DB grants admin"
);

// End-to-end signup -> verify -> login + legacy user grace + Item 3 token exposure + Item 5 IP-scoped lockout
const authState = {
  users: [],
  sessions: [],
  loginAttempts: new Map(),
  verifTokens: new Map(),
  rateLimits: new Map(),
  events: [],
};
const authDb = {
  prepare(sql) {
    const exec = {
      params: [],
      bind(...p) {
        this.params = p;
        return this;
      },
      async first() {
        const p = this.params;
        if (sql.includes("INSERT INTO rate_limits")) {
          const [key, now, maxHits, winMs] = p;
          const cur = authState.rateLimits.get(key);
          const hit = !cur || now - cur.window_start >= winMs ? 1 : cur.hit_count + 1;
          const ws = !cur || now - cur.window_start >= winMs ? now : cur.window_start;
          const bu = cur && cur.blocked_until && now < cur.blocked_until ? cur.blocked_until : hit > maxHits ? ws + winMs : null;
          const row = { hit_count: cur && cur.blocked_until && now < cur.blocked_until ? cur.hit_count : hit, window_start: ws, blocked_until: bu };
          authState.rateLimits.set(key, row);
          return row;
        }
        if (sql.includes("FROM users WHERE login_id = ?")) {
          return authState.users.find((u) => u.login_id === p[0]) || null;
        }
        if (sql.includes("FROM login_attempts WHERE login_id = ?")) {
          return authState.loginAttempts.get(p[0]) || null;
        }
        if (sql.includes("FROM email_verification_tokens WHERE token_hash = ?")) {
          return authState.verifTokens.get(p[0]) || null;
        }
        if (sql.includes("FROM user_preferences WHERE user_id = ?")) {
          return null;
        }
        return null;
      },
      async all() {
        return { results: [] };
      },
      async run() {
        const p = this.params;
        if (sql.startsWith("INSERT INTO users")) {
          authState.users.push({
            id: p[0],
            login_id: p[1],
            email: p[2],
            full_name: p[3],
            password_hash: p[4],
            password_salt: p[5],
            provider: "password",
            role: "user",
            email_verified: 0,
            email_verification_required: p[6],
          });
        } else if (sql.startsWith("INSERT INTO email_verification_tokens")) {
          authState.verifTokens.set(p[0], {
            token_hash: p[0],
            user_id: p[1],
            email: p[2],
            expires_at: p[3],
            used_at: null,
            created_at: p[4],
          });
        } else if (sql.startsWith("DELETE FROM email_verification_tokens WHERE user_id = ?")) {
          for (const [k, v] of authState.verifTokens.entries()) {
            if (v.user_id === p[0]) authState.verifTokens.delete(k);
          }
        } else if (sql.startsWith("UPDATE email_verification_tokens SET used_at = ?")) {
          const rec = authState.verifTokens.get(p[1]);
          if (rec && rec.used_at === null && rec.expires_at >= p[2]) {
            rec.used_at = p[0];
            return { meta: { changes: 1 } };
          }
          return { meta: { changes: 0 } };
        } else if (sql.startsWith("UPDATE users SET email_verified = 1")) {
          const u = authState.users.find((x) => x.id === p[1] && x.email === p[2]);
          if (u) {
            u.email_verified = 1;
            u.email_verification_required = 0;
          }
        } else if (sql.startsWith("INSERT INTO login_attempts")) {
          authState.loginAttempts.set(p[0], { login_id: p[0], failed_attempts: p[1], locked_until: p[2], updated_at: p[3] });
        } else if (sql.startsWith("DELETE FROM login_attempts WHERE login_id = ?")) {
          authState.loginAttempts.delete(p[0]);
        } else if (sql.startsWith("INSERT INTO sessions")) {
          authState.sessions.push({ token_hash: p[0], user_id: p[1], created_at: p[2], expires_at: p[3] });
        } else if (sql.startsWith("INSERT INTO security_events")) {
          authState.events.push({ event_type: p[3], severity: p[4] });
        }
        return { meta: { changes: 1 } };
      },
    };
    return exec;
  },
};
const authEnv = {
  DB: authDb,
  CSRF_SECRET: "unit-test-csrf-secret",
  PASSWORD_PEPPER: "unit-test-pepper",
  REQUIRE_EMAIL_VERIFICATION: "true",
  TURNSTILE_SITE_KEY: "0x4AAA_public_test_site_key",
  TURNSTILE_SECRET_KEY: "",
};

// Signup with email when verification enforced -> NO session issued yet, email_verified=0
const signupResp = await handleSignup(
  new Request("https://olirm.pages.dev/api/auth/signup", {
    method: "POST",
    headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "198.51.100.10" },
    body: JSON.stringify({ full_name: "Test Alice", login_id: "alice@test.example", password: "StrongPassword!1" }),
  }),
  authEnv
);
const signupJson = await signupResp.json();
assert.equal(signupResp.status, 201);
assert.equal(signupJson.verification_required, true, "Email signup must require verification");
assert.equal(signupJson.token, undefined, "Signup pending verification must not issue a token");
assert.equal(authState.sessions.length, 0, "No session should exist before email verification");

// Unverified new signup cannot log in yet
const blockedLoginResp = await handleLogin(
  new Request("https://olirm.pages.dev/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "198.51.100.42" },
    body: JSON.stringify({ login_id: "alice@test.example", password: "StrongPassword!1" }),
  }),
  authEnv
);
assert.equal(blockedLoginResp.status, 403, "Unverified new account login must return 403");
assert.equal((await blockedLoginResp.json()).verification_required, true);

// Verify handleVerifyEmail consumes single-use token and blocks replay
const rawVerifyTok = "vtok_0123456789abcdefghijklmnopqrstuvwxyz";
const verifyHashBuf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(rawVerifyTok));
const verifyHashHex = Array.from(new Uint8Array(verifyHashBuf), (b) => b.toString(16).padStart(2, "0")).join("");
authState.verifTokens.set(verifyHashHex, {
  token_hash: verifyHashHex,
  user_id: authState.users[0].id,
  email: "alice@test.example",
  expires_at: Date.now() + 60000,
  used_at: null,
  created_at: Date.now(),
});
const vOk = await handleVerifyEmail(
  new Request("https://olirm.pages.dev/api/auth/verify-email", {
    method: "POST",
    headers: { "Content-Type": "application/json", "CF-Connecting-IP": "198.51.100.42" },
    body: JSON.stringify({ token: rawVerifyTok }),
  }),
  authEnv
);
assert.equal(vOk.status, 200, "Valid verification token must return 200");
const vReplay = await handleVerifyEmail(
  new Request("https://olirm.pages.dev/api/auth/verify-email", {
    method: "POST",
    headers: { "Content-Type": "application/json", "CF-Connecting-IP": "198.51.100.42" },
    body: JSON.stringify({ token: rawVerifyTok }),
  }),
  authEnv
);
assert.equal(vReplay.status, 400, "Replayed verification token must be rejected");
authState.users[0].email_verified = 1;
authState.users[0].email_verification_required = 0;

// Legacy user (email_verification_required=0, email_verified=0) can STILL log in without lockout, yet is NOT admin
const legacyHash = await hashPassword("LegacyPass!1", undefined, authEnv.PASSWORD_PEPPER);
authState.users.push({
  id: "legacy-1",
  login_id: "boss@example.com",
  email: "boss@example.com",
  full_name: "Legacy Boss",
  password_hash: legacyHash.hashHex,
  password_salt: legacyHash.saltHex,
  provider: "password",
  role: "user",
  email_verified: 0,
  email_verification_required: 0,
});
const legacyLoginResp = await handleLogin(
  new Request("https://olirm.pages.dev/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "198.51.100.50" },
    body: JSON.stringify({ login_id: "boss@example.com", password: "LegacyPass!1" }),
  }),
  authEnv
);
const legacyLoginJson = await legacyLoginResp.json();
assert.equal(legacyLoginResp.status, 200, "Legacy unverified password user must not be locked out");
assert.equal(legacyLoginJson.user.email_verified, false);
assert.equal(isAdminUser(legacyLoginJson.user, { ADMIN_EMAILS: "boss@example.com" }), false);

// ===== Audit Item 3: No session token exposure to browsers; bearer opt-in for non-browser clients =====
assert.equal(legacyLoginJson.token, undefined, "Browser login response must NOT include raw session token");
const legacySetCookies = legacyLoginResp.headers.getSetCookie
  ? legacyLoginResp.headers.getSetCookie().join(";")
  : legacyLoginResp.headers.get("Set-Cookie") || "";
assert.ok(legacySetCookies.includes("olirm_session=") && legacySetCookies.includes("HttpOnly"), "Browser login must set HttpOnly session cookie");

const cliLoginResp = await handleLogin(
  new Request("https://olirm.pages.dev/api/auth/login", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Olirm-Auth-Mode": "bearer",
      "CF-Connecting-IP": "198.51.100.51",
    },
    body: JSON.stringify({ login_id: "alice@test.example", password: "StrongPassword!1" }),
  }),
  authEnv
);
const cliLoginJson = await cliLoginResp.json();
assert.equal(cliLoginResp.status, 200);
assert.ok(typeof cliLoginJson.token === "string" && cliLoginJson.token.length > 20, "Non-browser bearer opt-in must still receive token");
assert.equal(
  wantsBearerTokenResponse(new Request("https://olirm.pages.dev/api/auth/login", { headers: { Origin: "https://olirm.pages.dev", "X-Olirm-Auth-Mode": "bearer" } })),
  false,
  "Requests with Origin header must never receive raw bearer token"
);

// Check OAuth callbacks & docs/app.js do not expose auth_token in hash or localStorage
assert.ok(!src.includes("auth_token: sessionToken"), "OAuth callbacks must not emit auth_token in redirect hash");
const appJsSrc = fs.readFileSync(path.resolve("docs/app.js"), "utf8");
assert.ok(!appJsSrc.includes("setItem(TOKEN_STORAGE_KEY"), "docs/app.js must not store session token in localStorage");
assert.ok(!appJsSrc.includes('headers["Authorization"] = "Bearer "'), "docs/app.js must not send Authorization: Bearer");

// ===== Audit Item 5: Login lockout anti-DoS (attacker IP cannot lock out victim IP) =====
for (let i = 0; i < 6; i++) {
  await handleLogin(
    new Request("https://olirm.pages.dev/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "203.0.113.99" },
      body: JSON.stringify({ login_id: "alice@test.example", password: "WrongPassword!9" }),
    }),
    authEnv
  );
}
const attackerLockedResp = await handleLogin(
  new Request("https://olirm.pages.dev/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "203.0.113.99" },
    body: JSON.stringify({ login_id: "alice@test.example", password: "StrongPassword!1" }),
  }),
  authEnv
);
assert.equal(attackerLockedResp.status, 429, "Attacker IP must be temporarily locked out after repeated failures");

const victimOkResp = await handleLogin(
  new Request("https://olirm.pages.dev/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json", Origin: "https://olirm.pages.dev", "CF-Connecting-IP": "198.51.100.77" },
    body: JSON.stringify({ login_id: "alice@test.example", password: "StrongPassword!1" }),
  }),
  authEnv
);
assert.equal(victimOkResp.status, 200, "Victim IP with correct password must NOT be locked out by attacker IP");

// ===== Audit Item 7: Turnstile site key exposure (never leaks secret key) =====
const provResp = handleAuthProviders({
  TURNSTILE_SITE_KEY: "0x4AAA_public_site_key",
  TURNSTILE_SECRET_KEY: "super-secret-turnstile-value",
});
const provText = await provResp.text();
const provJson = JSON.parse(provText);
assert.equal(provJson.turnstile.enabled, true);
assert.equal(provJson.turnstile.site_key, "0x4AAA_public_site_key");
assert.ok(!provText.includes("super-secret-turnstile-value"), "TURNSTILE_SECRET_KEY must never be leaked");

assert.ok(computeLockoutDurationMs(4) === 0 && computeLockoutDurationMs(5) === 60000 && computeLockoutDurationMs(12) === 15 * 60 * 1000);

console.log("ALL WORKER SECURITY FIX TESTS PASSED (M7, M8, L1, L2, H1-H4, Audit Items 2, 3, 4, 5, 7, 8).");
