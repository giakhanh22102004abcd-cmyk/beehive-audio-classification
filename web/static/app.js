// Nghe Tổ: the live analyzer in the page's app frame.
// Data: the inline #hv-data (index + the first analysis), then data/recordings/<id>.json on demand.
// Upload: POST /api/analyze when web/server.py serves the page; otherwise the page explains how.

const KEYS = ["bee", "noqueen", "nobee"];
const LABEL = { bee: "Bình thường", noqueen: "Nghi mất ong chúa", nobee: "Không có ong" };
const SHORT = { bee: "Bình thường", noqueen: "Mất chúa?", nobee: "Không có ong" };
const MAX_BYTES = 200 * 1024 * 1024;
const OK_EXT = [".wav", ".flac", ".ogg", ".mp3"];

const root = document.querySelector("[data-app]");
if (root) start(root);

function start(root) {
  const data = JSON.parse(document.getElementById("hv-data").textContent);
  const items = data.items.slice();
  const cache = new Map(data.first ? [[data.first.id, data.first]] : []);
  const list = root.querySelector("[data-list]");
  const side = root.querySelector("[data-side]");
  const open = root.querySelector("[data-open]");
  const fileInput = root.querySelector("[data-file]");
  const note = root.querySelector("[data-note]");
  const pager = root.querySelector("[data-pager]");
  let filter = "all";
  let page = 0;
  let current = data.first ? data.first.id : items[0].id;
  let server = false;

  // ---------------------------------------------------------------- list
  function fmtDuration(s) {
    const m = Math.floor(s / 60), r = Math.round(s % 60);
    return r ? `${m} phút ${r} giây` : `${m} phút`;
  }
  function counts() {
    const c = { all: items.length, bee: 0, noqueen: 0, nobee: 0 };
    items.forEach((i) => { if (i.status in c) c[i.status] += 1; });
    return c;
  }
  function renderSide() {
    const c = counts();
    side.querySelectorAll("[data-filter]").forEach((b) => {
      const k = b.dataset.filter;
      b.classList.toggle("is-on", k === filter);
      b.setAttribute("aria-pressed", String(k === filter));
      const em = b.querySelector("em");
      if (em) em.textContent = c[k] ?? "";
    });
  }
  function rowHTML(i) {
    const who = i.kind === "upload" ? escapeHTML(i.title) : i.title;
    const sub = i.kind === "sample" ? `Mẫu từ ${i.time}, phút ${i.from}` : i.kind === "upload" ? fmtDuration(i.duration_s || 0) : `Ghi lúc ${i.time} · ${fmtDuration(i.duration_s)}`;
    const st = i.busy ? `<span class="ui-win__st is-work">Đang phân tích</span>` : i.error ? `<span class="ui-win__st is-you">Lỗi</span>` : `<span class="ui-win__st hv-st" data-k="${i.status}">${SHORT[i.status]}</span>`;
    const av = i.kind === "upload" ? "Bạn" : `T${i.hive}`;
    return `<li><button type="button" class="ui-win__row hv-row${i.id === current ? " is-sel" : ""}" data-id="${i.id}" aria-current="${i.id === current}"><span class="ui-avatar" data-tone="${i.kind === "upload" ? 5 : i.hive === 1 ? 2 : 4}">${av}</span><span class="ui-win__who">${who}</span><span class="ui-win__sub">${sub}</span>${st}</button></li>`;
  }
  // the list shows as many rows as its pane holds, a page at a time (no scroll box inside the frame)
  const ROW_H = 56;
  let lastN = 0; // rows per page at the last render, whoever rendered
  function perPage() {
    const h = list.clientHeight;
    return h > 0 ? Math.max(1, Math.floor(h / ROW_H)) : 8;
  }
  function renderList() {
    const shown = items.filter((i) => filter === "all" || i.status === filter || i.busy);
    const n = perPage();
    lastN = n;
    const pages = Math.max(1, Math.ceil(shown.length / n));
    page = Math.min(Math.max(page, 0), pages - 1);
    const from = page * n;
    list.innerHTML = shown.slice(from, from + n).map(rowHTML).join("");
    pager.querySelector("[data-pager-text]").textContent = shown.length ? `${from + 1}–${Math.min(from + n, shown.length)} trong ${shown.length}` : "Không có bản ghi";
    pager.querySelector('[data-page="-1"]').disabled = page === 0;
    pager.querySelector('[data-page="1"]').disabled = page >= pages - 1;
    renderSide();
  }
  list.addEventListener("click", (e) => {
    const b = e.target.closest("[data-id]");
    if (b) select(b.dataset.id);
  });
  side.addEventListener("click", (e) => {
    const b = e.target.closest("[data-filter]");
    if (!b) return;
    filter = b.dataset.filter;
    page = 0;
    renderList();
  });
  pager.addEventListener("click", (e) => {
    const b = e.target.closest("[data-page]");
    if (!b || b.disabled) return;
    page += Number(b.dataset.page);
    renderList();
  });
  new ResizeObserver(() => { if (perPage() !== lastN) renderList(); }).observe(list);

  // ---------------------------------------------------------------- open item
  async function select(id) {
    current = id;
    renderList();
    const item = items.find((i) => i.id === id);
    if (!item || item.busy) return;
    if (item.error) return renderError(item);
    let rec = cache.get(id);
    if (!rec) {
      open.setAttribute("aria-busy", "true");
      try {
        const r = await fetch(`data/recordings/${id}.json`);
        if (!r.ok) throw new Error(r.status);
        rec = await r.json();
        rec.truth = item.truth;
        cache.set(id, rec);
      } catch {
        open.removeAttribute("aria-busy");
        return renderError({ title: item.title, error: "Không đọc được kết quả. Hãy tải lại trang." });
      }
      open.removeAttribute("aria-busy");
    }
    if (current === id) renderOpen(rec);
  }

  // what the beekeeper saw when they opened the hive, kept on this computer, so they can check the app on their own hives
  let confirmed = {};
  try { confirmed = JSON.parse(localStorage.getItem("nghe-to-xac-nhan") || "{}"); } catch { confirmed = {}; }
  function tallyText() {
    const all = Object.values(confirmed);
    return all.length ? `Đã xác nhận ${all.length} bản ghi, Nghe Tổ khớp ${all.filter((c) => c.truth === c.status).length}.` : "";
  }

  function renderError(item) {
    open.innerHTML = `<div class="hv-open"><div class="hv-head"><div><h3 class="hv-title">${escapeHTML(item.title)}</h3></div></div><p class="hv-msg" role="alert">${escapeHTML(item.error)}</p></div>`;
  }

  function renderOpen(rec) {
    const a = rec.analysis;
    const v = a.verdict;
    const n = a.windows.length;
    const meta = rec.kind === "upload"
      ? `${fmtDuration(a.duration_s)} · ${n} đoạn 2 giây · phân tích trên máy bạn`
      : rec.kind === "sample"
        ? `Trích 1 phút từ bản ghi lúc ${rec.time} · ${n} đoạn 2 giây`
        : `${fmtDuration(a.duration_s)} · ${n} đoạn 2 giây`;
    const title = rec.kind === "upload" ? escapeHTML(rec.title) : `${rec.title}${rec.kind === "recording" ? ` · ${rec.time}` : ""}`;
    const audio = rec.file ? `<audio class="hv-audio" controls preload="none" src="${rec.file}"></audio>` : "";
    const sound = v.counts.bee + v.counts.noqueen;
    const legend = KEYS.map((k) => `<li><i class="hv-sw" data-k="${k}"></i>${LABEL[k]}<b>${v.counts[k]}</b></li>`).join("");
    const ticks = timeTicks(a.duration_s).map((t) => `<span style="left:${(t / a.duration_s) * 100}%">${fmtClock(t)}</span>`).join("");
    const why = v.status === "nobee"
      ? `${v.counts.nobee} trong ${n} đoạn không nghe tiếng ong.`
      : `Trong ${sound} đoạn có tiếng ong, ${v.counts.noqueen} đoạn nghe như tổ mất ong chúa.`;
    const TRUTH = { bee: "tổ bình thường", noqueen: "tổ mất ong chúa", nobee: "không có ong" };
    const truth = rec.kind === "upload"
      ? `<p class="hv-truth" data-confirm><span>Bạn mở tổ thấy gì?</span>${KEYS.map((k) => `<button type="button" class="hv-btn" data-truth="${k}" aria-pressed="${confirmed[rec.id]?.truth === k}">${SHORT[k].replace("?", "")}</button>`).join("")}<span data-tally>${tallyText()}</span></p>`
      : rec.truth ? `<p class="hv-truth"><span>Thực tế đã ghi: <b>${TRUTH[rec.truth]}</b></span><span class="hv-chip" data-k="${rec.truth === v.status ? "nobee" : "noqueen"}">${rec.truth === v.status ? "Khớp" : "Chưa khớp"}</span></p>` : "";
    open.innerHTML = `
      <div class="hv-open">
        <div class="hv-head">
          <div class="hv-head__text"><h3 class="hv-title">${title}</h3><p class="hv-meta">${meta}</p></div>
          <button type="button" class="hv-btn hv-btn--ghost" data-csv>Tải kết quả</button>
        </div>
        ${audio}
        <div class="hv-verdict" data-k="${v.status}">
          <span class="hv-verdict__chips"><span class="hv-chip" data-k="${v.status}">Kết luận</span>${v.confident === false ? `<span class="hv-chip" data-k="none">Chưa chắc</span>` : ""}</span>
          <p class="hv-verdict__title">${v.title}</p>
          <p class="hv-verdict__why">${why} ${v.note ? "" : v.meaning}</p>
          <p class="hv-verdict__act"><b>Việc cần làm:</b> ${v.action}</p>${v.note ? `<p class="hv-verdict__note">${v.note}</p>` : ""}
        </div>
        ${truth}
        <div class="hv-time">
          <ul class="hv-legend">${legend}</ul>
          <div class="hv-strips" data-strips style="--n:${n}">
            <span class="hv-strip__label">Từng đoạn</span>
            <div class="hv-strip" data-strip="model">${a.windows.map((w, i) => `<i data-i="${i}" data-k="${w.label}"${w.sure ? "" : " data-unsure"}></i>`).join("")}</div>
            <span class="hv-strip__label">Hình âm thanh</span>
            <div class="hv-spec"><img src="${a.picture}" alt="" draggable="false"></div>
            <span></span><div class="hv-axis">${ticks}</div>
          </div>
          <p class="hv-detail" data-detail aria-live="polite">Rê chuột lên dải màu để xem từng đoạn 2 giây. Đoạn nhạt là đoạn máy chưa chắc, nên nghe lại.</p>
        </div>
      </div>`;
    const strip = open.querySelector('[data-strip="model"]');
    const detail = open.querySelector("[data-detail]");
    strip.addEventListener("pointermove", (e) => {
      const cell = e.target.closest("[data-i]");
      if (!cell) return;
      const w = a.windows[+cell.dataset.i];
      detail.innerHTML = w.silent
        ? `<b>${fmtClock(w.start)}–${fmtClock(w.end)}</b> · im lặng`
        : `<b>${fmtClock(w.start)}–${fmtClock(w.end)}</b> · ${LABEL[w.label]}${w.sure ? "" : " · máy chưa chắc"}`;
    });
    open.querySelector("[data-csv]").addEventListener("click", () => downloadCSV(rec));
    open.querySelector("[data-confirm]")?.addEventListener("click", (e) => {
      const b = e.target.closest("[data-truth]");
      if (!b) return;
      confirmed[rec.id] = { truth: b.dataset.truth, status: v.status };
      try { localStorage.setItem("nghe-to-xac-nhan", JSON.stringify(confirmed)); } catch { /* private mode: the tally lasts for this visit */ }
      renderOpen(rec);
    });
  }

  // ---------------------------------------------------------------- upload
  [...root.querySelectorAll("[data-upload]"), ...document.querySelectorAll("[data-upload-link]")].forEach((b) => b.addEventListener("click", () => {
    if (!server) {
      note.hidden = false;
      note.querySelector("[data-note-text]").textContent = "Bản xem thử này chỉ mở được các bản ghi có sẵn. Để phân tích tệp của bạn, hãy mở Nghe Tổ đã cài trên máy.";
      return;
    }
    fileInput.click();
  }));
  root.querySelector("[data-note-close]").addEventListener("click", () => { note.hidden = true; });
  fileInput.addEventListener("change", () => {
    const f = fileInput.files[0];
    fileInput.value = "";
    if (f) analyse(f);
  });
  // ---------------------------------------------------------------- record from the microphone
  // The samples are kept as they come and written as a WAV file, the one format every part of the
  // app reads; when the beekeeper presses stop the file goes straight to the same analysis as an upload.
  const recBtn = root.querySelector("[data-record]");
  const recText = root.querySelector("[data-record-text]");
  const REC_MAX_S = 10 * 60, REC_MIN_S = 4;
  let rec = null;
  function showNote(text) {
    note.hidden = false;
    note.querySelector("[data-note-text]").textContent = text;
  }
  function wavFile(chunks, rate) {
    const n = chunks.reduce((a, c) => a + c.length, 0);
    const buf = new DataView(new ArrayBuffer(44 + n * 2));
    const str = (o, t) => [...t].forEach((ch, i) => buf.setUint8(o + i, ch.charCodeAt(0)));
    str(0, "RIFF"); buf.setUint32(4, 36 + n * 2, true); str(8, "WAVEfmt "); buf.setUint32(16, 16, true);
    buf.setUint16(20, 1, true); buf.setUint16(22, 1, true); buf.setUint32(24, rate, true); buf.setUint32(28, rate * 2, true);
    buf.setUint16(32, 2, true); buf.setUint16(34, 16, true); str(36, "data"); buf.setUint32(40, n * 2, true);
    let o = 44;
    for (const c of chunks) for (let i = 0; i < c.length; i++, o += 2) buf.setInt16(o, Math.max(-1, Math.min(1, c[i])) * 32767, true);
    const d = new Date(), two = (v) => String(v).padStart(2, "0");
    return new File([buf], `thu-am-${two(d.getDate())}${two(d.getMonth() + 1)}-${two(d.getHours())}${two(d.getMinutes())}.wav`, { type: "audio/wav" });
  }
  async function startRecording() {
    if (!server) return showNote("Bản xem thử này chỉ mở được các bản ghi có sẵn. Để thu âm và phân tích, hãy mở Nghe Tổ đã cài trên máy.");
    if (!navigator.mediaDevices?.getUserMedia) return showNote("Trình duyệt này không thu âm được. Hãy ghi âm bằng ứng dụng khác rồi bấm Tải tệp lên.");
    let stream;
    try {
      // the hive's hum must reach the model as it is: no noise removal, no automatic gain
      stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 } });
    } catch {
      return showNote("Chưa được phép dùng micro. Hãy cho phép micro trong trình duyệt rồi bấm Thu âm lại.");
    }
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const source = ctx.createMediaStreamSource(stream);
    const tap = ctx.createScriptProcessor(4096, 1, 1);
    const mute = ctx.createGain();
    mute.gain.value = 0;
    const chunks = [];
    tap.onaudioprocess = (e) => chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    source.connect(tap); tap.connect(mute); mute.connect(ctx.destination);
    const t0 = performance.now();
    const timer = setInterval(() => {
      const s = Math.floor((performance.now() - t0) / 1000);
      recText.textContent = `Dừng ${fmtClock(s)}`;
      if (s >= REC_MAX_S) stopRecording();
    }, 500);
    rec = { stream, ctx, source, tap, chunks, timer, t0 };
    recBtn.setAttribute("aria-pressed", "true");
    recText.textContent = "Dừng 0:00";
  }
  function stopRecording() {
    if (!rec) return;
    const { stream, ctx, source, tap, chunks, timer, t0 } = rec;
    rec = null;
    clearInterval(timer);
    source.disconnect(); tap.disconnect();
    stream.getTracks().forEach((t) => t.stop());
    const rate = ctx.sampleRate;
    ctx.close();
    recBtn.setAttribute("aria-pressed", "false");
    recText.textContent = "Thu âm";
    if ((performance.now() - t0) / 1000 < REC_MIN_S) return showNote("Đoạn thu ngắn quá. Hãy thu ít nhất vài giây, tốt nhất là vài phút.");
    analyse(wavFile(chunks, rate));
  }
  recBtn?.addEventListener("click", () => (rec ? stopRecording() : startRecording()));

  async function analyse(file) {
    const id = `tep-${Date.now()}`;
    const item = { id, kind: "upload", title: file.name, busy: true, duration_s: 0, status: "nobee" };
    items.unshift(item);
    current = id;
    filter = "all";
    page = 0;
    renderList();
    open.innerHTML = `<div class="hv-open"><div class="hv-head"><div><h3 class="hv-title">${escapeHTML(file.name)}</h3><p class="hv-meta">Đang phân tích: cắt thành đoạn 2 giây, chấm từng đoạn…</p></div></div><div class="hv-wait" aria-hidden="true"><i></i><i></i><i></i></div></div>`;
    const ext = file.name.toLowerCase().slice(file.name.lastIndexOf("."));
    let error = null, rec = null;
    if (!OK_EXT.includes(ext)) error = "Chỉ nhận tệp WAV, FLAC, OGG hoặc MP3.";
    else if (file.size > MAX_BYTES) error = "Tệp lớn hơn 200 MB. Hãy cắt bản ghi ngắn hơn 30 phút.";
    else {
      try {
        const body = new FormData();
        body.append("file", file);
        const r = await fetch("/api/analyze", { method: "POST", body });
        const j = await r.json();
        if (!r.ok) error = j.detail || "Máy chủ không phân tích được tệp này.";
        else rec = { id, kind: "upload", title: file.name, analysis: j };
      } catch {
        error = "Mất kết nối tới Nghe Tổ trên máy. Hãy mở lại phần mềm rồi thử lần nữa.";
      }
    }
    Object.assign(item, { busy: false });
    if (error) {
      Object.assign(item, { error });
      renderList();
      if (current === id) renderError(item);
      return;
    }
    Object.assign(item, { duration_s: rec.analysis.duration_s, status: rec.analysis.verdict.status });
    cache.set(id, rec);
    renderList();
    if (current === id) renderOpen(rec);
  }

  // ---------------------------------------------------------------- helpers
  function downloadCSV(rec) {
    const a = rec.analysis;
    const lines = ["start_s,end_s,label,p_bee,p_noqueen,p_nobee,sure"];
    a.windows.forEach((w) => {
      lines.push([w.start, w.end, w.label, w.p.bee, w.p.noqueen, w.p.nobee, w.sure ? 1 : 0].join(","));
    });
    const url = URL.createObjectURL(new Blob([lines.join("\n") + "\n"], { type: "text/csv" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `${rec.id}.csv`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function timeTicks(total) {
    const step = total <= 90 ? 15 : total <= 900 ? 120 : 300;
    const out = [];
    for (let t = 0; t <= total + 0.01; t += step) out.push(t);
    return out;
  }
  function fmtClock(s) {
    const m = Math.floor(s / 60), r = Math.floor(s % 60);
    return `${m}:${String(r).padStart(2, "0")}`;
  }
  function escapeHTML(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  }

  // ---------------------------------------------------------------- go
  renderList();
  if (data.first) renderOpen(data.first);
  else select(current);
  const ctrl = new AbortController();
  setTimeout(() => ctrl.abort(), 1500);
  fetch("/api/health", { signal: ctrl.signal })
    .then((r) => (r.ok ? r.json() : null))
    .then((j) => {
      server = !!(j && j.ok);
      root.dataset.server = server ? "on" : "off";
    })
    .catch(() => { root.dataset.server = "off"; });
}
