// Unit checks for the contact form fixes. The browser module runs in Node with
// a tiny fake DOM, fake sessionStorage, a fake clock and a mocked fetch, so
// nothing reaches production, the database, or GA4.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
// In the browser, ../../supabase resolves from /assets/ to the site root.
// Node resolves it on disk, so load a copy whose import points at the repo file.
const sharedUrl = pathToFileURL(path.join(root, "supabase/functions/site-contact-intake/shared.mjs")).href;
const moduleCopy = path.join(mkdtempSync(path.join(tmpdir(), "contact-intake-")), "contact-intake.mjs");
writeFileSync(moduleCopy, readFileSync(path.join(root, "assets/contact-intake.mjs"), "utf8").replace('"../../supabase/functions/site-contact-intake/shared.mjs"', JSON.stringify(sharedUrl)));
const moduleUrl = pathToFileURL(moduleCopy).href;
const ENDPOINT = "https://intake.example.test/functions/v1/site-contact-intake";
const realNow = Date.now;
let loads = 0;

function makeStorage(mode) {
  if (mode === "throws") {
    return {
      getItem() { throw new Error("blocked"); },
      setItem() { throw new Error("blocked"); },
    };
  }
  const map = new Map();
  if (mode === "drops") return { getItem() { return null; }, setItem() {} };
  return {
    getItem(k) { return map.has(k) ? map.get(k) : null; },
    setItem(k, v) { map.set(k, String(v)); },
  };
}

function makeForm(values) {
  const listeners = {};
  const button = { disabled: true, textContent: "送信" };
  return {
    values,
    button,
    querySelector() { return button; },
    addEventListener(type, fn) { (listeners[type] ||= []).push(fn); },
    setAttribute() {},
    async submit() {
      for (const fn of listeners["contact-intake-submit"] || []) await fn();
      await new Promise((r) => setImmediate(r));
      await new Promise((r) => setImmediate(r));
    },
  };
}

async function setup({ storage = "normal", gtag = "record", enabled = true, reply } = {}) {
  const fields = { service: "決まっていない", name: "テスト太郎", email: "taro@example.com", body: "要点です。", leave_blank_hp: "" };
  const form = makeForm(fields);
  const status = { textContent: "送信は停止しています。" };
  const error = { textContent: "" };
  const elements = { "contact-intake": form, "contact-status": status, "contact-error": error };
  const doc = {
    defaultView: { location: { search: "" } },
    getElementById(id) { return elements[id] || null; },
  };
  const events = [];
  const requests = [];
  let clock = realNow();
  globalThis.Date.now = () => clock;
  globalThis.FormData = class {
    constructor(f) { this.f = f; }
    get(k) { return Object.hasOwn(this.f.values, k) ? this.f.values[k] : null; }
  };
  globalThis.location = { pathname: "/contact/", search: "" };
  globalThis.window = {
    sessionStorage: makeStorage(storage),
    SEISHINKAI_CONTACT_INTAKE: { enabled, endpoint: ENDPOINT },
  };
  if (gtag === "record") window.gtag = (...args) => events.push(args);
  if (gtag === "throws") window.gtag = () => { throw new Error("gtag broken"); };
  globalThis.fetch = async (url, init) => {
    requests.push(JSON.parse(init.body));
    if (reply === "network") throw new TypeError("Failed to fetch");
    const r = typeof reply === "function" ? reply() : { status: 200, body: { ok: true, stored: true, duplicate: false, lead_event: false, test: true, reference: "abcd1234" } };
    return { ok: r.status >= 200 && r.status < 300, status: r.status, json: async () => r.body };
  };
  const mod = await import(moduleUrl + "?load=" + ++loads);
  mod.installContactIntake(doc);
  return {
    fields, form, status, error, events, requests,
    advance(ms) { clock += ms; },
    blocked() { return events.filter((e) => e[0] === "event" && e[1] === "contact_form_blocked").map((e) => e[2]); },
    restore() { globalThis.Date.now = realNow; },
  };
}

test.afterEach(() => { globalThis.Date.now = realNow; });

test("sessionStorage that throws still submits after 2 seconds", async () => {
  const p = await setup({ storage: "throws" });
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 1);
  assert.ok(p.requests[0].opened_at <= Date.now() - 3000);
  assert.match(p.requests[0].idempotency_key, /^[0-9a-f-]{36}$/i);
  assert.match(p.status.textContent, /受け付けました/);
  assert.deepEqual(p.blocked(), []);
});

