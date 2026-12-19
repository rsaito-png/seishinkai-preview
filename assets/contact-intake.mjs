import { shouldCountLead, validateIntake, SERVICES } from "../../supabase/functions/site-contact-intake/shared.mjs";

const COPY = {
  name_required: "お名前を入力してください。",
  name_invalid: "お名前は80字以内で、改行は使えません。",
  email_required: "メールアドレスを入力してください。",
  email_invalid: "メールアドレスの形を確認してください。",
  body_required: "内容を入力してください。",
  body_invalid: "内容は2000字以内にしてください。",
  service_invalid: "相談したい事業を選び直してください。",
  rejected: "送信できませんでした。入力内容は残しています。時間をおいて再度お試しください。",
  rate_limited: "送信が集中しています。時間をおいて、もう一度お試しください。入力内容は残しています。",
  persist: "送信できませんでした。入力内容は残しています。時間をおいて再度お試しください。",
  network: "送信できませんでした。入力内容は残しています。通信を確認して、もう一度お試しください。",
  stopped: "送信は停止しています。受付の準備が終わるまで、このフォームからは送れません。",
};

function fieldMessage(fields) {
  if (!fields) return COPY.rejected;
  const order = ["name", "email", "service", "body"];
  for (const key of order) {
    if (fields[key]) return COPY[key + "_" + fields[key]] || COPY.rejected;
  }
  return COPY.rejected;
}

function messageFor(body) {
  if (body.code === "rate_limited") return COPY.rate_limited;
  if (body.code === "persist" || body.code === "not_configured") return body.code === "not_configured" ? COPY.stopped : COPY.persist;
  if (body.code === "invalid") return fieldMessage(body.fields);
  return COPY.rejected;
}

function successText(body) {
  const ref = body.reference ? "受付番号 " + body.reference + "。" : "";
  if (body.duplicate) return "同じ内容はすでに受け付けています。" + ref + "重複としては数えません。";
  return "受け付けました。" + ref + "内容は東京のデータベースに保存されました。通知メールは送りません。";
}

function readConfig() {
  const cfg = window.SEISHINKAI_CONTACT_INTAKE || {};
  const endpoint = typeof cfg.endpoint === "string" ? cfg.endpoint : "";
  return { enabled: cfg.enabled === true && endpoint.startsWith("https://"), endpoint };
}

// Page memory mirrors sessionStorage, so a browser that blocks or drops it
// (private mode, embedded browsers) still keeps the open time and the key.
const memoryStore = new Map();

function storageKey(name) {
  try {
    const stored = window.sessionStorage.getItem(name);
    if (stored != null && stored !== "") return stored;
  } catch {
    /* fall back to page memory */
  }
  return memoryStore.has(name) ? memoryStore.get(name) : null;
}

function storageSet(name, value) {
  memoryStore.set(name, String(value));
  try {
    window.sessionStorage.setItem(name, value);
  } catch {
    /* private mode still submits with the in-memory value */
  }
}

const DAY_MS = 24 * 60 * 60 * 1000;

// Reason codes only. Never include what the visitor typed.
const BLOCK_REASONS = new Set([
  "stopped",
  "validation",
  "honeypot",
  "too_fast",
  "network_error",
  "server_error",
  "rate_limited",
  "rejected",
]);

function trackBlocked(reason) {
  try {
    if (!BLOCK_REASONS.has(reason)) return;
    const gtag = typeof window !== "undefined" ? window.gtag : undefined;
    if (typeof gtag !== "function") return;
    gtag("event", "contact_form_blocked", { reason, form_id: "contact-intake", business: "contact" });
  } catch {
    /* analytics must never break the form */
  }
}

function serverReason(status, body) {
  const code = body && body.code;
  if (code === "rate_limited") return "rate_limited";
  if (code === "not_configured") return "stopped";
  if (code === "invalid") return "validation";
  if (code === "rejected") return "rejected";
  if (code === "persist" || status >= 500) return "server_error";
  return "rejected";
}

const SERVICE_FROM_QUERY = {
  kokyu: "オンライン呼吸法教室",
};

function applyServiceQuery(doc) {
  const select = doc.getElementById("contact-service");
  const view = doc.defaultView;
  if (!select || !view) return;
  let asked = "";
  try {
    asked = new URLSearchParams(view.location.search).get("service") || "";
  } catch {
    return;
  }
  const label = SERVICE_FROM_QUERY[asked] || asked;
  const match = [...select.options].find((option) => option.value === label || option.text === label);
  if (!match) return;
  select.value = match.value;
  const form = doc.getElementById("contact-intake");
  if (form && typeof form.scrollIntoView === "function") form.scrollIntoView({ block: "start" });
}

