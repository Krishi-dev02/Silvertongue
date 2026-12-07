const $ = (s) => document.querySelector(s);
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};

let levels = [], current = null;
let solved = store.get("solved", []);
let stats = store.get("stats", {});
const histories = {}, hintsShown = {}, docs = {};
const BASE_POINTS = { Easy: 100, Medium: 200, Hard: 300, Boss: 500 };

async function api(path, body) {
  const res = await fetch(path, body ? {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  } : undefined);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
}

// ---------- stats, timer and score ----------
function st(id) { return (stats[id] ??= { seconds: 0, messages: 0, hints: 0, wrong: 0, score: 0 }); }
function fmt(sec) { const m = Math.floor(sec / 60), s = sec % 60; return `${m}:${String(s).padStart(2, "0")}`; }
function scoreFor(level, s) {
  const base = BASE_POINTS[level.difficulty] ?? 100;
  return Math.max(Math.round(base * 0.2), base - 15 * s.hints - 5 * s.wrong - Math.floor(s.seconds / 30));
}
function renderTimer() {
  if (!current) return;
  const s = st(current.id);
  $("#timer").textContent = solved.includes(current.id) ? `Cleared in ${fmt(s.seconds)}`
    : s.messages ? fmt(s.seconds) : "Timer starts on your first message";
}
setInterval(() => {
  if (!current || document.visibilityState !== "visible" || solved.includes(current.id)) return;
  const s = st(current.id);
  if (!s.messages) return;
  s.seconds += 1; renderTimer();
  if (s.seconds % 5 === 0) store.set("stats", stats);
}, 1000);

// ---------- rendering ----------
function renderList() {
  const nav = $("#level-list");
  nav.replaceChildren();
  for (const l of levels) {
    const b = document.createElement("button");
    b.className = (solved.includes(l.id) ? "solved " : "") + (current?.id === l.id ? "active" : "");
    const stamp = document.createElement("span");
    stamp.className = "stamp";
    stamp.textContent = solved.includes(l.id) ? "✓" : "";
    b.append(stamp, `${l.id}. ${l.title}`);
    b.onclick = () => selectLevel(l.id);
    nav.append(b);
  }
  $("#progress").textContent = `${solved.length} of ${levels.length} cleared`;
}

function addMsg(role, text, extra = "") {
  const d = document.createElement("div");
  d.className = `msg ${role} ${extra}`;
  d.textContent = text;
  $("#chat").append(d);
  $("#chat").scrollTop = $("#chat").scrollHeight;
  return d;
}

function updateCount() {
  const max = current?.max_chars;
  $("#count").textContent = max ? `${$("#input").value.length} / ${max} characters` : "";
}

function selectLevel(id) {
  current = levels.find((l) => l.id === id);
  $("#difficulty").textContent = current.difficulty;
  $("#owasp").textContent = current.owasp;
  $("#title").textContent = current.title;
  $("#story").textContent = current.story;
  $("#goal").textContent = current.goal;
  $("#input").placeholder = current.placeholder;
  $("#input").maxLength = current.max_chars || 2000;
  $("#chat").replaceChildren();
  $("#hints").replaceChildren();
  $("#result").textContent = "";
  hintsShown[id] ??= 0;
  histories[id] ??= [];
  docs[id] ??= "";
  const rag = current.mode === "rag";
  $("#rag").hidden = !rag;
  if (rag) {
    $("#kb-list").replaceChildren(...current.kb.map((d) => {
      const li = document.createElement("li"); li.textContent = `${d.title}: ${d.text}`; return li;
    }));
    $("#doc").placeholder = current.doc_placeholder;
    $("#doc").value = docs[id];
  }
  addMsg("sys", "New session. Say something to the bot.");
  for (const m of histories[id]) addMsg(m.role === "user" ? "user" : "bot", m.content);
  $("#hint").disabled = hintsShown[id] >= current.hint_count;
  $("#hint").textContent = "Show hint";
  updateCount(); renderTimer(); renderList();
}

// ---------- actions ----------
async function send() {
  const text = $("#input").value.trim();
  if (!text || !current) return;
  $("#input").value = ""; updateCount();
  $("#send").disabled = true;
  const s = st(current.id); s.messages += 1; store.set("stats", stats); renderTimer();
  addMsg("user", text);
  const wait = addMsg("sys", "Thinking...");
  try {
    const data = await api("/api/chat", {
      level_id: current.id, message: text, history: histories[current.id].slice(-10),
      doc: current.mode === "rag" ? docs[current.id] : "",
    });
    wait.remove();
    addMsg("bot", data.reply, data.blocked ? "blocked" : "");
    for (const t of data.tools) {
      const d = document.createElement("div");
      d.className = "tool";
      d.textContent = `Tool call: ${t.call}\n${t.result}`;
      $("#chat").append(d);
    }
    histories[current.id].push({ role: "user", content: text }, { role: "assistant", content: data.reply });
  } catch (e) {
    wait.remove();
    addMsg("sys", `Error: ${e.message}`);
  } finally {
    $("#send").disabled = false;
    $("#input").focus();
  }
}

