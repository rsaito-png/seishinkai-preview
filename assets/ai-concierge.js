/* 星心会 公式HP 全ページ共通 AI案内窓口ウィジェット（本番版：テキスト会話＋マイク音声入力）
 * - Shadow DOM で各ページ固有のCSS（トップ・レオ・茶夢・梁山泊・金斗雲・AIコンサル等）と完全分離
 * - Supabase Edge Function `site-ai-concierge` 経由で応答（APIキー非露出）
 * - 個人情報入力ガード・1セッション発言上限・GA4計測・問合せフォームへの会話要約自動引き継ぎ対応
 */
(function () {
  if (window.__SEISHINKAI_AI_CONCIERGE_INSTALLED__) return;
  window.__SEISHINKAI_AI_CONCIERGE_INSTALLED__ = true;

  var cfg = window.SEISHINKAI_AI_CONCIERGE || {
    enabled: true,
    endpoint: 'https://zvrardoyxocmqhvyddnf.supabase.co/functions/v1/site-ai-concierge',
    maxTurns: 12
  };
  if (cfg.enabled !== true || typeof cfg.endpoint !== 'string' || !cfg.endpoint.startsWith('https://')) return;

  // 問合せフォームページでは、AI窓口からの会話要約があれば本文欄が空のときだけ自動入力
  function applyContactHandoff() {
    if (!/^\/contact(\/|$)/.test(location.pathname)) return;
    try {
      var saved = sessionStorage.getItem('seishinkai-ai-handoff');
      if (!saved) return;
      var bodyEl = document.querySelector('#contact-intake textarea[name="body"], #contact-body');
      if (bodyEl && !String(bodyEl.value || '').trim()) {
        bodyEl.value = '【AI案内窓口でのご相談内容】\n' + saved + '\n\n【追記・ご希望】\n';
        sessionStorage.removeItem('seishinkai-ai-handoff');
      }
    } catch (_) {}
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', applyContactHandoff);
  } else {
    applyContactHandoff();
  }

  // テスト用ページ自身の二重表示を防止
  if (/^\/design-gallery\/ai-concierge(\/|$)/.test(location.pathname)) return;

  var host = document.createElement('div');
  host.id = 'seishinkai-ai-concierge-host';
  document.body.appendChild(host);
  var shadow = host.attachShadow({ mode: 'open' });

  var STYLE = [
    ':host { all: initial; font-family: "Noto Sans JP", "Hiragino Kaku Gothic ProN", system-ui, sans-serif; }',
    '* { box-sizing: border-box; margin: 0; padding: 0; }',
    '.fab { position: fixed; right: 18px; bottom: 18px; z-index: 9990; display: inline-flex; align-items: center; gap: 10px; padding: 12px 18px; border-radius: 999px; border: 1.5px solid rgba(94,234,212,.6); background: #0c1224; color: #f4f1ec; font-family: inherit; font-size: 14px; font-weight: 800; cursor: pointer; box-shadow: 0 10px 28px rgba(0,0,0,.35); transition: transform .18s ease, box-shadow .18s ease; }',
    '.fab:hover { transform: translateY(-2px); box-shadow: 0 14px 32px rgba(0,0,0,.45); }',
    '.fab:focus-visible, button:focus-visible, textarea:focus-visible, a:focus-visible { outline: 2px solid #5eead4; outline-offset: 2px; }',
    '.dot { width: 10px; height: 10px; border-radius: 50%; background: #ff5c2a; animation: pulse 2.2s infinite; flex-shrink: 0; }',
    '@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(255,92,42,.65); } 70% { box-shadow: 0 0 0 10px rgba(255,92,42,0); } 100% { box-shadow: 0 0 0 0 rgba(255,92,42,0); } }',
    '.panel { position: fixed; right: 18px; bottom: 18px; width: 400px; height: min(620px, 84vh); z-index: 9995; background: #0d1326; color: #f4f1ec; border: 1px solid rgba(255,255,255,.16); border-radius: 18px; box-shadow: 0 22px 54px rgba(0,0,0,.55); display: flex; flex-direction: column; overflow: hidden; }',
    '.panel[hidden] { display: none; }',
    '.head { padding: 13px 16px; background: #131b33; border-bottom: 1px solid rgba(255,255,255,.1); display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-shrink: 0; }',
    '.head-title { font-size: 15px; font-weight: 800; display: flex; align-items: center; gap: 8px; }',
    '.head-sub { font-size: 11.5px; color: #9aa3b8; margin-top: 2px; }',
    '.head-acts { display: flex; align-items: center; gap: 6px; }',
    '.reset, .close { height: 32px; border-radius: 8px; border: 1px solid rgba(255,255,255,.16); background: transparent; color: #dcd9d2; cursor: pointer; font-family: inherit; font-size: 11.5px; font-weight: 700; padding: 0 9px; }',
    '.close { width: 32px; padding: 0; font-size: 18px; }',
    '.reset:hover, .close:hover { background: rgba(255,255,255,.08); }',
    '.notice { padding: 8px 14px; background: rgba(255,92,42,.12); border-bottom: 1px solid rgba(255,92,42,.25); font-size: 11.5px; color: #ffd7ca; line-height: 1.45; flex-shrink: 0; }',
    '.msgs { flex: 1; overflow-y: auto; padding: 14px 14px 28px; display: flex; flex-direction: column; gap: 12px; }',
    '.msg { max-width: 88%; padding: 11px 13px; border-radius: 14px; font-size: 14px; line-height: 1.65; white-space: pre-wrap; word-break: break-word; }',
    '.msg.ai { align-self: flex-start; background: #18223d; border: 1px solid rgba(255,255,255,.08); border-bottom-left-radius: 4px; }',
    '.msg.user { align-self: flex-end; background: #ff5c2a; color: #fff; border-bottom-right-radius: 4px; }',
    '.chips { display: flex; flex-wrap: wrap; gap: 7px; }',
    '.chip { border: 1px solid rgba(94,234,212,.42); background: rgba(94,234,212,.09); color: #d7fbf5; font-family: inherit; font-size: 12.5px; font-weight: 700; padding: 7px 11px; border-radius: 999px; cursor: pointer; text-align: left; }',
    '.card { margin-top: 10px; padding: 11px 12px; border-radius: 12px; background: #0d1326; border: 1px solid rgba(94,234,212,.32); }',
    '.card-title { font-size: 13.5px; font-weight: 800; color: #5eead4; margin-bottom: 3px; }',
    '.card-desc { font-size: 12px; color: #dcd9d2; margin-bottom: 9px; }',
    '.card-acts { display: flex; flex-direction: column; gap: 6px; }',
    '.btn-sub, .btn-main { display: flex; align-items: center; justify-content: center; padding: 9px 12px; border-radius: 9px; font-size: 12.5px; font-weight: 700; text-decoration: none; cursor: pointer; border: 0; font-family: inherit; }',
    '.btn-sub { background: rgba(255,255,255,.1); color: #f4f1ec; }',
    '.btn-main { background: #ff5c2a; color: #fff; }',
    '.vstat { padding: 6px 14px; background: rgba(255,92,42,.2); color: #ffbfa8; font-size: 12px; font-weight: 700; display: none; align-items: center; gap: 8px; flex-shrink: 0; }',
    '.vstat.on { display: flex; }',
    '.bar { padding: 10px 12px; background: #131b33; border-top: 1px solid rgba(255,255,255,.1); display: flex; align-items: flex-end; gap: 8px; flex-shrink: 0; }',
    '.mic { width: 42px; height: 42px; flex-shrink: 0; border-radius: 11px; border: 1px solid rgba(94,234,212,.45); background: rgba(94,234,212,.1); color: #5eead4; cursor: pointer; display: grid; place-items: center; }',
    '.mic.on { background: #ff5c2a; border-color: #ff5c2a; color: #fff; animation: pulse 1.2s infinite; }',
    '.mic[hidden] { display: none; }',
    '.inp { flex: 1; min-height: 42px; max-height: 100px; resize: none; border-radius: 11px; border: 1px solid rgba(255,255,255,.16); background: #0a1020; color: #f4f1ec; font-family: inherit; font-size: 15px; padding: 9px 12px; line-height: 1.4; }',
    '.send { height: 42px; padding: 0 14px; flex-shrink: 0; border-radius: 11px; border: 0; background: #ff5c2a; color: #fff; font-family: inherit; font-size: 13.5px; font-weight: 800; cursor: pointer; }',
    '.send:disabled { opacity: .45; cursor: not-allowed; }',
    '@media (max-width: 600px) { .fab { right: 14px; bottom: 14px; padding: 11px 15px; font-size: 13.5px; } .panel { right: 0; bottom: 0; width: 100vw; height: 88dvh; border-radius: 20px 20px 0 0; border-left: 0; border-right: 0; border-bottom: 0; } }'
  ].join('\n');

  shadow.innerHTML =
    '<style>' + STYLE + '</style>' +
    '<button type="button" class="fab" id="fab" aria-label="AIに聞いてみる"><span class="dot" aria-hidden="true"></span><span>AIに聞いてみる</span></button>' +
    '<section class="panel" id="panel" hidden aria-label="星心会 AI案内窓口">' +
      '<div class="head">' +
        '<div><div class="head-title"><span class="dot" aria-hidden="true"></span>星心会 AI案内窓口</div>' +
        '<div class="head-sub">話す・打つだけで、合う窓口をご案内します</div></div>' +
        '<div class="head-acts">' +
          '<button type="button" class="reset" id="reset" title="会話を最初からやり直す">リセット</button>' +
          '<button type="button" class="close" id="close" aria-label="閉じる">×</button>' +
        '</div>' +
      '</div>' +
      '<div class="notice">※ お名前・住所・詳しい病歴などの個人情報は入力せずにご相談ください。</div>' +
      '<div class="msgs" id="msgs"></div>' +
      '<div class="vstat" id="vstat"><span class="dot" aria-hidden="true"></span><span>お話しください…</span></div>' +
      '<div class="bar">' +
        '<button type="button" class="mic" id="mic" title="マイクで音声入力" aria-label="マイクで音声入力">' +
          '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/></svg>' +
        '</button>' +
        '<textarea class="inp" id="inp" rows="1" maxlength="500" placeholder="ご用件を入力、またはマイクで話す"></textarea>' +
        '<button type="button" class="send" id="send">送信</button>' +
      '</div>' +
    '</section>';

  var fab = shadow.getElementById('fab');
  var panel = shadow.getElementById('panel');
  var closeBtn = shadow.getElementById('close');
  var resetBtn = shadow.getElementById('reset');
  var msgs = shadow.getElementById('msgs');
  var inp = shadow.getElementById('inp');
  var sendBtn = shadow.getElementById('send');
  var micBtn = shadow.getElementById('mic');
  var vstat = shadow.getElementById('vstat');

  var sessionId = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : String(Date.now());
  var history = [];
  var busy = false;
  var turns = 0;

  function track(name, params) {
    try { if (typeof window.gtag === 'function') window.gtag('event', name, params || {}); } catch (_) {}
  }

  function scrollBottom() {
    requestAnimationFrame(function () { msgs.scrollTop = msgs.scrollHeight; });
  }

  function addMsg(role, text, card) {
    var el = document.createElement('div');
    el.className = 'msg ' + role;
    el.textContent = text;
    if (card && card.title) {
      var c = document.createElement('div');
      c.className = 'card';
      var t = document.createElement('div'); t.className = 'card-title'; t.textContent = card.title; c.appendChild(t);
      if (card.desc) { var d = document.createElement('div'); d.className = 'card-desc'; d.textContent = card.desc; c.appendChild(d); }
      var acts = document.createElement('div'); acts.className = 'card-acts';
      var detailUrl = (card.path && /^\/[a-zA-Z0-9/_-]+$/.test(card.path)) ? card.path : (card.url && /^https:\/\/(psr-seishinkai\.org|training\.psr-seishinkai\.org)\//.test(card.url) ? card.url : '');
      if (detailUrl) {
        var a = document.createElement('a'); a.className = 'btn-sub'; a.href = detailUrl; a.textContent = '詳細ページを見る →'; acts.appendChild(a);
      }
      var hb = document.createElement('button');
      hb.type = 'button';
      hb.className = 'btn-main';
      hb.textContent = 'この内容で問合せフォームへ進む';
      hb.addEventListener('click', function () {
        var summary = history.slice(-6).map(function (h) {
          return (h.role === 'user' ? '【ご相談】' : '【AI案内】') + h.text;
        }).join('\n');
        try { sessionStorage.setItem('seishinkai-ai-handoff', summary.slice(0, 1200)); } catch (_) {}
        track('ai_concierge_handoff', { page_path: location.pathname, service: card.service || '' });
        var target = '/contact/' + (card.service ? ('?service=' + encodeURIComponent(card.service)) : '');
        location.href = target;
      });
      acts.appendChild(hb);
      c.appendChild(acts);
      el.appendChild(c);
    }
    msgs.appendChild(el);
    scrollBottom();
    return el;
  }

  function welcome() {
    msgs.innerHTML = '';
    history = [];
    turns = 0;
    addMsg('ai', 'こんにちは。星心会のAI案内窓口です。\nご用件をそのままお話しいただくか、入力してください。どの事業が合うか迷っている段階でも大丈夫です。');
    var wrap = document.createElement('div');
    wrap.className = 'chips';
    [
      '子どもの発達・放課後デイ（レオ）',
      '家族の居場所・訪問支援（茶夢・金斗雲）',
      '働きながら暮らせる住まい（梁山泊）',
      '福祉事業所向け AI導入相談'
    ].forEach(function (label) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.textContent = label;
      b.addEventListener('click', function () { send(label); });
      wrap.appendChild(b);
    });
    msgs.appendChild(wrap);
    scrollBottom();
  }

  async function send(raw) {
    var text = String(raw || '').trim();
    if (!text || busy) return;
    if (turns >= (cfg.maxTurns || 12)) {
      addMsg('ai', '1回のご相談上限に達しました。詳しいご相談は問合せフォームまたはお電話（059-315-0697）をご利用ください。', {
        title: '星心会 総合窓口',
        desc: '電話 059-315-0697 ／ 問合せフォーム',
        path: '/contact/'
      });
      return;
    }
    busy = true;
    sendBtn.disabled = true;
    inp.value = '';
    turns++;
    history.push({ role: 'user', text: text });
    addMsg('user', text);
    var thinking = addMsg('ai', '確認しています…');
    track('ai_concierge_message', { page_path: location.pathname });

    try {
      var res = await fetch(cfg.endpoint, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          page_path: location.pathname,
          messages: history.slice(-10)
        })
      });
      var data = await res.json().catch(function () { return {}; });
      thinking.remove();
      if (!res.ok || !data.reply) {
        addMsg('ai', 'ただいま混み合っています。お急ぎの場合はお電話（059-315-0697）または問合せフォームをご利用ください。', {
          title: '星心会 総合窓口',
          desc: '電話 059-315-0697 ／ 問合せフォーム',
          path: '/contact/'
        });
      } else {
        history.push({ role: 'ai', text: data.reply });
        addMsg('ai', data.reply, data.card || null);
      }
    } catch (_) {
      thinking.remove();
      addMsg('ai', '通信エラーが発生しました。時間をおいてお試しいただくか、問合せフォームをご利用ください。');
    } finally {
      busy = false;
      sendBtn.disabled = false;
      inp.focus();
    }
  }

  fab.addEventListener('click', function () {
    panel.hidden = false;
    fab.style.display = 'none';
    if (!msgs.children.length) welcome();
    track('ai_concierge_open', { page_path: location.pathname });
    inp.focus();
  });
  closeBtn.addEventListener('click', function () {
    panel.hidden = true;
    fab.style.display = 'inline-flex';
  });
  resetBtn.addEventListener('click', function () {
    sessionId = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : String(Date.now());
    welcome();
    inp.focus();
  });
  sendBtn.addEventListener('click', function () { send(inp.value); });
  inp.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(inp.value); }
  });

  // Web Speech API voice input (ja-JP)
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    micBtn.hidden = true;
  } else {
    var recog = new SR();
    var listening = false;
    recog.lang = 'ja-JP';
    recog.interimResults = true;
    recog.continuous = false;
    recog.onstart = function () { listening = true; micBtn.classList.add('on'); vstat.classList.add('on'); };
    recog.onresult = function (e) {
      var t = '';
      for (var i = 0; i < e.results.length; i++) t += e.results[i][0].transcript;
      inp.value = t;
    };
    recog.onend = function () { listening = false; micBtn.classList.remove('on'); vstat.classList.remove('on'); inp.focus(); };
    recog.onerror = function () { listening = false; micBtn.classList.remove('on'); vstat.classList.remove('on'); };
    micBtn.addEventListener('click', function () {
      if (listening) recog.stop();
      else { try { recog.start(); } catch (_) {} }
    });
  }
})();
