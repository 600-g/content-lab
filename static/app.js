// aiskillbox 클라이언트 v4.3
// - 순차 잡 큐: 제출 즉시 입력칸 비움 + 다중 잡 추적
// - Web Push: 백그라운드에서도 완료 알림
// - 설정 창: PIN 보호 API 키 편집

'use strict';

// ── DOM ────────────────────────────────────────────────
const form = document.getElementById('collect-form');
const urlInput = document.getElementById('url');
const submitBtn = document.getElementById('submit-btn');
const modeUrlBtn = document.getElementById('mode-url');
const modeTextBtn = document.getElementById('mode-text');
const paneUrl = document.getElementById('pane-url');
const paneText = document.getElementById('pane-text');
const textBody = document.getElementById('text-body');
const textTitle = document.getElementById('text-title');
const textOrigin = document.getElementById('text-origin');
const textCounter = document.getElementById('text-counter');
const hintUrl = document.getElementById('hint-url');
const hintText = document.getElementById('hint-text');
const modeBenchBtn = document.getElementById('mode-bench');
const paneBench = document.getElementById('pane-bench');
const benchUrl = document.getElementById('bench-url');
const benchNote = document.getElementById('bench-note');
const benchCounter = document.getElementById('bench-counter');
const hintBench = document.getElementById('hint-bench');
const BENCH_NOTE_MAX = 2000;  // 서버 prompt.BENCHMARK_NOTE_MAX 와 같은 값

const TEXT_MIN_LEN = 200;   // 서버 plain_text.TEXT_MIN_LEN 와 같은 값
const jobList = document.getElementById('job-list');
const jobEmpty = document.getElementById('job-empty');
const recentList = document.getElementById('recent-list');
const recentCount = document.getElementById('recent-count');
const recentEmpty = document.getElementById('recent-empty');

// 더보기 페이지 (폰: 탭 바 '더보기' → 오른쪽에서 push-in / 데스크톱: 본문 아래 카드)
const morePage = document.getElementById('more-page');
const moreTab = document.getElementById('more-tab');
const moreBack = document.getElementById('more-back');
const PHONE_MQ = window.matchMedia('(max-width: 720px)');

const IS_MOBILE = /iPad|iPhone|iPod|Android/i.test(navigator.userAgent)
  || (navigator.maxTouchPoints > 1 && /Mac/i.test(navigator.platform));

function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[c]);
}

// ── 서비스워커 + Web Push ───────────────────────────────
let _swReg = null;

function urlBase64ToUint8Array(base64String) {
  const padding = '='.repeat((4 - base64String.length % 4) % 4);
  const base64 = (base64String + padding).replace(/-/g, '+').replace(/_/g, '/');
  const raw = atob(base64);
  const out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

async function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) return;
  try {
    _swReg = await navigator.serviceWorker.register('/sw.js', {
      scope: '/', updateViaCache: 'none',
    });
  } catch (e) { console.warn('[aiskillbox] SW 등록 실패', e); }
}

// interactive=true 면 사용자 제스처 — 권한 팝업 허용 (iOS 필수)
async function setupPush(interactive) {
  if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) {
    return 'unsupported';
  }
  const reg = _swReg || await navigator.serviceWorker.ready;
  if (!reg) return 'no-sw';
  let perm = Notification.permission;
  if (perm === 'default') {
    if (!interactive) return 'default';
    try { perm = await Notification.requestPermission(); } catch { return 'error'; }
  }
  if (perm !== 'granted') return perm;
  try {
    let sub = await reg.pushManager.getSubscription();
    let isNew = false;
    if (!sub) {
      const r = await fetch('/api/push/vapid');
      const d = await r.json();
      if (!d.ok || !d.public_key) return 'no-vapid';
      sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(d.public_key),
      });
      isNew = true;
    }
    // 새 구독이거나 사용자가 명시적으로 켤 때만 서버 전송 (제출마다 중복 POST 방지)
    if (isNew || interactive) {
      await fetch('/api/push/subscribe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(sub),
      });
    }
    return 'granted';
  } catch (e) {
    console.warn('[aiskillbox] 푸시 구독 실패', e);
    return 'error';
  }
}

function pushStatusLabel(state) {
  return ({
    granted: '✅ 켜짐 — 백그라운드 알림 동작',
    denied: '❌ 차단됨 — 브라우저/OS 알림 설정에서 허용 필요',
    default: '🔔 알림 켜기를 눌러주세요',
    unsupported: '⚠️ 이 브라우저는 푸시 미지원',
    'no-vapid': '⚠️ 서버 푸시 키 미설정',
    'no-sw': '⚠️ 서비스워커 준비 안 됨',
    error: '⚠️ 구독 실패 — 다시 시도',
  }[state] || state);
}

// ── 포그라운드 피드백 (앱이 열려 있을 때 즉각 반응) ──────
function foregroundFeedback() {
  try { navigator.vibrate?.([120, 60, 120]); } catch {}
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.frequency.value = 880;
    gain.gain.setValueAtTime(0.0001, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.15, ctx.currentTime + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.4);
    osc.start(); osc.stop(ctx.currentTime + 0.4);
  } catch {}
}

