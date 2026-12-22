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
    "\nglobalThis.__exports = { SESSION_TTL_MS, SESSION_COOKIE_MAX_AGE_SEC, resolveReturnUrl, enforceRateLimit, upsertOAuthUser, deriveSessionCsrfToken, verifyCsrfAndOrigin, createSession, handleChatList, handleChatMessages, handleChatDelete, handleChatSaveTurn, handleUpdatePreferences, handleMemoryList };",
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
              const u = users.find((x) => x.id === params[5]);
              if (u) {
                u.provider = params[0];
                u.provider_sub = params[1];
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

console.log("ALL WORKER SECURITY FIX TESTS PASSED (M7, M8, L1, L2, H1-OAuthPreHijack, H2-Wrangler, H3-SessionCSRF, H4-2AccountIDOR).");
