"use strict";
/* Dijital Risk Paneli arayüzü (TRD §1, DESIGN Akış A ve B).
   Sunucu durumsuzdur; Sandbox adımları ve oynatma durumu tarayıcıda tutulur (K-41). */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const FEATURES = [
  { key: "night_ratio", label: "Gece kullanım oranı", kind: "pct" },
  { key: "switch_rate", label: "Uygulama değiştirme", unit: "/ sa", digits: 1 },
  { key: "mean_session_min", label: "Ortalama oturum", unit: "dk", digits: 1 },
  { key: "last_hour_min", label: "Son 1 saatlik aktivite", unit: "dk", digits: 0 },
  { key: "social_video_ratio", label: "Sosyal medya + video", kind: "pct" },
  { key: "total_min_24h", label: "Son 24 saatte toplam", unit: "dk", digits: 0 },
];
const BAND_LABEL = { low: "Düşük", mid: "Orta", high: "Yüksek" };
const MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"];
const JUMP_POINTS = 20; // bu kadar puanlık değişimde açıklama satırı gösterilir
const TICK_MS = 1000; // oynatmada gerçek zamanlı adım
const NETWORK_ERROR = "Sunucuya ulaşılamadı. Tekrar dene.";

const state = {
  meta: null,
  threshold: 70,
  live: { users: [], data: null, t: null, speed: 720, timer: null, busy: false, last: null, chart: null },
  sandbox: { profileId: null, steps: [], history: [], openApp: null, last: null, chart: null, loaded: false },
  model: { loaded: false, chart: null },
};

/* ---------- Ortak hesaplar ---------- */

/** Riskin eşiğe ilk ulaştığı dakika; zaten aşılmışsa 0, ufukta ulaşmazsa null (scoring.safe_minutes ile aynı kural). */
function safeMinutes(curve, threshold, step) {
  const i = curve.findIndex((r) => r >= threshold);
  return i < 0 ? null : i * step;
}

/** Renk bandı: düşük < eşik − 20 ≤ orta < eşik ≤ yüksek (/api/meta). */
function band(risk, threshold) {
  if (risk >= threshold) return "high";
  return risk >= threshold - state.meta.bands.offset ? "mid" : "low";
}