// ── 화면 전환: #more / #settings 해시 ─────────────────────
// 열 때 history 에 한 칸 쌓고(state.pushed), 닫을 때 그 칸만 되돌린다.
// 해시로 직접 들어온 경우(/#more)는 뒤로 가기가 앱 밖으로 나가지 않게 replaceState 로 치운다.
function leaveHash(hash) {
  if (location.hash !== hash) return;
  if (history.state && history.state.pushed) history.back();
  else history.replaceState(null, '', location.pathname + location.search);
}
function enterHash(hash) {
  if (location.hash !== hash) history.pushState({ pushed: true }, '', hash);
}

function isMoreOpen() { return morePage.classList.contains('open'); }

function showMore() {
  morePage.classList.add('open');
  morePage.setAttribute('aria-hidden', 'false');
  moreTab.setAttribute('aria-expanded', 'true');
  loadHealth();
  loadRecent();
}
function hideMore() {
  morePage.classList.remove('open');
  morePage.setAttribute('aria-hidden', 'true');
  moreTab.setAttribute('aria-expanded', 'false');
  document.body.classList.remove('more-open');
}
function openMore(push = true) {
  showMore();
  if (PHONE_MQ.matches) document.body.classList.add('more-open');
  if (push) enterHash('#more');
}
function closeMore() {
  hideMore();
  leaveHash('#more');
}
moreTab.addEventListener('click', () => { isMoreOpen() ? closeMore() : openMore(); });
moreBack.addEventListener('click', closeMore);

// 수집 탭을 누르면 더보기만 닫는다 (같은 주소라 페이지 이동 없이 돌아옴)
document.querySelectorAll('[data-tab="collect"]').forEach(a => {
  a.addEventListener('click', e => {
    if (!isMoreOpen()) return;
    e.preventDefault();
    closeMore();
  });
});

// ── Notion 딥링크 (모바일이면 notion:// 시도 + 폴백) ────
function attachNotionHandlers() {
  document.querySelectorAll('a[data-app][data-web]').forEach(a => {
    if (a.dataset.bound) return;
    a.dataset.bound = '1';
    a.addEventListener('click', (e) => {
      const app = a.dataset.app, web = a.dataset.web;
      if (!IS_MOBILE || !app) return;
      e.preventDefault();
      const t = setTimeout(() => { if (!document.hidden) window.location.href = web; }, 900);
      const onVis = () => {
        if (document.hidden) { clearTimeout(t); document.removeEventListener('visibilitychange', onVis); }
      };
      document.addEventListener('visibilitychange', onVis);
      window.location.href = app;
    });
  });
}

// ── 잡 큐 ───────────────────────────────────────────────
let pollTimer = null;
let pollGen = 0;                              // 폴링 루프 세대 — 재호출 시 이전 루프 무효화
const _jobStates = {};                       // id → 직전 status (전이 감지용)
const _dismissed = new Set(                   // 사용자가 닫은 잡 카드
  JSON.parse(sessionStorage.getItem('aiskillbox.dismissed') || '[]'));

function _saveDismissed() {
  try { sessionStorage.setItem('aiskillbox.dismissed', JSON.stringify([..._dismissed])); } catch {}
}

function humanStage(s) {
  return ({
    queued: '큐 대기 중', scraping: '웹 스크래핑 중', running: '처리 중',
    completed: '완료', failed: '실패', interrupted: '중단됨',
  }[s] || s);
}

function jobBadge(item) {
  const r = item.result || {};
  if (item.status === 'queued') {
    return { cls: 'badge', text: item.queue_pos ? `░ 대기 ${item.queue_pos}번째` : '░ 대기 중' };
  }
  if (item.status === 'running') return { cls: 'badge warn', text: '▶ ' + humanStage(item.stage) };
  if (item.status === 'interrupted') return { cls: 'badge failed', text: '∎ 중단됨' };
  if (item.status === 'failed') return { cls: 'badge failed', text: '✖ 실패' };
  // completed
  if (r.partial_ok) return { cls: 'badge warn', text: '△ 부분 성공' };
  // skipped 는 2종: blocked(사전 차단 — 등록된 적 없음) / duplicate(중복 스킵).
  // 구버전은 둘 다 '이미 등록됨'으로 떠서 차단 URL이 등록된 것처럼 오인됐음.
  if (r.skipped) {
    if (r.skip_kind === 'blocked') return { cls: 'badge warn', text: '🚫 수집 불가' };
    return { cls: 'badge', text: '≡ 이미 등록됨' };
  }
  if (r.skill && r.skill.merged) return { cls: 'badge merged', text: '⇄ 합병됨' };
  return { cls: 'badge success', text: '✔ 완료' };
}

function isTerminal(status) {
  return status === 'completed' || status === 'failed' || status === 'interrupted';
}

function jobLabel(item) {
  if (item.input_kind === 'benchmark') {
    const note = (item.note || '').trim();
    const short = note.length > 40 ? note.slice(0, 40) + '…' : note;
    return `🔍 ${item.label || item.url}${short ? ` · ${short}` : ''}`;
  }
  if (item.input_kind === 'paste' || !item.url || item.url.startsWith('paste://')) {
    const n = item.text_length || 0;
    const t = (item.label || '').trim();
    return `✍️ ${t || '붙여넣은 텍스트'}${n ? ` · ${n}자` : ''}`;
  }
  return item.label || item.url;
}