export function installContactIntake(doc = document) {
  const form = doc.getElementById("contact-intake");
  if (!form) return;
  applyServiceQuery(doc);
  const status = doc.getElementById("contact-status");
  const error = doc.getElementById("contact-error");
  const button = form.querySelector("button[type=submit]");
  let sending = false;
  let idem = storageKey("seishinkai-contact-idem") || crypto.randomUUID();
  storageSet("seishinkai-contact-idem", idem);
  const openedPrev = Number(storageKey("seishinkai-contact-opened"));
  let openedAt;
  if (!openedPrev || Date.now() - openedPrev < 0 || Date.now() - openedPrev > DAY_MS) {
    openedAt = Date.now();
    storageSet("seishinkai-contact-opened", String(openedAt));
  } else {
    openedAt = openedPrev;
  }

  function setError(text) {
    if (error) error.textContent = text || "";
    if (text && error) error.focus?.();
  }

  async function onSubmit() {
    if (sending) return;
    const cfg = readConfig();
    if (!cfg.enabled) {
      trackBlocked("stopped");
      if (status) status.textContent = COPY.stopped + "お電話 059-315-0697 をご利用ください。";
      if (button) button.disabled = true;
      return;
    }
    const data = new FormData(form);
    const input = {
      service: String(data.get("service") || ""),
      name: String(data.get("name") || ""),
      email: String(data.get("email") || ""),
      body: String(data.get("body") || ""),
      // The trap field is named so autofill does not treat it as a company or URL.
      // company_url stays as a fallback for a page cached before the rename.
      company_url: String(data.get("leave_blank_hp") || data.get("company_url") || ""),
      idempotency_key: idem,
      opened_at: openedAt,
      attribution: typeof globalThis.attributionPayload === "function" ? globalThis.attributionPayload(location.pathname) : undefined,
    };
    const validated = validateIntake(input);
    if (!validated.ok) {
      if (validated.spam) trackBlocked("honeypot");
      else trackBlocked("validation");
      setError(validated.spam ? COPY.rejected : fieldMessage(validated.errors));
      return;
    }
    if (dwellErrorSafe(input.opened_at)) {
      trackBlocked("too_fast");
      setError(COPY.rejected);
      return;
    }
    sending = true;
    form.setAttribute("aria-busy", "true");
    if (button) {
      button.disabled = true;
      button.textContent = "送信しています";
    }
    setError("");
    try {
      const response = await fetch(cfg.endpoint, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(input),
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok || body.ok !== true) {
        trackBlocked(serverReason(response.status, body));
        setError(messageFor(body));
        if (status) status.textContent = "";
        return;
      }
      if (status) status.textContent = successText(body);
      setError("");
      if (body.stored === true && body.duplicate !== true && body.test !== true && typeof window.gtag === "function") {
        const service = String(data.get("service") || "");
        const lead = { business: "contact" };
        if (SERVICES.includes(service)) lead.service = service;
        window.gtag("event", "generate_lead", lead);
      }
      if (shouldCountLead(body) && typeof window.gtag === "function") {
        window.gtag("event", "contact_inquiry_accepted", globalThis.inquiryAcceptedParams(location.pathname));
      }
      if (body.stored === true) {
        idem = crypto.randomUUID();
        storageSet("seishinkai-contact-idem", idem);
      }
    } catch {
      trackBlocked("network_error");
      setError(COPY.network);
    } finally {
      sending = false;
      form.setAttribute("aria-busy", "false");
      if (button) {
        button.disabled = !readConfig().enabled;
        button.textContent = "送信";
      }
    }
  }

  form.addEventListener("contact-intake-submit", onSubmit);
  if (readConfig().enabled) {
    if (button) button.disabled = false;
    if (status && status.textContent.includes("停止")) status.textContent = "送信すると、内容は東京のデータベースに保存されます。受付の処理は国外で行われる可能性があります。メールは送りません。";
  } else if (button) button.disabled = true;
}

function dwellErrorSafe(opened) {
  return Date.now() - Number(opened) < 2000;
}

if (typeof document !== "undefined") installContactIntake(document);