test("sessionStorage that silently drops values still submits after 2 seconds", async () => {
  const p = await setup({ storage: "drops" });
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 1);
  assert.match(p.status.textContent, /受け付けました/);
});

test("a genuinely fast submit is still stopped and reported as too_fast", async () => {
  const p = await setup({ storage: "throws" });
  p.advance(500);
  await p.form.submit();
  assert.equal(p.requests.length, 0);
  assert.deepEqual(p.blocked().map((e) => e.reason), ["too_fast"]);
});

test("normal sessionStorage still works", async () => {
  const p = await setup({ storage: "normal" });
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 1);
  assert.match(p.status.textContent, /受け付けました/);
});

test("honeypot markup avoids autofill and the payload keeps company_url", async () => {
  for (const file of ["contact/index.html", "_src/build.py"]) {
    const src = readFileSync(path.join(root, file), "utf8");
    const m = src.match(/<div class="hp"[^>]*>[\s\S]*?<\/div>/);
    assert.ok(m, file);
    const trap = m[0];
    assert.match(trap, /aria-hidden="true"/);
    assert.match(trap, /name="leave_blank_hp"/);
    assert.match(trap, /autocomplete="new-password"/);
    assert.match(trap, /tabindex="-1"/);
    assert.doesNotMatch(trap, /company/i);
    assert.doesNotMatch(trap, /url/i);
    assert.doesNotMatch(trap, /<label/);
  }
  const p = await setup();
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 1);
  assert.equal(p.requests[0].company_url, "");
  assert.equal(Object.hasOwn(p.requests[0], "leave_blank_hp"), false);
});

test("a filled trap is rejected before sending and reported as honeypot", async () => {
  const p = await setup();
  p.fields.leave_blank_hp = "https://spam.example";
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 0);
  assert.deepEqual(p.blocked().map((e) => e.reason), ["honeypot"]);
});

test("a cached page with the old company_url trap is still honoured", async () => {
  const p = await setup();
  delete p.fields.leave_blank_hp;
  p.fields.company_url = "https://spam.example";
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 0);
  assert.deepEqual(p.blocked().map((e) => e.reason), ["honeypot"]);
});

test("invalid input is reported as validation and carries no typed text", async () => {
  const p = await setup();
  p.fields.email = "not-an-email";
  p.advance(3000);
  await p.form.submit();
  assert.equal(p.requests.length, 0);
  const ev = p.blocked();
  assert.deepEqual(ev.map((e) => e.reason), ["validation"]);
  assert.deepEqual(Object.keys(ev[0]).sort(), ["business", "form_id", "reason"]);
  const text = JSON.stringify(ev);
  for (const secret of ["not-an-email", "テスト太郎", "要点"]) assert.equal(text.includes(secret), false);
});

test("server errors map to reason codes", async () => {
  const cases = [
    [429, "rate_limited", "rate_limited"],
    [500, "persist", "server_error"],
    [400, "rejected", "rejected"],
    [400, "invalid", "validation"],
    [503, "not_configured", "stopped"],
  ];
  for (const [status, code, reason] of cases) {
    const p = await setup({ reply: () => ({ status, body: { ok: false, stored: false, code } }) });
    p.advance(3000);
    await p.form.submit();
    assert.equal(p.requests.length, 1);
    assert.deepEqual(p.blocked().map((e) => e.reason), [reason], code);
  }
});

test("a network failure is reported as network_error", async () => {
  const p = await setup({ reply: "network" });
  p.advance(3000);
  await p.form.submit();
  assert.deepEqual(p.blocked().map((e) => e.reason), ["network_error"]);
  assert.match(p.error.textContent, /通信を確認/);
});

test("missing or throwing gtag never breaks the form", async () => {
  for (const gtag of ["missing", "throws"]) {
    const ok = await setup({ gtag, storage: "throws" });
    ok.advance(3000);
    await ok.form.submit();
    assert.equal(ok.requests.length, 1, gtag);
    assert.match(ok.status.textContent, /受け付けました/);
    const bad = await setup({ gtag });
    bad.fields.email = "";
    bad.advance(3000);
    await bad.form.submit();
    assert.equal(bad.requests.length, 0);
    assert.match(bad.error.textContent, /メールアドレスを入力してください/);
  }
});