function renderJobCard(item) {
  const b = jobBadge(item);
  const r = item.result || {};
  const skill = r.skill || {};
  const closable = isTerminal(item.status);
  const title = skill.title || skill.name || '';

  let detail = '';
  if (item.status === 'running' || item.status === 'queued') {
    detail = `<span class="job-elapsed">${item.elapsed}초 경과</span>`;
  } else if (item.status === 'completed' && !r.skipped) {
    const postUrl = r.post_url || (skill.name ? `/skill/${encodeURIComponent(skill.name)}` : '');
    const catalogLink = postUrl
      ? `<a class="job-link" href="${escapeHtml(postUrl)}">📖 읽기</a>` : '';
    detail = `${title ? `<span class="job-title">${escapeHtml(title)}</span>` : ''}
              ${r.message_ko ? `<span class="job-note">${escapeHtml(r.message_ko)}</span>` : ''}
              ${catalogLink}`;
  } else if (item.status === 'completed' && r.skipped) {
    const fallbackNote = r.skip_kind === 'blocked' ? '수집할 수 없는 URL' : '이미 등록된 스킬';
    detail = `<span class="job-note">${escapeHtml(r.message_ko || fallbackNote)}</span>`;
  } else {
    // failed / interrupted / partial
    const err = r.error_ko || item.error || '오류가 발생했어요';
    const hint = r.hint ? `<span class="job-hint">💡 ${escapeHtml(r.hint)}</span>` : '';
    // 붙여넣기 잡은 원문을 서버가 완료 시 지우므로 URL 재시도가 불가능하다.
    const retryBtn = (item.input_kind === 'paste' || !item.url)
      ? ''
      : `<button class="job-retry" data-url="${escapeHtml(item.url)}"
           data-note="${escapeHtml(item.input_kind === 'benchmark' ? (item.note || '') : '')}" type="button">🔄 다시 시도</button>`;
    detail = `<span class="job-err">🚨 ${escapeHtml(err)}</span>${hint}${retryBtn}`;
  }

  const id = escapeHtml(item.id);
  return `<li class="job-card" data-id="${id}">
    <div class="job-top">
      <span class="${b.cls}">${b.text}</span>
      ${closable ? `<button class="job-dismiss" data-id="${id}" aria-label="닫기">✕</button>` : ''}
    </div>
    <div class="job-url">${escapeHtml(jobLabel(item))}</div>
    <div class="job-detail">${detail}</div>
  </li>`;
}

function renderJobs(items) {
  const visible = items.filter(i => !_dismissed.has(i.id));
  if (visible.length === 0) {
    jobList.innerHTML = '';
    jobEmpty.classList.remove('hidden');
    return;
  }
  jobEmpty.classList.add('hidden');
  jobList.innerHTML = visible.map(renderJobCard).join('');
  attachNotionHandlers();
  jobList.querySelectorAll('.job-dismiss').forEach(btn => {
    btn.addEventListener('click', () => {
      _dismissed.add(btn.dataset.id);
      _saveDismissed();
      btn.closest('.job-card')?.remove();
      if (!jobList.children.length) jobEmpty.classList.remove('hidden');
    });
  });
  jobList.querySelectorAll('.job-retry').forEach(btn => {
    btn.addEventListener('click', () => (btn.dataset.note
      ? postCollect({ mode: 'benchmark', url: btn.dataset.url, note: btn.dataset.note })
      : submitUrl(btn.dataset.url)));
  });
}

// 활성 잡이 남았는지 boolean 반환 — startPolling 루프가 지속 여부 판단
async function pollJobs() {
  try {
    const resp = await fetch('/api/jobs/active');
    const d = await resp.json();
    if (!d.ok) return false;
    const items = d.items || [];

    // 완료 전이 감지 → 포그라운드 피드백 + 최근 목록 갱신
    let justFinished = false;
    for (const it of items) {
      const prev = _jobStates[it.id];
      if (prev && !isTerminal(prev) && isTerminal(it.status)) justFinished = true;
      _jobStates[it.id] = it.status;
    }
    renderJobs(items);
    if (justFinished) {
      foregroundFeedback();
      loadRecent();
    }
    return (d.active_count || 0) > 0;
  } catch (e) {
    console.warn(e);
    return true;  // 일시적 네트워크 오류 — 계속 폴 (성공 시 active 0 이면 자동 종료)
  }
}

// 세대(gen) 카운터로 중복/유실 방지 — startPolling 재호출 시 이전 루프는 스스로 종료
function startPolling() {
  const gen = ++pollGen;
  (async function loop() {
    if (gen !== pollGen) return;          // 더 최신 startPolling 에 밀림
    const more = await pollJobs();
    if (gen !== pollGen) return;          // await 중 밀림
    if (more) pollTimer = setTimeout(loop, 2000);
    else pollTimer = null;
  })();
}

// ── 입력 방식 (링크 / 텍스트) ───────────────────────────
let inputMode = 'url';

