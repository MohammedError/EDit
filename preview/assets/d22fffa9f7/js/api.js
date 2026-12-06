// Talks to the awareness API (live) or simulates it in the browser (demo preview, no server).
//
// The live session token is a short-lived bearer token kept in memory and in sessionStorage (this tab only,
// cleared when the tab closes). It is never put in localStorage, cookies or URLs.

const TOKEN_KEY = "ea.session";

export class ApiError extends Error {
  constructor(code, status = 0, data = null, retryAfter = 0) {
    super(code);
    this.code = code;
    this.status = status;
    this.data = data || {};
    this.retryAfter = retryAfter;
  }
}

export function createApi(config, content) {
  return config.mode === "demo" ? createDemoApi(content, config) : createLiveApi(config.api_base);
}

// ---- Live ---------------------------------------------------------------------------------------------------

function createLiveApi(base) {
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
      throw new ApiError(code, response.status, data, retry);
    }
    return data;
  }

  async function blobUrl(path) {
    const response = await call("GET", path, undefined, { auth: true, raw: true });
    return URL.createObjectURL(await response.blob());
  }

  return {
    mode: "live",
    hasSession: () => Boolean(token),
    config: () => call("GET", "/config"),
    requestCode: (email, name, language) => call("POST", "/auth/request-code", { email, name, language }),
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
    certificateImage: (lang) => blobUrl(`/certificate/preview.png?lang=${lang}`),
    certificatePdf: (lang) => blobUrl(`/certificate/pdf?lang=${lang}`),
    async logout() {
      try { await call("POST", "/auth/logout", {}, { auth: true }); } catch { /* signing out locally is enough */ }
      setToken(null);
    },
    forget: () => setToken(null),
    verifyCertificate: (id) => call("GET", `/certificates/${encodeURIComponent(id)}`),
  };
}

// ---- Demo (preview build only: runs entirely in this tab, nothing leaves the browser) --------------------------

const DEMO_KEY = "ea.demo";
export const SAMPLE_ID = "EA-0000-0000-0000";