const fmt = (v, digits) => v.toLocaleString("tr-TR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

/** ISO zamanı dakikaya çevirir; saat dilimi uygulanmaz (veri zaten yerel saatte). */
function toMin(iso) {
  const [d, t] = iso.split("T");
  const [y, mo, da] = d.split("-").map(Number);
  const [h, mi, s] = t.split(":").map(Number);
  return Date.UTC(y, mo - 1, da, h, mi, s || 0) / 60000;
}
const toIso = (min) => new Date(Math.round(min * 60000)).toISOString().slice(0, 19);
const clock = (min, seconds = false) => toIso(min).slice(11, seconds ? 19 : 16);
const dayLabel = (min) => {
  const d = new Date(min * 60000);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]}`;
};

function featureText(f, v) {
  return f.kind === "pct" ? `%${fmt(v * 100, 0)}` : fmt(v, f.digits);
}

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/* ---------- API ve hata ---------- */

async function api(path, body) {
  let res;
  try {
    res = await fetch(`/api${path}`, body
      ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
      : {});
  } catch {
    throw new Error(NETWORK_ERROR);
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : NETWORK_ERROR);
  return data;
}

let retryAction = null;
function showError(err, retry) {
  retryAction = retry;
  $("#error-text").textContent = err.message || NETWORK_ERROR;
  $("#error").hidden = false;
}
function clearError() {
  $("#error").hidden = true;
}
/** Bir eylemi çalıştırır; hata olursa Türkçe mesaj ve "Tekrar dene" gösterir. */
async function guarded(action) {
  try {
    await action();
    clearError();
  } catch (err) {
    showError(err, () => guarded(action));
  }
}

/* ---------- Skor paneli (iki sekmede ortak) ---------- */

function animateNumber(el, from, to, render) {
  const start = performance.now();
  const dur = 400; // DESIGN motion.score-update
  cancelAnimationFrame(el._raf);
  const step = (now) => {
    const k = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - k, 3);
    el.textContent = render(from + (to - from) * eased);
    if (k < 1) el._raf = requestAnimationFrame(step);
  };
  el._raf = requestAnimationFrame(step);
}

function buildFeatureCards(scope) {
  const box = $(`.features[data-scope="${scope}"]`);
  box.innerHTML = "";
  for (const f of FEATURES) {
    const card = document.createElement("div");
    card.className = "feature";
    card.innerHTML = `<div class="card__caption"></div><div><span class="feature__value">–</span> <span class="feature__unit"></span><span class="feature__delta"></span></div>`;
    card.querySelector(".card__caption").textContent = f.label;
    card.querySelector(".feature__unit").textContent = f.unit || "";
    card.dataset.key = f.key;
    box.append(card);
  }
}

/** Skor yanıtını ekrana yazar. prev: aynı sekmedeki bir önceki yanıt (sıçrama açıklaması için). */
function renderScore(scope, res, prev) {
  const root = document.querySelector(`[data-scope="${scope}"].score`);
  const riskEl = $('[data-field="risk"]', root);
  const oldRisk = prev ? prev.risk : res.risk;
  animateNumber(riskEl, oldRisk, res.risk, (v) => `%${fmt(v, 0)}`);

  const warm = $('[data-field="warmup"]', root);
  if (warm) warm.hidden = !res.warmup;
  $(`.banner[data-scope="${scope}"]`).hidden = !res.ood;

  // Özellik kartları ve sıçrama açıklaması (K-71)
  const jump = prev && Math.abs(res.risk - prev.risk) >= JUMP_POINTS;
  let top = null;
  for (const f of FEATURES) {
    const card = $(`.features[data-scope="${scope}"] [data-key="${f.key}"]`);
    const v = res.features[f.key];
    $(".feature__value", card).textContent = featureText(f, v);
    let delta = "";
    if (jump) {
      const a = prev.features[f.key];
      if (featureText(f, a) !== featureText(f, v)) {
        delta = v > a ? "▲" : "▼";
        const rel = Math.abs(v - a) / Math.max(Math.abs(a), Math.abs(v));
        if (!top || rel > top.rel) top = { f, a, v, rel };
      }
    }
    $(".feature__delta", card).textContent = delta;
  }
  // Açıklama son sıçramayı gösterir ve bir sonraki sıçramaya ya da sıfırlamaya kadar kalır
  const note = $('[data-field="note"]', root);
  if (!prev) note.hidden = true;
  if (jump) {
    let text = `${clock(toMin(res.time))}: risk %${fmt(prev.risk, 0)} → %${fmt(res.risk, 0)}.`;
    if (top) {
      const unit = top.f.unit ? ` ${top.f.unit}` : "";
      text += ` ${top.f.label}: ${featureText(top.f, top.a)} → ${featureText(top.f, top.v)}${unit}.`;
    }
    note.textContent = text;
    note.hidden = false;
  }
  renderThreshold(scope, prev);
}

/** Eşiğe bağlı her şeyi (bant, güvenli süre) son yanıttan yeniden hesaplar; sunucuya istek gitmez. */
function renderThreshold(scope, prev) {
  const res = state[scope].last;
  if (!res) return;
  const θ = state.threshold;
  const root = document.querySelector(`[data-scope="${scope}"].score`);
  const badge = $('[data-field="band"]', root);
  const b = band(res.risk, θ);
  badge.dataset.band = b;
  badge.textContent = BAND_LABEL[b];
  if (prev && prev.risk < θ && res.risk >= θ) {
    badge.classList.remove("is-pulse");
    void badge.offsetWidth; // animasyonu yeniden başlatmak için
    badge.classList.add("is-pulse");
  }

  const safeRoot = document.querySelector(`.safe[data-scope="${scope}"]`);
  const m = safeMinutes(res.whatif.curve, θ, res.whatif.step_min);
  const caption = $('[data-field="safe-caption"]', safeRoot);
  const value = $('[data-field="safe"]', safeRoot);
  if (m === 0) {
    caption.textContent = "Eşik aşıldı";
    value.textContent = "0 dk";
  } else if (m === null) {
    caption.textContent = "Eşiğe kalan süre";
    value.textContent = "> 4 sa";
  } else {
    caption.textContent = "Eşiğe kalan süre";
    value.textContent = `${m} dk`;
  }
}

/* ---------- Grafikler ---------- */

/** Arka plana renk bantlarını ve kesikli eşik çizgisini çizen Chart.js eklentisi (ek paket yok). */
const thresholdPlugin = {
  id: "thresholdBands",
  beforeDatasetsDraw(chart) {
    const { ctx, chartArea: a, scales: { y } } = chart;
    const θ = state.threshold;
    const off = state.meta.bands.offset;
    const bands = [
      [θ, 100, "--color-risk-high"],
      [θ - off, θ, "--color-risk-mid"],
      [0, θ - off, "--color-risk-low"],
    ];
    ctx.save();
    ctx.globalAlpha = 0.08;
    for (const [lo, hi, color] of bands) {
      ctx.fillStyle = cssVar(color);
      const top = y.getPixelForValue(hi);
      ctx.fillRect(a.left, top, a.right - a.left, y.getPixelForValue(lo) - top);
    }
    ctx.globalAlpha = 0.7;
    ctx.strokeStyle = cssVar("--color-on-surface");
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(a.left, y.getPixelForValue(θ));
    ctx.lineTo(a.right, y.getPixelForValue(θ));
    ctx.stroke();
    ctx.restore();
  },
};

function makeChart(canvas, labels, tickEvery, cursor = false) {
  const muted = cssVar("--color-muted");
  return new Chart(canvas, {
    type: "line",
    data: { labels, datasets: [{
      data: [], borderColor: cssVar("--color-on-surface"), backgroundColor: cssVar("--color-on-surface"), borderWidth: 2, tension: 0.2,
      // Canlı Akış'ta son nokta simüle saati gösterir
      pointRadius: (c) => (cursor && c.dataIndex === c.dataset.data.length - 1 ? 4 : 0),
    }] },
    options: {
      animation: false,
      maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: muted, maxRotation: 0, autoSkip: false, callback: (v, i) => (i % tickEvery === 0 ? labels[i] : null) } },
        y: { min: 0, max: 100, grid: { color: cssVar("--color-surface-raised") }, ticks: { color: muted, stepSize: 25, callback: (v) => `%${v}` } },
      },
    },
    plugins: [thresholdPlugin],
  });
}

/* ---------- Canlı Akış (DESIGN Akış A) ---------- */

async function loadLiveUser(id) {
  stopLive();
  const L = state.live;
  $("#tab-live").dataset.loading = "true";
  L.data = await api(`/live/${id}`);
  L.data.dayStart = toMin(L.data.day_start);
  L.data.dayEnd = toMin(L.data.day_end);
  L.data.events.forEach((e) => { e.s = toMin(e.start); e.e = toMin(e.end); });
  const step = L.data.timeline.step_min;
  const labels = L.data.timeline.risk.map((_, i) => clock(L.data.dayStart + i * step));
  if (L.chart) L.chart.destroy();
  L.chart = makeChart($("#live-chart"), labels, 36, true);
  L.last = null;
  await scoreLive(L.data.dayStart);
  $("#tab-live").dataset.loading = "false";
}

async function scoreLive(t) {
  const L = state.live;
  const res = await api(`/live/${L.data.user_id}/score?t=${encodeURIComponent(toIso(t))}`);
  const prev = L.last;
  L.t = t;
  L.last = res;
  renderScore("live", res, prev);
  $("#live-clock").textContent = clock(t);
  $("#live-date").textContent = `· ${dayLabel(t)}`;
  // Zaman çizelgesi simüle saate kadar çizilir
  const n = Math.floor((t - L.data.dayStart) / L.data.timeline.step_min) + 1;
  L.chart.data.datasets[0].data = L.data.timeline.risk.slice(0, n);
  L.chart.update();
  renderEvents(t);
}

function renderEvents(t) {
  const list = $("#live-events");
  list.innerHTML = "";
  const shown = state.live.data.events.filter((e) => e.s <= t).slice(-10).reverse();
  for (const e of shown) {
    const li = document.createElement("li");
    const ongoing = e.e > t;
    const dur = (Math.min(e.e, t) - e.s);
    li.innerHTML = `<span class="events__time"></span><span></span><span class="events__dur"></span>`;
    li.children[0].textContent = clock(e.s, true);
    li.children[1].textContent = e.app;
    li.children[2].textContent = `${fmt(dur, 1)} dk${ongoing ? " ▸" : ""}`;
    list.append(li);
  }
  if (!shown.length) {
    const li = document.createElement("li");
    li.className = "events__empty";
    li.textContent = "Bu saate kadar olay yok.";
    list.append(li);
  }
}

function tickLive() {
  const L = state.live;
  if (L.busy) return; // önceki istek sürüyorsa bu adımı atla
  const next = Math.min(L.t + (L.speed * TICK_MS) / 60000, L.data.dayEnd);
  L.busy = true;
  scoreLive(next)
    .then(() => { if (next >= L.data.dayEnd) stopLive(); })
    .catch((err) => { stopLive(); showError(err, () => { clearError(); playLive(); }); })
    .finally(() => { L.busy = false; });
}

function playLive() {
  const L = state.live;
  if (L.timer || !L.data) return;
  if (L.t >= L.data.dayEnd) L.t = L.data.dayStart;
  L.timer = setInterval(tickLive, TICK_MS);
  syncLiveButtons();
}

function stopLive() {
  clearInterval(state.live.timer);
  state.live.timer = null;
  syncLiveButtons();
}

function syncLiveButtons() {
  const playing = Boolean(state.live.timer);
  $("#live-play").disabled = playing;
  $("#live-stop").disabled = !playing;
}

async function initLive() {
  const L = state.live;
  L.users = (await api("/live/users")).sort((a, b) => a.user_id - b.user_id);
  const sel = $("#live-user");
  sel.innerHTML = "";
  for (const u of L.users) {
    const opt = document.createElement("option");
    opt.value = u.user_id;
    opt.textContent = `Test kullanıcısı ${u.user_id}${u.warmup ? " · ısınma" : ""}`;
    sel.append(opt);
  }
  const first = L.users.find((u) => !u.warmup) || L.users[0];
  sel.value = first.user_id;
  buildFeatureCards("live");
  await loadLiveUser(first.user_id);
}

/* ---------- Sandbox (DESIGN Akış B) ---------- */

async function scoreSandbox(stepLabel) {
  const S = state.sandbox;
  const res = await api("/sandbox/score", { profile_id: S.profileId, steps: S.steps });
  const prev = S.last;
  S.last = res;
  renderScore("sandbox", res, prev);
  const t = toMin(res.time);
  $("#sandbox-clock").textContent = clock(t);
  S.history.push({ time: clock(t), label: stepLabel, risk: res.risk });
  renderSteps();
  // What-If eğrisi: açık (ya da son kullanılan) uygulamaya devam edilirse
  const title = res.current_app ? `Devam edersen: ${res.current_app} (What-If)` : "Kullanım yok: risk sabit kalır";
  $("#whatif-title").textContent = title;
  S.chart.data.datasets[0].data = res.whatif.curve;
  S.chart.update();
}

function renderSteps() {
  const list = $("#sandbox-steps");
  list.innerHTML = "";
  for (const h of state.sandbox.history) {
    const li = document.createElement("li");
    li.innerHTML = `<span class="events__time"></span><span></span><span class="events__dur"></span>`;
    li.children[0].textContent = h.time;
    li.children[1].textContent = h.label;
    li.children[2].textContent = `%${fmt(h.risk, 0)}`;
    list.append(li);
  }
  list.scrollTop = list.scrollHeight;
}

async function selectProfile(profileId) {
  const S = state.sandbox;
  S.profileId = profileId;
  S.steps = [];
  S.history = [];
  S.last = null;
  setOpenApp(null);
  $$("#sandbox-profiles .button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.profile === profileId)));
  if (!profileId.startsWith("user-")) $("#sandbox-user").value = "";
  const label = S.profiles.find((p) => p.profile_id === profileId).label;
  await scoreSandbox(label);
}

function setOpenApp(app) {
  state.sandbox.openApp = app;
  $$("#sandbox-apps .app").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.app === app)));
  $("#sandbox-open").textContent = app ? `Açık: ${app} · süre ekle` : "Uygulama kapalı: süre eklersen telefon boşta bekler.";
  $("#sandbox-close").disabled = !app;
}

async function addMinutes(minutes) {
  const S = state.sandbox;
  const app = S.openApp;
  S.steps.push({ app, minutes });
  const dur = minutes >= 60 ? `${minutes / 60} sa` : `${minutes} dk`;
  try {
    await scoreSandbox(app ? `${app} · ${dur}` : `Boşta · ${dur}`);
  } catch (err) {
    S.steps.pop(); // başarısız adım senaryoda kalmasın
    throw err;
  }
}

async function initSandbox() {
  const S = state.sandbox;
  S.profiles = (await api("/sandbox/profiles")).sort((a, b) =>
    (a.kind === b.kind ? 0 : a.kind === "profile" ? -1 : 1) || Number(a.profile_id.slice(5)) - Number(b.profile_id.slice(5)));
  const seg = $("#sandbox-profiles");
  seg.innerHTML = "";
  for (const p of S.profiles.filter((x) => x.kind === "profile")) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "button button--secondary";
    b.dataset.profile = p.profile_id;
    b.textContent = p.label.split(" ")[0]; // "Düşük kullanım" → "Düşük"
    b.addEventListener("click", () => guarded(() => selectProfile(p.profile_id)));
    seg.append(b);
  }
  const sel = $("#sandbox-user");
  for (const p of S.profiles.filter((x) => x.kind === "user")) {
    const opt = document.createElement("option");
    opt.value = p.profile_id;
    opt.textContent = p.label;
    sel.append(opt);
  }
  const grid = $("#sandbox-apps");
  grid.innerHTML = "";
  for (const a of state.meta.apps) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "app";
    b.dataset.app = a.app;
    b.innerHTML = `<span class="app__icon" aria-hidden="true"></span><span class="app__name"></span><span class="app__category"></span>`;
    b.children[0].textContent = a.app[0];
    b.children[1].textContent = a.app;
    b.children[2].textContent = a.category_label;
    b.addEventListener("click", () => setOpenApp(state.sandbox.openApp === a.app ? null : a.app));
    grid.append(b);
  }
  const step = state.meta.whatif.step_min;
  const labels = Array.from({ length: state.meta.whatif.horizon_min / step + 1 }, (_, i) => (i === 0 ? "şimdi" : `+${(i * step) / 60} sa`));
  S.chart = makeChart($("#sandbox-chart"), labels, 12);
  buildFeatureCards("sandbox");
  await selectProfile("mid"); // varsayılan: Orta profil, ilk skor değişimi ≤ 3 tıklama
  $("#tab-sandbox").dataset.loading = "false";
  S.loaded = true;
}

/* ---------- Model (DESIGN Akış C) ---------- */

const pct = (v) => `%${fmt(v * 100, 0)}`;

async function initModel() {
  const M = state.model;
  const s = await api("/model/summary");

  // BIC grafiği: seçilen K yeşil noktayla vurgulanır
  const ks = Object.keys(s.bic).map(Number).sort((a, b) => a - b);
  const on = cssVar("--color-on-surface");
  const pick = cssVar("--color-primary");
  const muted = cssVar("--color-muted");
  if (M.chart) M.chart.destroy();
  M.chart = new Chart($("#model-chart"), {
    type: "line",
    data: {
      labels: ks.map((k) => `K = ${k}`),
      datasets: [{
        data: ks.map((k) => s.bic[k]),
        borderColor: on, borderWidth: 2,
        pointRadius: ks.map((k) => (k === s.k ? 6 : 3)),
        pointBackgroundColor: ks.map((k) => (k === s.k ? pick : on)),
        pointBorderColor: ks.map((k) => (k === s.k ? pick : on)),
      }],
    },
    options: {
      animation: false,
      maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => `BIC ${fmt(c.parsed.y, 0)}` } } },
      scales: {
        x: { grid: { display: false }, ticks: { color: muted } },
        y: { grid: { color: cssVar("--color-surface-raised") }, ticks: { color: muted, callback: (v) => fmt(v, 0) } },
      },
    },
  });
  $("#model-bic-note").textContent = s.bic_note || `Seçilen bileşen sayısı: K = ${s.k}.`;

  // Kararlılık: 5 başlangıçta yüksek risk bileşeninin örtüşmesi
  const st = s.stability;
  $("#model-stability").textContent = pct(st.score);
  $("#model-stability-target").textContent = `Hedef ≥ ${pct(st.threshold)} · ${st.score >= st.threshold ? "sağlandı" : "sağlanmadı"}`;
  $("#model-stability-note").textContent =
    `Model ${st.seeds.length} farklı rastgele başlangıçla yeniden eğitildi; yüksek risk bileşenindeki pencerelerin örtüşmesi ` +
    `${st.pairs.length} çiftte en düşük ${pct(Math.min(...st.pairs))}, en yüksek ${pct(Math.max(...st.pairs))}.`;

  // Veri özeti
  const d = s.data;
  const e = s.evaluation;
  const facts = [
    ["Toplam kullanıcı", fmt(d.users, 0)],
    ["Kullanıcı", `${d.train_users} / ${d.test_users}`],
    ["Eğitim penceresi", fmt(d.train_windows, 0)],
    ["Test penceresi", fmt(d.test_windows, 0)],
    ["Yüksek risk payı", `${pct(e.high_share_train)} / ${pct(e.high_share_test)}`],
    ["Dağılım dışı pay", `${pct(e.ood_share_train)} / ${pct(e.ood_share_test)}`],
  ];
  const dl = $("#model-data");
  dl.innerHTML = "";
  for (const [k, v] of facts) {
    const row = document.createElement("div");
    row.innerHTML = "<dt></dt><dd></dd>";
    row.children[0].textContent = k;
    row.children[1].textContent = v;
    dl.append(row);
  }

  // Küme profilleri: risk indeksine göre sıralı, en altta genel ortalama
  $("#model-table-title").textContent = `Küme profilleri · ${s.profiles.length} bileşen`;
  const rows = $("#model-rows");
  rows.innerHTML = "";
  const addRow = (name, share, means, attrs) => {
    const tr = document.createElement("tr");
    Object.assign(tr.dataset, attrs);
    const cells = [name, share, ...FEATURES.map((f) => featureText(f, means[f.key]))];
    for (const c of cells) {
      const td = document.createElement("td");
      td.textContent = c;
      tr.append(td);
    }
    rows.append(tr);
    return tr;
  };
  for (const p of [...s.profiles].sort((a, b) => b.risk_index - a.risk_index)) {
    const tr = addRow(`${p.component + 1}`, pct(p.window_share), p.raw_means, { high: String(p.high_risk) });
    if (p.high_risk) {
      const badge = document.createElement("span");
      badge.className = "badge";
      badge.dataset.band = "high";
      badge.textContent = "Yüksek risk";
      tr.children[0].append(badge);
    }
  }
  addRow("Genel", "%100", s.overall_raw_means, { overall: "true" });
  $("#model-rationale").textContent = s.rationale;

  $("#tab-model").dataset.loading = "false";
  M.loaded = true;
}

/* ---------- Sekmeler, eşik ve başlangıç ---------- */

function showTab(name) {
  for (const b of $$(".tab")) b.setAttribute("aria-selected", String(b.dataset.tab === name));
  for (const p of ["live", "sandbox", "model"]) $(`#tab-${p}`).hidden = p !== name;
  if (name !== "live") stopLive();
  if (name === "sandbox" && !state.sandbox.loaded) guarded(initSandbox);
  if (name === "model" && !state.model.loaded) guarded(initModel);
}