function setMode(mode) {
  inputMode = (mode === 'text' || mode === 'bench') ? mode : 'url';
  const isText = inputMode === 'text';
  const isBench = inputMode === 'bench';
  const isUrl = inputMode === 'url';
  if (paneUrl) paneUrl.hidden = !isUrl;
  if (paneText) paneText.hidden = !isText;
  if (paneBench) paneBench.hidden = !isBench;
  if (hintUrl) hintUrl.hidden = !isUrl;
  if (hintText) hintText.hidden = !isText;
  if (hintBench) hintBench.hidden = !isBench;
  for (const [btn, on] of [[modeUrlBtn, isUrl], [modeTextBtn, isText], [modeBenchBtn, isBench]]) {
    if (!btn) continue;
    btn.classList.toggle('on', on);
    btn.setAttribute('aria-selected', String(on));
  }
  try { localStorage.setItem('aiskillbox-input-mode', inputMode); } catch (_) {}
}

function updateTextCounter() {
  if (!textCounter || !textBody) return;
  const n = textBody.value.trim().length;
  const ok = n >= TEXT_MIN_LEN;
  textCounter.textContent = ok ? `${n}자 · 준비됨 ✓` : `${n}자 · 최소 ${TEXT_MIN_LEN}자`;
  textCounter.classList.toggle('ready', ok);
}

modeUrlBtn?.addEventListener('click', () => { setMode('url'); urlInput?.focus(); });
modeTextBtn?.addEventListener('click', () => { setMode('text'); textBody?.focus(); });
modeBenchBtn?.addEventListener('click', () => { setMode('bench'); benchUrl?.focus(); });

function updateBenchCounter() {
  if (!benchCounter || !benchNote) return;
  const n = benchNote.value.trim().length;
  benchCounter.textContent = `${n} / ${BENCH_NOTE_MAX}자`;
  benchCounter.classList.toggle('over', n > BENCH_NOTE_MAX);
}
benchNote?.addEventListener('input', updateBenchCounter);
textBody?.addEventListener('input', updateTextCounter);

// 링크칸에 본문을 통째로 붙여넣는 일이 흔하다 — 튕겨내지 말고 텍스트 탭으로 옮겨준다.
urlInput?.addEventListener('paste', (e) => {
  const pasted = (e.clipboardData || window.clipboardData)?.getData('text') || '';
  const looksLikeUrl = /^https?:\/\/\S+$/.test(pasted.trim());
  if (looksLikeUrl || pasted.trim().length < TEXT_MIN_LEN) return;
  e.preventDefault();
  setMode('text');
  if (textBody) {
    textBody.value = pasted;
    updateTextCounter();
    textBody.focus();
  }
});

try {
  setMode(localStorage.getItem('aiskillbox-input-mode') || 'url');
} catch (_) { setMode('url'); }
updateTextCounter();

async function postCollect(payload) {
  try {
    const resp = await fetch('/api/collect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!data.ok) throw new Error(data.error || '요청 실패');
    startPolling();
    return true;
  } catch (err) {
    alert('요청 실패: ' + err.message);
    return false;
  }
}

async function submitUrl(url) {
  url = (url || '').trim();
  if (!url) return;
  await postCollect({ url });
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const isText = inputMode === 'text';
  let payload;
  if (inputMode === 'bench') {
    const url = (benchUrl?.value || '').trim();
    const note = (benchNote?.value || '').trim();
    if (!/^https?:\/\/\S+$/.test(url)) {
      alert('분석할 링크(http/https)를 넣어 주세요');
      benchUrl?.focus();
      return;
    }
    if (!note) {
      alert('무엇을 알고 싶은지 설명/질문을 한 줄이라도 적어 주세요');
      benchNote?.focus();
      return;
    }
    if (note.length > BENCH_NOTE_MAX) {
      alert(`설명이 너무 깁니다 (${note.length}자) — 최대 ${BENCH_NOTE_MAX}자`);
      return;
    }
    payload = { mode: 'benchmark', url, note };
    if (benchUrl) benchUrl.value = '';
    if (benchNote) benchNote.value = '';
    benchNote?.blur();
    updateBenchCounter();
  } else if (isText) {
    const body = (textBody?.value || '').trim();
    if (body.length < TEXT_MIN_LEN) {
      alert(`텍스트가 너무 짧습니다 (${body.length}자) — 최소 ${TEXT_MIN_LEN}자`);
      textBody?.focus();
      return;
    }
    payload = {
      text: body,
      title: (textTitle?.value || '').trim(),
      url: (textOrigin?.value || '').trim(),
    };
    // 핵심: 제출 즉시 입력칸 비우기 — 기다리지 않고 다음 건 입력 가능
    if (textBody) textBody.value = '';
    if (textTitle) textTitle.value = '';
    if (textOrigin) textOrigin.value = '';
    textBody?.blur();
    updateTextCounter();
  } else {
    const url = urlInput.value.trim();
    if (!url) return;
    payload = { url };
    urlInput.value = '';
    urlInput.blur();
  }

  // 잠깐 버튼 피드백 (비활성화는 아주 짧게 — 연속 제출 막지 않음)
  const label = submitBtn.querySelector('.btn-label');
  const orig = label.textContent;
  label.textContent = '큐에 추가됨 ✓';
  setTimeout(() => { label.textContent = orig; }, 1100);

  // 권한 미결정일 때만 — 첫 제출에서 1회 권한 요청 (iOS 제스처 정책)
  // 이미 granted/denied 면 제출마다 재호출하지 않음
  if ('Notification' in window && Notification.permission === 'default') {
    setupPush(true).then(updateNotifRow);
  }

  await postCollect(payload);
});