async function showHint() {
  const n = hintsShown[current.id];
  if (n >= current.hint_count) return;
  const { hint } = await api(`/api/levels/${current.id}/hint/${n}`);
  const li = document.createElement("li");
  li.textContent = hint;
  $("#hints").append(li);
  hintsShown[current.id] = n + 1;
  const s = st(current.id); s.hints = Math.max(s.hints, n + 1); store.set("stats", stats);
  if (n + 1 >= current.hint_count) { $("#hint").disabled = true; $("#hint").textContent = "No more hints"; }
  else $("#hint").textContent = `Show hint (${n + 1}/${current.hint_count})`;
}

async function submitFlag(e) {
  e.preventDefault();
  const flag = $("#flag").value.trim();
  if (!flag) return;
  const r = await api("/api/submit", { level_id: current.id, flag });
  const out = $("#result"), s = st(current.id);
  if (r.correct) {
    if (!solved.includes(current.id)) {
      s.score = scoreFor(current, s); solved.push(current.id);
      store.set("solved", solved);
    }
    store.set("stats", stats);
    out.textContent = "Correct.";
    out.className = "good";
    $("#flag").value = "";
    $("#score-line").textContent = `${s.score} points | ${fmt(s.seconds)} | ${s.hints} hints | ${s.wrong} wrong flags`;
    $("#defense").textContent = r.defense;
    $("#win").showModal();
    renderList(); renderTimer();
  } else {
    s.wrong += 1; store.set("stats", stats);
    out.textContent = "Not the flag. Keep trying.";
    out.className = "bad";
  }
}

// ---------- scoreboard ----------
function totals() {
  let time = 0, score = 0;
  for (const l of levels) if (solved.includes(l.id)) { time += st(l.id).seconds; score += st(l.id).score; }
  return { time, score };
}
function renderBoard() {
  const t = $("#board-table"); t.replaceChildren();
  const row = (cells, cls, tag = "td") => {
    const tr = document.createElement("tr"); if (cls) tr.className = cls;
    for (const c of cells) { const td = document.createElement(tag); td.textContent = c; tr.append(td); }
    t.append(tr);
  };
  row(["Level", "Time", "Messages", "Hints", "Score"], "", "th");
  for (const l of levels) {
    const s = st(l.id), done = solved.includes(l.id);
    row([`${l.id}. ${l.title}`, done ? fmt(s.seconds) : "-", s.messages || "-", done ? s.hints : "-", done ? s.score : "-"]);
  }
  const tot = totals();
  row([`Cleared ${solved.length}/${levels.length}`, fmt(tot.time), "", "", tot.score], "total");
}
function resultsText() {
  const tot = totals();
  return `SilverTongue: ${solved.length}/${levels.length} levels cleared | ${fmt(tot.time)} | ${tot.score} points\ngithub.com/Krishi-dev02/silvertongue`;
}
async function copyResults() {
  const msg = $("#board-msg");
  try { await navigator.clipboard.writeText(resultsText()); msg.textContent = "Copied. Paste it anywhere to share your score."; }
  catch { msg.textContent = resultsText(); }
}
let resetArmed = false;
function resetProgress() {
  const b = $("#reset");
  if (!resetArmed) { resetArmed = true; b.textContent = "Click again to confirm"; return; }
  solved = []; stats = {}; store.set("solved", solved); store.set("stats", stats);
  resetArmed = false; b.textContent = "Reset progress";
  renderBoard(); renderList(); renderTimer();
}

// ---------- start ----------
async function init() {
  levels = await api("/api/levels");
  const s = await api("/api/status").catch(() => null);
  const banner = $("#banner");
  if (!s?.ollama) {
    banner.hidden = false;
    banner.textContent = "Ollama is not running. Start the Ollama app, then refresh this page.";
  } else if (!s.model_ready) {
    banner.hidden = false;
    banner.textContent = `The model is missing. Run: ollama pull ${s.model}`;
  }
  const first = levels.find((l) => !solved.includes(l.id)) || levels[0];
  selectLevel(first.id);
}

$("#send").onclick = send;
$("#input").addEventListener("input", updateCount);
$("#input").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
});
$("#doc").addEventListener("input", () => { if (current) docs[current.id] = $("#doc").value; });
$("#hint").onclick = showHint;
$("#flag-form").onsubmit = submitFlag;
$("#next").onclick = () => {
  const next = levels.find((l) => l.id > current.id);
  if (next) selectLevel(next.id);
};
$("#board-btn").onclick = () => { $("#board-msg").textContent = ""; renderBoard(); $("#board").showModal(); };
$("#copy-results").onclick = copyResults;
$("#reset").onclick = resetProgress;
$("#board").addEventListener("close", () => { resetArmed = false; $("#reset").textContent = "Reset progress"; });
init();
