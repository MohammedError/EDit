// Talks to the Pause API.
//
// Where the API lives can change: the backend runs behind a Cloudflare quick tunnel whose address changes when it
// restarts. Builds made with api_base "runtime" read the current address from ./api.json (published next to the
// site by `academy.cmd tunnel-sync`) every time the page loads, so an old address is never baked into the site.
//
// The session token is a short-lived bearer token kept in memory and sessionStorage (this tab only). It is never
// put in localStorage, cookies or URLs.

import { CONFIG } from "./config.js";

const TOKEN_KEY = "pause.session";

export class ApiError extends Error {
  constructor(code, status = 0, data = null, retryAfter = 0) {
    super(code);
    this.code = code;
    this.status = status;
    this.data = data || {};
    this.retryAfter = retryAfter;
  }
}

let basePromise = null;

async function resolveBase() {
  if (CONFIG.api_base && CONFIG.api_base !== "runtime") return CONFIG.api_base;
  // One request per minute at most reaches GitHub Pages' cache for a fresh copy.
  const stamp = Math.floor(Date.now() / 60000);
  let response;
  try {
    response = await fetch(new URL(`../../../api.json?v=${stamp}`, import.meta.url), { cache: "no-store", credentials: "omit" });
  } catch {
    throw new ApiError(navigator.onLine === false ? "offline" : "unavailable");
  }
  if (!response.ok) throw new ApiError("unavailable", response.status);
  let data;
  try { data = await response.json(); } catch { throw new ApiError("unavailable"); }
  const base = String(data.api_base || "");
  let parsed;
  try { parsed = new URL(base); } catch { throw new ApiError("unavailable"); }
  if (parsed.protocol !== "https:" || (!parsed.hostname.endsWith(".trycloudflare.com") && !CONFIG.allow_any_api_host)) {
    throw new ApiError("unavailable");
  }
  return base.replace(/\/+$/, "");
}

function apiBase() {
  if (!basePromise) basePromise = resolveBase().catch((error) => { basePromise = null; throw error; });
  return basePromise;
}

export function createApi() {
  let token = null;
  try { token = sessionStorage.getItem(TOKEN_KEY); } catch { token = null; }

  const setToken = (value) => {
    token = value;
    try {
      if (value) sessionStorage.setItem(TOKEN_KEY, value);
      else sessionStorage.removeItem(TOKEN_KEY);
    } catch { /* storage unavailable: memory only */ }
  };

  async function call(method, path, body, { auth = false, raw = false } = {}) {
    const base = await apiBase();
    const headers = {};
    if (body !== undefined) headers["Content-Type"] = "application/json";
    if (auth) {
      if (!token) throw new ApiError("unauthorized", 401);
      headers.Authorization = `Bearer ${token}`;
    }
    let response;
    try {
      response = await fetch(base + path, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
        cache: "no-store",
        credentials: "omit",
        mode: "cors",
        referrerPolicy: "no-referrer",
      });
    } catch {
      basePromise = null; // the tunnel may have moved: read api.json again next time
      throw new ApiError(navigator.onLine === false ? "offline" : "unavailable");
    }
    if (raw && response.ok) return response;
    let data = null;
    if (response.status !== 204) {
      try { data = await response.json(); } catch { data = null; }
    }
    if (!response.ok) {
      if (response.status === 401 && auth) setToken(null);
      const retry = Number(response.headers.get("Retry-After")) || Number(data?.retry_after) || 0;
      let code = data?.error || data?.status || "error";
      if (response.status >= 500 || (!data && response.status !== 404)) code = "unavailable";
      // 530/502: Cloudflare could not reach the tunnel (it may have restarted under a new address).
      if (response.status === 530 || response.status === 502) basePromise = null;
      throw new ApiError(code, response.status, data, retry);
    }
    return data;
  }

  async function blob(method, path, body, auth) {
    const response = await call(method, path, body, { auth, raw: true });
    return URL.createObjectURL(await response.blob());
  }

  return {
    hasSession: () => Boolean(token),
    config: () => call("GET", "/config"),
    requestCode: (email, language) => call("POST", "/auth/request-code", { email, language }),
    async verifyCode(email, code) {
      const data = await call("POST", "/auth/verify-code", { email, code });
      setToken(data.token);
      return data.state;
    },
    me: () => call("GET", "/me", undefined, { auth: true }),
    updateMe: (changes) => call("POST", "/me", changes, { auth: true }),
    markScene: (scene) => call("POST", "/progress", { scene }, { auth: true }),
    answer: (question, option) => call("POST", "/assessment/answer", { question, option }, { auth: true }),
    submit: () => call("POST", "/assessment/submit", {}, { auth: true }),
    certificateImage: (lang) => blob("GET", `/certificate/preview.png?lang=${lang}`, undefined, true),
    certificatePdf: (lang) => blob("GET", `/certificate/pdf?lang=${lang}`, undefined, true),
    certificateLink: (email, language) => call("POST", "/certificate/link", { email, language }),
    certificateByLink: (linkToken) => call("POST", "/certificate/by-link", { token: linkToken }),
    certificateByLinkPdf: (linkToken, lang) => blob("POST", "/certificate/by-link/pdf", { token: linkToken, lang }, false),
    verifyCertificate: (id) => call("GET", `/certificates/${encodeURIComponent(id)}`),
    async logout() {
      try { await call("POST", "/auth/logout", {}, { auth: true }); } catch { /* signing out locally is enough */ }
      setToken(null);
    },
    forget: () => setToken(null),
  };
}