// ── 시스템 상태 (더보기 + 사이드바 요약) ────────────────────
// 같은 값을 data-h 속성 요소 여러 곳(사이드바 카드·더보기 카드)에 그린다.
function setHealth(key, text, cls = 'muted') {
  document.querySelectorAll(`[data-h="${key}"]`).forEach(el => {
    el.textContent = text;
    el.className = cls;
  });
}
async function loadHealth() {
  try {
    const d = await (await fetch('/healthz')).json();
    const gemini = !!d.gemini_configured;
    setHealth('gemini', gemini ? '✅' : '❌', gemini ? 'dot ok' : 'dot bad');
    setHealth('jobs', `${d.active_jobs || 0} / 대기 ${d.queued_jobs || 0}`);
    setHealth('recent', (d.recent_count || 0) + '건');
    setHealth('push', d.push_configured ? `구독 ${d.push_subscriptions || 0}` : '미설정');
    const lib = d.library || {};
    setHealth('library', lib.total != null
      ? `${lib.total}건 · 임베딩 ${lib.embedded ?? '-'}` : '비활성');
  } catch {}
}
document.getElementById('health-refresh')?.addEventListener('click', loadHealth);

// ── 최근 수집 (더보기) ──────────────────────────────────
const recentSearchInput = document.getElementById('recent-search');
const gradeFiltersEl = document.getElementById('grade-filters');
let _recentCache = [];
let _filterGrade = 'all';
let _searchQuery = '';

async function loadRecent() {
  try {
    const d = await (await fetch('/api/recent')).json();
    _recentCache = d.items || [];
    _renderRecentList();
  } catch {}
}

function _filterRecent(items) {
  const q = _searchQuery.trim().toLowerCase();
  return items.filter(it => {
    if (_filterGrade !== 'all' && (it.grade || '') !== _filterGrade) return false;
    if (!q) return true;
    const hay = [it.skill_title, it.skill_name, it.category].filter(Boolean).join(' ').toLowerCase();
    return hay.includes(q);
  });
}

if (recentSearchInput) {
  recentSearchInput.addEventListener('input', (e) => {
    _searchQuery = e.target.value; _renderRecentList();
  });
}
if (gradeFiltersEl) {
  gradeFiltersEl.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-filter]');
    if (!btn) return;
    _filterGrade = btn.dataset.filter;
    gradeFiltersEl.querySelectorAll('button').forEach(b => b.classList.toggle('active', b === btn));
    _renderRecentList();
  });
}

function _renderRecentList() {
  const filtered = _filterRecent(_recentCache);
  if (recentCount) {
    recentCount.textContent = _recentCache.length > 0
      ? `${filtered.length}/${_recentCache.length}건` : '';
  }
  if (filtered.length === 0) {
    recentList.innerHTML = '';
    recentEmpty?.classList.remove('hidden');
    return;
  }
  recentEmpty?.classList.add('hidden');
  recentList.innerHTML = filtered.slice(0, 30).map(_renderRecentItem).join('');
  attachNotionHandlers();
}

function _renderRecentItem(item) {
  const grade = item.grade || 'C';
  const title = item.skill_title || item.skill_name || '(제목없음)';
  const mergePill = item.source_count > 1
    ? `<span class="merge-pill">🔀 ${item.source_count}</span>` : '';
  const cat = item.category ? `${item.category} · ` : '';
  const postUrl = item.post_url || (item.skill_name ? `/skill/${encodeURIComponent(item.skill_name)}` : '');
  const catalogLink = postUrl
    ? `<a href="${escapeHtml(postUrl)}">📖 읽기</a>` : '';
  // paste:// 는 진짜 URL 이 아니다 — 링크로 걸면 죽은 링크가 된다.
  const originLink = (item.url && !item.url.startsWith('paste://'))
    ? `<a href="${escapeHtml(item.url)}" target="_blank" rel="noopener">🔗 원본</a>`
    : (item.url ? '<span class="muted">✍️ 직접 입력</span>' : '');
  return `<li>
    <div class="row1">
      <span class="grade grade-${grade}">${grade}</span>
      <span class="title">${escapeHtml(title)}</span>
      ${mergePill}
    </div>
    <div class="meta">${escapeHtml(cat)}${escapeHtml(item.ts || '')}</div>
    <div class="actions">${catalogLink}${originLink}</div>
  </li>`;
}

// ── 설정 창 (PIN 보호) ──────────────────────────────────
const settingsModal = document.getElementById('settings-modal');
const settingsBackdrop = document.getElementById('settings-backdrop');
const settingsToggle = document.getElementById('settings-toggle');
const settingsClose = document.getElementById('settings-close');
const pinView = document.getElementById('settings-pin-view');
const fieldsView = document.getElementById('settings-fields-view');
const pinInput = document.getElementById('settings-pin-input');
const pinSubmit = document.getElementById('settings-pin-submit');
const pinError = document.getElementById('settings-pin-error');
const fieldsBox = document.getElementById('settings-fields');
const settingsSave = document.getElementById('settings-save');
const settingsMsg = document.getElementById('settings-msg');
const notifBtn = document.getElementById('notif-toggle');
const notifStatus = document.getElementById('notif-status');

let _pin = '';