function createDemoApi(content, config) {
  let db = load();

  function load() {
    try { return JSON.parse(sessionStorage.getItem(DEMO_KEY)) || {}; } catch { return {}; }
  }
  function save() {
    try { sessionStorage.setItem(DEMO_KEY, JSON.stringify(db)); } catch { /* memory only */ }
  }
  const wait = (ms = 250) => new Promise((resolve) => window.setTimeout(resolve, ms));
  const sceneKeys = () => content.scenes.map((scene) => scene.key);
  const questionKeys = () => content.questions.map((q) => q.key);
  const question = (key) => content.questions.find((q) => q.key === key);
  const requireSession = () => {
    if (!db.session) throw new ApiError("unauthorized", 401);
    return db.session;
  };
  const today = () => new Date().toISOString().slice(0, 10);

  function reviewScenes(attempt) {
    const wrong = new Set(Object.entries(attempt.answers).filter(([, v]) => !v.correct).map(([k]) => question(k).scene));
    return sceneKeys().filter((key) => wrong.has(key));
  }

  function certificate(p) {
    if (!p.passed) return null;
    return {
      id: SAMPLE_ID,
      holder_name: p.name,
      language: p.language,
      title: content.title,
      completed_on: p.completed_on,
      issued_on: p.completed_on,
      status: "valid",
      verify_url: new URL(`verify/?id=${SAMPLE_ID}`, window.location.href.split("#")[0]).href,
      sample: true,
    };
  }

  function state() {
    const p = requireSession();
    const last = p.attempts[p.attempts.length - 1] || null;
    const seen = sceneKeys().filter((key) => p.seen.includes(key));
    return {
      participant: { name: p.name, language: p.language },
      content_version: content.version,
      stage: p.passed ? "passed" : seen.length === sceneKeys().length ? "assessment" : "scenes",
      scenes_seen: seen,
      scene_count: content.scenes.length,
      question_count: content.questions.length,
      pass_mark: content.pass_mark,
      attempts: p.attempts.filter((a) => !a.open).length,
      attempt: last && { number: last.number, answered: last.answers, total: content.questions.length, open: last.open },
      last_result: last && !last.open ? {
        correct: last.correct, total: content.questions.length, passed: last.passed, review: reviewScenes(last),
      } : null,
      certificate: certificate(p),
    };
  }

  const explain = (key, lang) => question(key)[lang].explain; // placeholders are filled by the interface

  return {
    mode: "demo",
    hasSession: () => Boolean(db.session),
    async config() {
      return { experience: { open: true }, report_contact: config.report_contact, report_channel: "" };
    },
    async requestCode(email, name, language) {
      await wait();
      const now = Date.now();
      if (db.pending && db.pending.email === email && now - db.pending.at < 60_000) {
        throw new ApiError("rate_limited", 429, {}, Math.ceil((60_000 - (now - db.pending.at)) / 1000));
      }
      const code = String(Math.floor(100000 + Math.random() * 900000));
      db.pending = { email, name, language, code, at: now, expires: now + 300_000, fails: 0 };
      save();
      return { status: "sent_if_eligible", expires_in: 300, resend_after: 60, demo_code: code };
    },
    async verifyCode(email, code) {
      await wait();
      const pending = db.pending;
      if (!pending || pending.email !== email || pending.fails >= 5) {
        throw new ApiError("too_many_attempts", 400, { attempts_left: 0 });
      }
      if (Date.now() > pending.expires || code !== pending.code) {
        pending.fails += 1;
        save();
        if (pending.fails >= 5) throw new ApiError("too_many_attempts", 400, { attempts_left: 0 });
        throw new ApiError("invalid_code", 400, { attempts_left: 5 - pending.fails });
      }
      const previous = db.session && db.session.email === email ? db.session : null;
      db.session = previous
        ? { ...previous, language: pending.language, name: previous.passed ? previous.name : pending.name }
        : { email, name: pending.name, language: pending.language, seen: [], attempts: [], passed: false };
      db.pending = null;
      save();
      return state();
    },
    async me() { await wait(120); return state(); },
    async updateMe(changes) {
      const p = requireSession();
      if (changes.language) p.language = changes.language;
      if (changes.name !== undefined && changes.name !== p.name) {
        if (p.passed) throw new ApiError("name_locked", 409);
        p.name = changes.name;
      }
      save();
      return state();
    },
    async markScene(scene) {
      await wait(150);
      const p = requireSession();
      if (!sceneKeys().includes(scene)) throw new ApiError("unknown_scene", 400);
      if (!p.seen.includes(scene)) p.seen.push(scene);
      save();
      return state();
    },
    async answer(key, option) {
      await wait(200);
      const p = requireSession();
      if (p.passed) throw new ApiError("already_completed", 409);
      if (p.seen.length < sceneKeys().length) throw new ApiError("scenes_incomplete", 409);
      const item = question(key);
      if (!item) throw new ApiError("unknown_question", 400);
      let attempt = p.attempts.find((a) => a.open);
      if (!attempt) {
        attempt = { number: p.attempts.length + 1, answers: {}, open: true };
        p.attempts.push(attempt);
      }
      if (!attempt.answers[key]) attempt.answers[key] = { option, correct: option === item.answer };
      save();
      const stored = attempt.answers[key];
      return {
        question: key, option: stored.option, correct: stored.correct, correct_option: item.answer,
        explain: { ar: explain(key, "ar"), en: explain(key, "en") },
        answered: Object.keys(attempt.answers).length, total: questionKeys().length,
      };
    },
    async submit() {
      await wait(300);
      const p = requireSession();
      const attempt = p.attempts.find((a) => a.open);
      if (!attempt) throw new ApiError("no_open_attempt", 409);
      if (Object.keys(attempt.answers).length !== questionKeys().length) throw new ApiError("assessment_incomplete", 409);
      attempt.correct = Object.values(attempt.answers).filter((a) => a.correct).length;
      attempt.passed = attempt.correct >= content.pass_mark;
      attempt.open = false;
      if (attempt.passed) {
        p.passed = true;
        p.completed_on = today();
      }
      save();
      return {
        passed: attempt.passed, correct: attempt.correct, total: questionKeys().length, pass_mark: content.pass_mark,
        review: reviewScenes(attempt), certificate: certificate(p), state: state(),
      };
    },
    async certificateImage(lang) {
      return new URL(`../certificates/sample-${lang}.png`, import.meta.url).href;
    },
    async certificatePdf(lang) {
      return new URL(`../certificates/sample-${lang}.pdf`, import.meta.url).href;
    },
    async logout() { db = {}; save(); },
    forget() { db.session = null; save(); },
    async verifyCertificate() { throw new ApiError("demo", 0); },
  };
}