function setThreshold(value) {
  state.threshold = Number(value);
  $("#threshold-value").textContent = `%${value}`;
  $$('[data-field="threshold-hint"]').forEach((el) => { el.textContent = `Kesikli çizgi: eşik %${value}`; });
  for (const scope of ["live", "sandbox"]) {
    renderThreshold(scope, null);
    if (state[scope].chart) state[scope].chart.update();
  }
}

function bindEvents() {
  $$(".tab").forEach((b) => b.addEventListener("click", () => showTab(b.dataset.tab)));
  $("#threshold").addEventListener("input", (e) => setThreshold(e.target.value));
  $("#error-retry").addEventListener("click", () => retryAction && retryAction());

  $("#live-user").addEventListener("change", (e) => guarded(() => loadLiveUser(e.target.value)));
  $("#live-play").addEventListener("click", playLive);
  $("#live-stop").addEventListener("click", stopLive);
  $("#live-reset").addEventListener("click", () => guarded(async () => {
    stopLive();
    state.live.last = null;
    await scoreLive(state.live.data.dayStart);
  }));
  $$(".pill[data-speed]").forEach((b) => b.addEventListener("click", () => {
    state.live.speed = Number(b.dataset.speed);
    $$(".pill[data-speed]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  }));
  $('[data-action="focus-user"]').addEventListener("click", () => { stopLive(); $("#live-user").focus(); });

  $("#sandbox-user").addEventListener("change", (e) => e.target.value && guarded(() => selectProfile(e.target.value)));
  $$("[data-minutes]").forEach((b) => b.addEventListener("click", () => guarded(() => addMinutes(Number(b.dataset.minutes)))));
  $("#sandbox-close").addEventListener("click", () => setOpenApp(null));
  const reset = () => guarded(() => selectProfile(state.sandbox.profileId));
  $("#sandbox-reset").addEventListener("click", reset);
  $('[data-action="reset-profile"]').addEventListener("click", reset);
}

async function init() {
  state.meta = await api("/meta");
  const th = state.meta.threshold;
  Object.assign($("#threshold"), { min: th.min, max: th.max, value: th.default });
  setThreshold(th.default);
  Chart.defaults.font.family = cssVar("--font-sans");
  await initLive();
  syncLiveButtons();
}

document.addEventListener("DOMContentLoaded", () => {
  bindEvents();
  guarded(init);
});