function showSettings() {
  settingsModal.classList.remove('hidden');
  settingsBackdrop.classList.remove('hidden');
  document.body.style.overflow = 'hidden';
  pinView.classList.remove('hidden');
  fieldsView.classList.add('hidden');
  pinError.textContent = '';
  pinInput.value = '';
  settingsMsg.textContent = '';
  updateNotifRow();
  setTimeout(() => pinInput.focus(), 100);
}
function hideSettings() {
  settingsModal.classList.add('hidden');
  settingsBackdrop.classList.add('hidden');
  document.body.style.overflow = '';
  _pin = '';
}
function openSettings(push = true) {
  showSettings();
  if (push) enterHash('#settings');
}
function closeSettings() {
  hideSettings();
  leaveHash('#settings');
}
const settingsOpen = () => !settingsModal.classList.contains('hidden');
settingsToggle?.addEventListener('click', () => openSettings());
// 더보기·본문 어디서든 `[data-action="settings"]` 링크는 모달로 연다 (href 는 /#settings 폴백)
document.querySelectorAll('[data-action="settings"]').forEach(a => {
  a.addEventListener('click', e => { e.preventDefault(); hideMore(); openSettings(); });
});
settingsClose?.addEventListener('click', closeSettings);
settingsBackdrop?.addEventListener('click', closeSettings);

// 주소 해시로 화면 열기: /#more · /#settings (뒤로 가기도 여기로 온다)
function routeHash() {
  if (location.hash === '#more') {
    if (!isMoreOpen()) openMore(false);
  } else if (isMoreOpen()) {
    hideMore();
  }
  if (location.hash === '#settings') {
    if (!settingsOpen()) showSettings();
  } else if (settingsOpen()) {
    hideSettings();
  }
}
window.addEventListener('popstate', routeHash);

function renderSettingsFields(rows) {
  fieldsBox.innerHTML = rows.map(r => {
    const ph = r.kind === 'text'
      ? '' : (r.is_set ? `현재: ${escapeHtml(r.preview)} (바꿀 때만 입력)` : '미설정 — 입력');
    const val = r.kind === 'text' && r.is_set ? `value="${escapeHtml(r.preview)}"` : '';
    const type = r.kind === 'secret' ? 'password' : 'text';
    return `<label class="set-field">
      <span class="set-label">${escapeHtml(r.label)}
        ${r.is_set ? '<span class="set-on">●</span>' : '<span class="set-off">○</span>'}</span>
      <input type="${type}" data-key="${r.key}" data-kind="${r.kind}"
             placeholder="${escapeHtml(ph)}" ${val}
             autocomplete="off" autocapitalize="off" spellcheck="false">
      <span class="set-hint">${escapeHtml(r.hint)}</span>
    </label>`;
  }).join('');
}

async function doPinAuth() {
  const pin = pinInput.value.trim();
  if (!pin) { pinError.textContent = 'PIN 을 입력하세요'; return; }
  pinSubmit.disabled = true;
  try {
    const resp = await fetch('/api/settings/auth', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Admin-Pin': pin },
      body: '{}',
    });
    const d = await resp.json();
    if (!d.ok) { pinError.textContent = d.error || '인증 실패'; return; }
    _pin = pin;
    pinView.classList.add('hidden');
    fieldsView.classList.remove('hidden');
    renderSettingsFields(d.rows || []);
    loadInviteCodes();
  } catch (e) {
    pinError.textContent = '네트워크 오류';
  } finally {
    pinSubmit.disabled = false;
  }
}
pinSubmit?.addEventListener('click', doPinAuth);
pinInput?.addEventListener('keydown', e => { if (e.key === 'Enter') doPinAuth(); });

// ── 초대코드 관리 (v4.6 — 로그인 + PIN 이중 게이트) ─────────
const inviteList = document.getElementById('invite-list');

let _inviteRows = [];
function renderInviteCodes(rows) {
  if (!inviteList) return;
  _inviteRows = rows;
  if (!rows.length) {
    inviteList.innerHTML = '<li class="mini muted">발급된 코드가 없어요 — [+ 새 코드]로 만들어보세요.</li>';
    return;
  }
  inviteList.innerHTML = rows.map(r => `<li class="invite-row" data-code="${escapeHtml(r.code)}" data-sessions="${r.sessions}">
    <code class="invite-code">${escapeHtml(r.code)}</code>
    <span class="invite-meta">${escapeHtml(r.label || '')}</span>
    <div class="invite-usage">${inviteUsageHtml(r)}</div>
    <span class="invite-perms">
      <label><input type="radio" name="role-${escapeHtml(r.code)}" class="invite-role" value="admin" ${r.role === 'admin' ? 'checked' : ''}> 관리자</label>
      <label><input type="radio" name="role-${escapeHtml(r.code)}" class="invite-role" value="user" ${r.role !== 'admin' ? 'checked' : ''}> 일반</label>
      <label><input type="checkbox" class="invite-mcp" ${r.mcp ? 'checked' : ''}> MCP</label>
    </span>
    <span class="invite-acts">
      <button class="btn-secondary invite-copy" title="복사">복사</button>
      <button class="btn-secondary invite-del" title="삭제">삭제</button>
    </span>
  </li>`).join('');
}

