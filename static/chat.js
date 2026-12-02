/**
 * aiskillbox 자가 운영 채팅 패널 (Opus 5 · 실시간 · 백그라운드 턴).
 *
 * - 턴은 서버가 백그라운드로 끝까지 돈다. 폰 잠금·연결 끊김이면 저장해 둔 턴 id 로 GET /api/chat/turn/<id>?after=n 이어 받는다.
 * - 대상 스킬(`/#chat=skill:<slug>`): 대화 칩을 달고 첫 턴에 SKILL.md 가 실린다. 수정은 제안 카드 → [적용](PIN).
 * - 모든 동적 텍스트는 textContent 로만 넣는다 (HTML 문자열 삽입 API 는 쓰지 않는다 — 테스트가 문자열로 잡는다).
 */
(function () {
  const $ = (sel) => document.querySelector(sel);
  const fab = $("#chat-fab");
  const panel = $("#chat-panel");
  const backdrop = $("#chat-backdrop");
  const closeBtn = $("#chat-close");
  const closeBottom = $("#chat-close-bottom");
  const form = $("#chat-form");
  const input = $("#chat-input");
  const sendBtn = $("#chat-send");
  const pinBtn = $("#chat-pin-btn");
  const logEl = $("#chat-log");
  const stateText = $("#chat-state-text");
  const stateDot = $("#chat-state-dot");
  const sessionTag = $("#chat-session-tag");
  const stopBtn = $("#chat-stop");
  const newBtn = $("#chat-new");
  const targetBar = $("#chat-target");
  const targetLabel = $("#chat-target-label");
  const targetClear = $("#chat-target-clear");

  if (!fab || !panel) return;

  const IS_NARROW = () => window.innerWidth <= 640;
  const STORE_KEY = "aiskillbox_chat_session";
  const CONV_KEY = "aiskillbox_chat_conv";
  const TURN_KEY = "aiskillbox_chat_turn";
  const FINAL = { done: 1, error: 1, cancelled: 1 };

  let _sending = false;      // 중복 전송 가드
  let _pendingPinText = "";  // PIN 요구로 막힌 요청 — 인증 성공 시 자동 재전송
  let _abort = null;         // 진행 중 SSE 중단용
  let _target = null;        // {kind:'skill', slug} — 대상 칩
  let _liveTurnId = null;    // 지금 붙어 있는 턴 id (중지 버튼이 취소할 대상)

  // ── 작은 DOM 헬퍼 (전부 textContent) ─────────────────────
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }

  // ── 열기 / 닫기 / 키보드 ─────────────────────────────────
  function openPanel(focusInput) {
    panel.classList.add("open");
    panel.setAttribute("aria-hidden", "false");
    if (backdrop) {
      backdrop.classList.add("open");
      backdrop.setAttribute("aria-hidden", "false");
    }
    document.body.classList.add("chat-open");
    document.body.style.overflow = "hidden";
    fab.classList.add("is-close");
    fab.textContent = "✕";
    fab.setAttribute("aria-label", "채팅 닫기");
    fab.title = "채팅 닫기";
    loadStatus();
    loadHistory();
    logEl.scrollTop = logEl.scrollHeight;
    if (focusInput || !IS_NARROW()) input.focus();
  }

  function closePanel() {
    panel.classList.remove("open");
    panel.setAttribute("aria-hidden", "true");
    if (backdrop) {
      backdrop.classList.remove("open");
      backdrop.setAttribute("aria-hidden", "true");
    }
    document.body.classList.remove("chat-open");
    document.body.style.overflow = "";
    input.blur();
    panel.style.setProperty("--kb", "0px");
    fab.classList.remove("is-close");
    fab.textContent = "💬";
    fab.setAttribute("aria-label", "자가 운영 채팅");
    fab.title = "채팅으로 운영·설정 편집";
  }

  // 키보드가 올라오면 시트를 키보드 위로 올린다 (맥박 web.css 와 같은 visualViewport 방식)
  const vv = window.visualViewport;
  function adjustForKeyboard() {
    if (!vv || !panel.classList.contains("open")) return;
    const kb = Math.max(0, Math.round(window.innerHeight - vv.height - vv.offsetTop));
    panel.style.setProperty("--kb", kb + "px");
    if (kb > 0) requestAnimationFrame(() => { logEl.scrollTop = logEl.scrollHeight; });
  }
  if (vv) {
    vv.addEventListener("resize", adjustForKeyboard);
    vv.addEventListener("scroll", adjustForKeyboard);
  }
  input.addEventListener("focus", () => {
    setTimeout(adjustForKeyboard, 60);
    setTimeout(adjustForKeyboard, 350);
  });
  input.addEventListener("blur", () => {
    setTimeout(() => { if (panel.classList.contains("open")) adjustForKeyboard(); }, 60);
  });

  (function initSwipeClose() {
    const zones = [panel.querySelector(".chat-grip"), panel.querySelector(".chat-header")];
    let startY = null;
    for (const z of zones) {
      if (!z) continue;
      z.addEventListener("touchstart", (ev) => { startY = ev.touches[0].clientY; }, { passive: true });
      z.addEventListener("touchmove", (ev) => {
        if (startY === null) return;
        if (ev.touches[0].clientY - startY > 70) { startY = null; closePanel(); }
      }, { passive: true });
      z.addEventListener("touchend", () => { startY = null; }, { passive: true });
    }
  })();

  function toggle() {
    if (panel.classList.contains("open")) closePanel();
    else openPanel();
  }

  // ── 세션 토큰 · 대화 키 · 저장된 턴 ───────────────────────
  function getToken() {
    try { return localStorage.getItem(STORE_KEY) || null; } catch (_) { return null; }
  }
  function setToken(t) {
    try {
      if (t) localStorage.setItem(STORE_KEY, t);
      else localStorage.removeItem(STORE_KEY);
    } catch (_) {}
    refreshSessionTag();
  }
  function refreshSessionTag() {
    sessionTag.hidden = !getToken();
  }
  function convId() {
    try {
      let c = localStorage.getItem(CONV_KEY);
      if (!c) {
        c = "c" + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
        localStorage.setItem(CONV_KEY, c);
      }
      return c;
    } catch (_) {
      return "c-nostorage";
    }
  }
  function saveTurn(t) { try { localStorage.setItem(TURN_KEY, JSON.stringify(t)); } catch (_) {} }
  function loadTurn() {
    try {
      const t = JSON.parse(localStorage.getItem(TURN_KEY) || "null");
      return t && typeof t.id === "string" ? t : null;
    } catch (_) { return null; }
  }
  function clearTurn() { try { localStorage.removeItem(TURN_KEY); } catch (_) {} }

  // ── 대상 칩 ──────────────────────────────────────────────
  function setTarget(t) {
    _target = t;
    if (!targetBar) return;
    targetBar.hidden = !t;
    if (t) targetLabel.textContent = "📄 대상: " + t.slug + " (이 스킬 전용 대화)";
  }
  if (targetClear) targetClear.addEventListener("click", () => {
    setTarget(null);
    appendMsg("system", "대상을 해제했어요. 일반 운영 대화로 돌아갑니다.");
  });

  // ── 이전 대화 · 상태 · PIN ───────────────────────────────
  let _historyLoaded = false;
  async function loadHistory() {
    if (_historyLoaded) return;
    const token = getToken();
    if (!token) {
      if (!logEl.querySelector(".chat-history-hint")) {
        const hint = el("div", "chat-msg system chat-history-hint", "🔐 [PIN 입력] 후 이전 대화를 열람할 수 있어요.");
        logEl.appendChild(hint);
      }
      return;
    }
    try {
      const r = await fetch("/api/chat/history?limit=50", { headers: { "X-Session-Token": token } });
      if (r.status === 401) { setToken(null); return; }
      const j = await r.json();
      if (!j.ok || !Array.isArray(j.items) || !j.items.length) { _historyLoaded = true; return; }
      logEl.appendChild(el("div", "chat-msg system", "─── 이전 대화 (" + j.items.length + "건) ───"));
      for (const it of j.items) {
        const role = it.role === "user" ? "user" : it.role === "assistant" ? "assistant" : "system";
        const text = typeof it.content === "string" ? it.content : JSON.stringify(it.content);
        appendMsg(role, text);
      }
      logEl.appendChild(el("div", "chat-msg system", "─── 여기부터 새 대화 ───"));
      logEl.scrollTop = logEl.scrollHeight;
      _historyLoaded = true;
    } catch (_) {}
  }

  async function loadStatus() {
    try {
      const r = await fetch("/api/chat/status");
      const j = await r.json();
      if (!j.configured) {
        stateText.textContent = "ADMIN_PIN 미설정";
        stateDot.dataset.state = "crit";
        return;
      }
      if (!j.key_present) {
        stateText.textContent = "LLM 키 없음 — ⚙️ 설정에서 GEMINI_API_KEY";
        stateDot.dataset.state = "warn";
        return;
      }
      const labels = { claude_cli: (j.model_label || "Opus 5") + " · 실시간", anthropic: "Opus 대기", gemini: "Gemini 2.5 대기", ollama: "로컬 폴백 대기" };
      stateText.textContent = labels[j.provider] || "대기";
      stateDot.dataset.state = "ok";
    } catch (_) {
      stateText.textContent = "상태 조회 실패";
      stateDot.dataset.state = "crit";
    }
  }

  async function askPin() {
    // PIN 값은 UI 에 적지 않는다 (보안).
    const pin = window.prompt("PIN 입력");
    if (!pin) return false;
    const r = await fetch("/api/chat/pin", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pin }),
    });
    const j = await r.json();
    if (j.ok && j.session_token) {
      setToken(j.session_token);
      appendMsg("system", "🔓 세션 활성 — 쓰기 명령 가능 (30분 유지)");
      _historyLoaded = false;
      loadHistory();
      if (_pendingPinText) {
        const retry = _pendingPinText;
        _pendingPinText = "";
        appendMsg("system", "↻ 직전 요청을 다시 실행할게요.");
        sendMessage(retry);
      }
      return true;
    }
    appendMsg("system", "❌ PIN 인증 실패: " + (j.error || ""));
    return false;
  }

  // ── 메시지 말풍선 ────────────────────────────────────────
  function copyText(text) {
    const done = () => appendMsg("system", "📋 복사했어요.");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, () => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  }
  function fallbackCopy(text, done) {
    const ta = el("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (_) {}
    ta.remove();
  }
  function addCopyButton(div, getText) {
    const bar = el("div", "chat-msg-actions");
    const btn = el("button", "chat-copy", "복사");
    btn.type = "button";
    btn.addEventListener("click", () => copyText(getText()));
    bar.appendChild(btn);
    div.appendChild(bar);
  }

  function foldTools(ul) {
    const items = Array.from(ul.children).filter((n) => n.tagName === "LI");
    const LIMIT = 3;
    if (items.length <= LIMIT) return;
    items.forEach((li, i) => { li.hidden = i >= LIMIT && li.dataset.open !== "1"; });
    let more = ul.querySelector(".chat-tool-more");
    if (!more) {
      more = el("button", "chat-tool-more");
      more.type = "button";
      more.addEventListener("click", () => {
        const expanded = more.dataset.expanded === "1";
        items.forEach((li, i) => { if (i >= LIMIT) li.hidden = expanded; });
        more.dataset.expanded = expanded ? "0" : "1";
        more.textContent = expanded ? "도구 결과 " + items.length + "건 펼치기" : "접기";
      });
      ul.appendChild(more);
    }
    more.textContent = "도구 결과 " + items.length + "건 펼치기";
    more.dataset.expanded = "0";
  }

  function toolLine(tc) {
    const li = el("li", null, (tc.ok ? "✅ " : "⚠️ ") + tc.name + " — " + (tc.summary || ""));
    return li;
  }

  function appendMsg(role, text, extra) {
    const div = el("div", "chat-msg " + role);
    div.textContent = text;
    if (extra && extra.tool_calls && extra.tool_calls.length) {
      const ul = el("ul", "chat-tool-list");
      for (const tc of extra.tool_calls) ul.appendChild(toolLine(tc));
      div.appendChild(ul);
      foldTools(ul);
    }
    logEl.appendChild(div);
    if (role === "assistant") addCopyButton(div, () => text);
    logEl.scrollTop = logEl.scrollHeight;
    return div;
  }

  const STEP_NAMES = ["accept", "run", "done"];
  const STEP_LABELS = { accept: "접수", run: "실행", done: "완료" };

  /** 스트리밍 말풍선 — 단계 줄 / 상태 / 본문 / 도구 목록 / 제안 카드. */
  function streamBubble() {
    const div = el("div", "chat-msg assistant");
    const steps = el("div", "chat-steps");
    const stepEls = {};
    for (const name of STEP_NAMES) {
      const s = el("span", "chat-step", STEP_LABELS[name]);
      s.dataset.state = "idle";
      stepEls[name] = s;
      steps.appendChild(s);
    }
    const elapsed = el("span", "chat-elapsed", "");
    steps.appendChild(elapsed);
    const status = el("div", "chat-stream-status", "● 연결 중…");
    const body = el("span", "chat-stream-body");
    const tools = el("ul", "chat-tool-list");
    tools.hidden = true;
    div.append(steps, status, body, tools);
    logEl.appendChild(div);
    logEl.scrollTop = logEl.scrollHeight;
    const ui = {
      div, status, body, tools, elapsed, stepEls,
      acc: "", toolCalls: [], rendered: new Set(), t0: Date.now(), timer: null,
      finished: false, turnId: null, following: false,
    };
    ui.timer = setInterval(() => {
      elapsed.textContent = "경과 " + Math.round((Date.now() - ui.t0) / 1000) + "초";
    }, 1000);
    return ui;
  }

  function setStep(ui, name, state) {
    const s = ui.stepEls[name];
    if (s) s.dataset.state = state;
  }

  function finishUi(ui) {
    ui.finished = true;
    if (ui.timer) { clearInterval(ui.timer); ui.timer = null; }
    if (ui.status && ui.status.isConnected) ui.status.remove();
  }

  function stick(ui) {
    if (ui.atBottom !== false) logEl.scrollTop = logEl.scrollHeight;
  }

  // ── 이벤트 처리 (SSE · 재접속 공통) ──────────────────────
  function handle(ev, ui) {
    if (ev.seq && ui.turnId) saveTurn({ id: ui.turnId, after: ev.seq });
    switch (ev.type) {
      case "turn":
        ui.turnId = ev.id;
        _liveTurnId = ev.id;
        saveTurn({ id: ev.id, after: 0 });
        setStep(ui, "accept", "done");
        setStep(ui, "run", "active");
        break;
      case "status":
        if (ui.status.isConnected) ui.status.textContent = "● " + ev.text;
        break;
      case "delta":
        ui.acc += ev.text;
        ui.body.textContent = ui.acc;
        if (ui.status.isConnected) ui.status.textContent = "● 답하는 중…";
        stick(ui);
        break;
      case "reset":
        ui.acc = "";
        ui.body.textContent = "";
        break;
      case "tool":
        if (ev.phase === "start") {
          setStep(ui, "run", "active");
          if (ui.status.isConnected) ui.status.textContent = "🔧 " + ev.name + " 실행 중…";
        } else {
          ui.toolCalls.push(ev);
          ui.tools.hidden = false;
          ui.tools.appendChild(toolLine(ev));
          foldTools(ui.tools);
          stick(ui);
        }
        break;
      case "cancelled":
        finishUi(ui);
        setStep(ui, "run", "done");
        ui.body.textContent = (ui.acc ? ui.acc + "\n\n" : "") + "■ 취소했어요.";
        clearTurn();
        break;
      case "done":
        finishUi(ui);
        setStep(ui, "run", "done");
        setStep(ui, "done", "done");
        ui.body.textContent = ev.reply || ui.acc || "(빈 응답)";
        if (ev.tool_calls && ev.tool_calls.length && !ui.toolCalls.length) {
          ui.tools.hidden = false;
          for (const tc of ev.tool_calls) ui.tools.appendChild(toolLine(tc));
          foldTools(ui.tools);
        }
        ui.toolCalls = ev.tool_calls || ui.toolCalls;
        addCopyButton(ui.div, () => ui.body.textContent);
        renderProposals(ui);
        clearTurn();
        if (ui.toolCalls.some((tc) => !tc.ok && /세션|PIN/.test(tc.summary || ""))) {
          _pendingPinText = ui.userText || "";
          appendMsg("system", "🔐 PIN 1회 입력이 필요해요. [PIN 입력] 버튼을 눌러주세요. 인증되면 방금 요청을 자동으로 다시 실행해요.");
        }
        stick(ui);
        break;
      case "error":
        finishUi(ui);
        ui.body.textContent = "❌ " + (ev.message || "응답 실패") + (ev.hint ? "\n" + ev.hint : "");
        clearTurn();
        break;
      default:
        break;   // ping 등
    }
  }

  // ── 제안 카드 (diff 미리보기 → [적용] / [취소]) ──────────────
  function renderProposals(ui) {
    for (const tc of ui.toolCalls) {
      if (!tc.proposal_id || ui.rendered.has(tc.proposal_id)) continue;
      ui.rendered.add(tc.proposal_id);
      fetch("/api/chat/proposals/" + encodeURIComponent(tc.proposal_id))
        .then((r) => r.json())
        .then((j) => { if (j && j.ok && j.proposal) ui.div.appendChild(proposalCard(j.proposal)); })
        .catch(() => {});
    }
  }

  function proposalCard(p) {
    const card = el("div", "chat-diff");
    const head = el("div", "chat-diff-head");
    const title = el("span", "chat-diff-title", "스킬 수정 제안 · " + p.slug);
    const counts = el("span", "chat-diff-count", "+" + p.added + " −" + p.removed);
    const toggle = el("button", "chat-diff-toggle", "펼치기");
    toggle.type = "button";
    head.append(title, counts, toggle);
    const summary = el("div", "chat-diff-summary", p.summary || "");
    const body = el("div", "chat-diff-body");
    body.hidden = true;
    for (const line of String(p.diff || "").split("\n")) {
      const row = el("div", "dl", line);
      if (line.startsWith("+") && !line.startsWith("+++")) row.classList.add("add");
      else if (line.startsWith("-") && !line.startsWith("---")) row.classList.add("del");
      else if (line.startsWith("@@")) row.classList.add("hunk");
      body.appendChild(row);
    }
    const actions = el("div", "chat-diff-actions");
    const applyBtn = el("button", "btn-primary", "적용");
    applyBtn.type = "button";
    const cancelBtn = el("button", "btn-secondary", "취소");
    cancelBtn.type = "button";
    const result = el("div", "chat-diff-result");
    actions.append(applyBtn, cancelBtn);
    card.append(head, summary, body, actions, result);

    toggle.addEventListener("click", () => {
      body.hidden = !body.hidden;
      toggle.textContent = body.hidden ? "펼치기" : "접기";
    });
    const lock = () => { applyBtn.disabled = true; cancelBtn.disabled = true; };
    applyBtn.addEventListener("click", () => applyProposal(p, { applyBtn, cancelBtn, result, lock }));
    cancelBtn.addEventListener("click", async () => {
      lock();
      try {
        await fetch("/api/chat/proposals/" + encodeURIComponent(p.id) + "/discard", { method: "POST" });
      } catch (_) {}
      result.textContent = "취소했어요 — 스킬은 그대로예요.";
    });
    return card;
  }

  function postApply(pid, token) {
    return fetch("/api/chat/proposals/" + encodeURIComponent(pid) + "/apply", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Session-Token": token || "" },
      body: JSON.stringify({ session_token: token || "" }),
    });
  }

  async function applyProposal(p, ctl) {
    ctl.applyBtn.disabled = true;
    ctl.result.textContent = "적용 중…";
    let token = getToken();
    if (!token && !(await askPin())) {
      ctl.applyBtn.disabled = false;
      ctl.result.textContent = "PIN 인증이 필요해요.";
      return;
    }
    let r = await postApply(p.id, getToken());
    if (r.status === 401) {          // 세션 만료 — 한 번 더 PIN
      setToken(null);
      if (!(await askPin())) {
        ctl.applyBtn.disabled = false;
        ctl.result.textContent = "PIN 인증이 필요해요.";
        return;
      }
      r = await postApply(p.id, getToken());
    }
    const j = await r.json().catch(() => ({}));
    if (r.ok && j.ok) {
      ctl.lock();
      ctl.result.textContent = "✅ 적용했어요. ";
      const a = el("a", "chat-diff-link", "게시글 보기");
      a.href = "/skill/" + encodeURIComponent(j.slug || p.slug);
      ctl.result.appendChild(a);
      return;
    }
    ctl.result.textContent = "❌ " + (j.error || "적용 실패");
    if (r.status === 409 || r.status === 404) ctl.lock();   // 다시 제안받아야 함
    else ctl.applyBtn.disabled = false;
  }

  // ── 전송 · 이어 받기 ─────────────────────────────────────
  function sleep(ms) { return new Promise((res) => setTimeout(res, ms)); }

  /** 턴 이어 받기 — 연결이 끊겼거나 다른 화면에서 돌아왔을 때. 턴이 끝날 때까지 폴링. */
  async function followTurn(ui, tid) {
    if (ui.following) return;
    ui.following = true;
    _liveTurnId = tid;
    try {
      for (let i = 0; i < 600; i++) {          // 최대 약 15분
        if (ui.finished) return;
        const cur = loadTurn();
        if (!cur || cur.id !== tid) return;
        const r = await fetch("/api/chat/turn/" + tid + "?after=" + (cur.after || 0));
        if (r.status === 404) {
          finishUi(ui);
          clearTurn();
          ui.body.textContent = ui.acc || "⚠️ 턴 기록이 만료됐어요 (10분 보관). 다시 요청해 주세요.";
          return;
        }
        const j = await r.json();
        for (const ev of j.events || []) {
          handle(ev, ui);
          if (FINAL[ev.type]) return;
        }
        if (j.status !== "running") {
          if (!ui.finished) { finishUi(ui); clearTurn(); }
          return;
        }
        await sleep(1500);
      }
    } catch (_) {
      // 네트워크 일시 실패 — 저장된 턴은 남아 있으니 화면 복귀 때 다시 잇는다.
    } finally {
      ui.following = false;
    }
  }

  /** 저장된 턴이 있으면 말풍선을 만들어 이어 받는다 (화면 복귀·#chat=resume). */
  function resumeFromStorage() {
    const t = loadTurn();
    if (!t || _sending) return;
    if (logEl.querySelector('[data-turn="' + t.id + '"]')) return;
    const ui = streamBubble();
    ui.div.dataset.turn = t.id;
    ui.status.textContent = "● 이어 받는 중…";
    ui.turnId = t.id;
    followTurn(ui, t.id);
  }

  async function sendMessage(text, opts) {
    if (_sending) return;
    if (!text || !text.trim()) return;
    _sending = true;
    const retry = opts && opts.retry;
    if (!retry) appendMsg("user", text);
    input.value = "";
    sendBtn.disabled = true;
    if (stopBtn) stopBtn.hidden = false;

    const ui = streamBubble();
    ui.userText = text;
    let atBottom = true;
    const onScroll = () => {
      atBottom = logEl.scrollHeight - logEl.scrollTop - logEl.clientHeight < 60;
    };
    logEl.addEventListener("scroll", onScroll, { passive: true });
    ui.atBottom = true;
    const sync = setInterval(() => { ui.atBottom = atBottom; }, 200);

    const payload = { text, session_token: getToken(), conv_id: convId() };
    if (_target) payload.target = { kind: "skill", slug: _target.slug };

    let gotTurn = false;
    try {
      _abort = new AbortController();
      const r = await fetch("/api/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: _abort.signal,
      });
      if (r.status === 409) {
        const j = await r.json().catch(() => ({}));
        if (j.turn_id) {
          // 이 대화는 아직 답변 중 — 그 턴을 이어 받는다 (새로 보내지 않음)
          ui.div.dataset.turn = j.turn_id;
          ui.status.textContent = "● 아직 답변 중 — 이어 받는 중…";
          saveTurn({ id: j.turn_id, after: 0 });
          gotTurn = true;
          await followTurn(ui, j.turn_id);
          return;
        }
        throw new Error(j.error || "busy");
      }
      if (r.status === 400) {
        const j = await r.json().catch(() => ({}));
        if (_target) setTarget(null);
        finishUi(ui);
        ui.body.textContent = "❌ " + (j.error || "요청이 잘못됐어요");
        return;
      }
      if (!r.ok || !r.body) throw new Error("stream unavailable (" + r.status + ")");

      const reader = r.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      let final = false;
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf("\n\n")) >= 0) {
          const chunk = buf.slice(0, i);
          buf = buf.slice(i + 2);
          if (!chunk.startsWith("data:")) continue;   // ": open" / ": ping" 주석 무시
          let ev;
          try { ev = JSON.parse(chunk.slice(5).trim()); } catch (_) { continue; }
          if (ev.type === "turn") gotTurn = true;
          if (FINAL[ev.type]) final = true;
          handle(ev, ui);
        }
      }
      if (!final && !ui.finished && loadTurn()) {
        // 연결만 끊김 (폰 잠금 등) — 턴은 서버에서 계속 돈다. 저장된 id 로 이어 받는다.
        ui.status.textContent = "● 연결이 끊겼어요 — 이어 받는 중…";
        await followTurn(ui, loadTurn().id);
      } else if (!final && !ui.finished) {
        finishUi(ui);
        ui.body.textContent = ui.acc || "❌ 응답이 중간에 끊겼어요. 다시 시도해주세요.";
      }
    } catch (e) {
      if (e && e.name === "AbortError") {
        // [중지] — 취소 요청은 stopBtn 핸들러가 보냈다. 최종 상태를 끝까지 받는다.
        ui.status.textContent = "■ 취소 요청 — 마무리 중…";
        if (loadTurn()) await followTurn(ui, loadTurn().id);
      } else if (!gotTurn) {
        // 턴이 시작되기 전 실패 → 기존 단발 API 로 폴백 (구버전 서버 호환)
        try {
          const r2 = await fetch("/api/chat/message", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          const j = await r2.json();
          handle(j.ok
            ? { type: "done", reply: j.reply, tool_calls: j.tool_calls || [] }
            : { type: "error", message: j.error, hint: j.hint }, ui);
        } catch (e2) {
          finishUi(ui);
          ui.body.textContent = "❌ 네트워크 오류: " + e2.message;
        }
      } else {
        // 턴은 이미 시작됨 → 중복 전송 금지, 턴 id 로만 이어 받는다
        if (loadTurn()) await followTurn(ui, loadTurn().id);
        else { finishUi(ui); ui.body.textContent = "❌ 네트워크 오류: " + e.message; }
      }
    } finally {
      clearInterval(sync);
      logEl.removeEventListener("scroll", onScroll);
      if (!ui.finished) finishUi(ui);
      _abort = null;
      _liveTurnId = null;
      _sending = false;
      sendBtn.disabled = false;
      if (stopBtn) stopBtn.hidden = true;
      if (!IS_NARROW()) input.focus();
    }
  }

  function newConversation() {
    const old = convId();
    try {
      fetch("/api/chat/reset", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ conv_id: old }),
      }).catch(() => {});
    } catch (_) {}
    try { localStorage.removeItem(CONV_KEY); } catch (_) {}
    clearTurn();
    convId();
    appendMsg("system", "🆕 새 대화 — 이전 맥락을 비웠어요.");
  }

  async function cancelTurn() {
    const tid = _liveTurnId || (loadTurn() || {}).id;
    if (tid) {
      try { await fetch("/api/chat/turn/" + tid + "/cancel", { method: "POST" }); } catch (_) {}
    }
    if (_abort) _abort.abort();
  }

  // ── 해시 진입: #chat=skill:<slug> · #chat=resume ───────────
  function applyHash() {
    let v = "";
    try { v = decodeURIComponent(location.hash.replace(/^#/, "")); } catch (_) { return; }
    if (!v.startsWith("chat=")) return;
    const val = v.slice(5);
    history.replaceState(null, "", location.pathname + location.search);
    if (val === "resume") {
      openPanel(false);
      resumeFromStorage();
      return;
    }
    const m = /^skill:(.+)$/.exec(val);
    if (m) {
      setTarget({ kind: "skill", slug: m[1] });
      openPanel(false);
      appendMsg("system", "📄 “" + m[1] + "” 대상으로 대화를 시작해요. 첫 질문을 입력해 주세요.");
    }
  }

  // 채팅 닫는 방법 — FAB · 헤더 ✕ · 나가기 · 백드롭 · ESC
  fab.addEventListener("click", toggle);
  closeBtn.addEventListener("click", closePanel);
  if (closeBottom) closeBottom.addEventListener("click", closePanel);
  if (backdrop) backdrop.addEventListener("click", closePanel);
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && panel.classList.contains("open")) {
      ev.preventDefault();
      closePanel();
    }
  });
  pinBtn.addEventListener("click", askPin);
  if (stopBtn) stopBtn.addEventListener("click", cancelTurn);
  if (newBtn) newBtn.addEventListener("click", newConversation);
  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    sendMessage(input.value);
  });
  input.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter" && !ev.shiftKey) {
      if (ev.isComposing || ev.keyCode === 229) return;   // 한글 IME 이중 Enter 방지
      ev.preventDefault();
      sendMessage(input.value);
    }
  });

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) resumeFromStorage();           // 폰 잠금 해제 시 이어 받기
  });
  window.addEventListener("hashchange", applyHash);

  refreshSessionTag();
  applyHash();
  resumeFromStorage();

  // 실패 알림 딥링크 — /?diag=<job_id> 진입 시 채팅을 열고 진단 문구 프리필.
  try {
    const params = new URLSearchParams(location.search);
    const diag = params.get("diag");
    if (diag && /^[a-z0-9]{1,32}$/i.test(diag)) {
      openPanel(true);
      input.value = "잡 " + diag + " 실패했어. 원인 진단하고, 코드 수정이 필요하면 escalate_fix 로 고쳐줘.";
      appendMsg("system", "🔔 실패 알림에서 진입 — [전송] 을 누르면 진단을 시작해요. 수정 위임에는 PIN 1회 인증이 필요해요.");
      window.history.replaceState(null, "", location.pathname);
    }
  } catch (_) {}
})();