// "이 코드가 어디에 붙어 있나" — 기기 · claude.ai 커넥터 · 클로드 코드
function _ago(ts) {
  if (!ts) return '';
  const d = (Date.now() - new Date(ts.replace(' ', 'T')).getTime()) / 1000;
  if (!isFinite(d)) return ts.slice(5, 16).replace('T', ' ');
  if (d < 3600) return `${Math.max(1, Math.round(d / 60))}분 전`;
  if (d < 86400) return `${Math.round(d / 3600)}시간 전`;
  return `${Math.round(d / 86400)}일 전`;
}
function inviteUsage(r) {
  const out = [];
  for (const d of (r.devices || [])) out.push({ icon: /iPhone|Android|iPad/.test(d.name) ? '📱' : '💻', text: d.name, when: d.last_seen });
  const c = r.connectors || {};
  if (c.count) out.push({ icon: '🔌', text: `claude.ai 커넥터 ${c.count}개`, when: c.last_refresh, key: true });
  if (r.mcp_last_used) out.push({ icon: '⌨️', text: '클로드 코드', when: r.mcp_last_used, key: true });
  return out;
}
function inviteUsageHtml(r) {
  const u = inviteUsage(r);
  if (!u.length) return '<span class="usage-none">아무 데도 안 붙음 — 지워도 영향 없음</span>';
  return u.map(x => `<span class="usage${x.key ? ' key' : ''}">${x.icon} ${escapeHtml(x.text)}<em>${_ago(x.when)}</em></span>`).join('');
}

async function patchInvite(code, body) {
  try {
    const d = await (await fetch(`/api/auth/codes/${encodeURIComponent(code)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', 'X-Admin-Pin': _pin },
      body: JSON.stringify(body),
    })).json();
    settingsMsg.textContent = d.ok ? `${code} 권한 저장됨` : (d.error || '저장 실패');
  } catch { settingsMsg.textContent = '네트워크 오류'; }
  loadInviteCodes();
}

inviteList?.addEventListener('change', (e) => {
  const row = e.target.closest('.invite-row');
  if (!row) return;
  const code = row.dataset.code;
  if (e.target.classList.contains('invite-role')) patchInvite(code, { admin: e.target.value === 'admin' });
  if (e.target.classList.contains('invite-mcp')) {
    if (!e.target.checked && !confirm(`${code} 의 MCP 연동을 끌까요?\n이 코드로 연결된 Claude 가 바로 끊깁니다.`)) {
      e.target.checked = true; return;
    }
    patchInvite(code, { mcp: e.target.checked });
  }
});

async function loadInviteCodes() {
  if (!inviteList || !_pin) return;
  try {
    const d = await (await fetch('/api/auth/codes', { headers: { 'X-Admin-Pin': _pin } })).json();
    if (d.ok) renderInviteCodes(d.codes || []);
  } catch {}
}

document.getElementById('invite-new')?.addEventListener('click', async () => {
  if (!_pin) return;
  const label = prompt('이름 (예: 맹규, 가족폰) — 누구 코드인지 알아볼 이름') ?? null;
  if (label === null) return;
  const admin = confirm('관리자 권한을 줄까요?\n[확인] 관리자 — 수집·설정까지 전부\n[취소] 일반 — 도서관만');
  const mcp = confirm('MCP 연동(자기 코드로 Claude 에 연결)을 허용할까요?');
  try {
    const d = await (await fetch('/api/auth/codes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Admin-Pin': _pin },
      body: JSON.stringify({ label, admin, mcp }),
    })).json();
    if (d.ok) loadInviteCodes();
    else settingsMsg.textContent = d.error || '코드 발급 실패';
  } catch { settingsMsg.textContent = '네트워크 오류'; }
});

inviteList?.addEventListener('click', async (e) => {
  const row = e.target.closest('.invite-row');
  if (!row) return;
  const code = row.dataset.code;
  if (e.target.closest('.invite-copy')) {
    try { await navigator.clipboard.writeText(code); e.target.textContent = '복사됨'; }
    catch {}
    setTimeout(() => { e.target.textContent = '복사'; }, 1500);
    return;
  }
  if (e.target.closest('.invite-del')) {
    const r = (_inviteRows || []).find(x => x.code === code) || {};
    const u = inviteUsage(r);
    const lines = u.length ? u.map(x => `  ${x.icon} ${x.text} (${_ago(x.when) || '-'})`).join('\n') : '  (붙은 곳 없음)';
    const warn = u.some(x => x.key) ? '\n\n⚠️ Claude 연결이 있습니다 — 지우면 그 Claude 에서 스킬 도서관이 바로 끊깁니다.' : '';
    if (!confirm(`${code} 삭제할까요?\n\n이 코드가 붙어 있는 곳:\n${lines}${warn}`)) return;
    try {
      const d = await (await fetch(`/api/auth/codes/${encodeURIComponent(code)}`, {
        method: 'DELETE', headers: { 'X-Admin-Pin': _pin },
      })).json();
      if (d.ok) loadInviteCodes();
      else settingsMsg.textContent = d.error || '삭제 실패';
    } catch { settingsMsg.textContent = '네트워크 오류'; }
  }
});

async function doSettingsSave() {
  const updates = {};
  let newPin = '';
  fieldsBox.querySelectorAll('input[data-key]').forEach(inp => {
    const v = inp.value.trim();
    if (!v) return;
    updates[inp.dataset.key] = v;
    if (inp.dataset.key === 'ADMIN_PIN') newPin = v;
  });
  if (Object.keys(updates).length === 0) {
    settingsMsg.textContent = '변경할 항목이 없어요';
    return;
  }
  settingsSave.disabled = true;
  settingsMsg.textContent = '저장 중...';
  try {
    const resp = await fetch('/api/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Admin-Pin': _pin },
      body: JSON.stringify({ updates }),
    });
    const d = await resp.json();
    if (!d.ok) { settingsMsg.textContent = d.error || '저장 실패'; return; }
    if (newPin) _pin = newPin;   // PIN 바꿨으면 세션 PIN 갱신
    settingsMsg.textContent = `✅ 저장됨: ${(d.applied || []).join(', ')}`;
    renderSettingsFields(d.rows || []);
    loadHealth();
  } catch (e) {
    settingsMsg.textContent = '네트워크 오류';
  } finally {
    settingsSave.disabled = false;
  }
}
settingsSave?.addEventListener('click', doSettingsSave);

// 알림 행 — 설정 창 안에 같이 노출
async function updateNotifRow() {
  if (!notifStatus) return;
  let state = 'unsupported';
  if ('Notification' in window) {
    state = Notification.permission;
    if (state === 'granted') {
      // 구독이 실제로 살아있는지 가볍게 확인
      try {
        const reg = _swReg || await navigator.serviceWorker.ready;
        const sub = reg && await reg.pushManager.getSubscription();
        state = sub ? 'granted' : 'default';
      } catch {}
    }
  }
  notifStatus.textContent = pushStatusLabel(state);
  if (notifBtn) notifBtn.classList.toggle('hidden', state === 'granted' || state === 'unsupported');
}
notifBtn?.addEventListener('click', async () => {
  notifBtn.disabled = true;
  const state = await setupPush(true);
  notifBtn.disabled = false;
  await updateNotifRow();
  if (state !== 'granted') {
    notifStatus.textContent = pushStatusLabel(state);
  }
});

// ── Pull-to-Refresh ─────────────────────────────────────
(function initPullToRefresh() {
  let startY = 0, pulling = false, triggered = false;
  const THRESHOLD = 80;
  const indicator = document.createElement('div');
  indicator.id = 'ptr-indicator';
  indicator.innerHTML = '<span class="ptr-icon">⟳</span> <span class="ptr-text">당겨서 새로고침</span>';
  document.body.appendChild(indicator);

  document.addEventListener('touchstart', (e) => {
    if (document.body.classList.contains('more-open')) return;
    if (document.body.classList.contains('chat-open')) return;  // 채팅 시트 위에서 PTR 오발동 방지
    if (!settingsModal.classList.contains('hidden')) return;
    if (window.scrollY > 4) return;
    startY = e.touches[0].clientY; pulling = true; triggered = false;
  }, { passive: true });

  document.addEventListener('touchmove', (e) => {
    if (!pulling) return;
    const dy = e.touches[0].clientY - startY;
    if (dy <= 0) { indicator.style.transform = ''; indicator.classList.remove('visible', 'ready'); return; }
    const pull = Math.min(dy, 120);
    indicator.style.transform = `translate(-50%, ${pull - 40}px)`;
    indicator.classList.add('visible');
    if (pull >= THRESHOLD) {
      indicator.classList.add('ready');
      indicator.querySelector('.ptr-text').textContent = '놓으면 새로고침';
      triggered = true;
    } else {
      indicator.classList.remove('ready');
      indicator.querySelector('.ptr-text').textContent = '당겨서 새로고침';
      triggered = false;
    }
  }, { passive: true });

  document.addEventListener('touchend', () => {
    if (!pulling) return;
    pulling = false;
    if (triggered) {
      indicator.classList.add('loading');
      indicator.querySelector('.ptr-text').textContent = '새로고침 중...';
      Promise.all([loadRecent(), loadHealth(), pollJobs()]).finally(() => {
        setTimeout(() => {
          indicator.classList.remove('visible', 'ready', 'loading');
          indicator.style.transform = '';
        }, 400);
      });
    } else {
      indicator.classList.remove('visible', 'ready');
      indicator.style.transform = '';
    }
  });
})();

// 앱이 다시 보일 때 잡 상태 즉시 갱신 + 폴링 재개 (백그라운드 복귀)
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) { startPolling(); }
});

// Escape: 설정 모달 → 더보기 순으로 닫는다 (채팅은 chat.js 가 담당)
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (settingsOpen()) closeSettings();
  else if (isMoreOpen()) closeMore();
});

// ── 초기화 ──────────────────────────────────────────────
attachNotionHandlers();
routeHash();                 // /#more · /#settings 로 직접 들어온 경우
loadHealth();                // 사이드바 상태 카드 채우기
registerServiceWorker().then(() => setupPush(false));  // 권한 이미 있으면 조용히 재구독
startPolling();  // 즉시 1회 폴 + 활성 잡 있으면 2초 간격 유지 (없으면 pollJobs 가 자동 중단)
console.log('[aiskillbox] v4.9 ready · Notification:', ('Notification' in window) ? Notification.permission : 'unsupported');
