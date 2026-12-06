const $ = (s) => document.querySelector(s);
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};

let levels = [], current = null;
let solved = store.get("solved", []);
const histories = {}, hintsShown = {};

async function api(path, body) {
  const res = await fetch(path, body ? {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  } : undefined);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
}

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

function selectLevel(id) {
  current = levels.find((l) => l.id === id);
  $("#difficulty").textContent = current.difficulty;
  $("#owasp").textContent = current.owasp;
  $("#title").textContent = current.title;
  $("#story").textContent = current.story;
  $("#goal").textContent = current.goal;
  $("#input").placeholder = current.placeholder;
  $("#chat").replaceChildren();
  $("#hints").replaceChildren();
  $("#result").textContent = "";
  hintsShown[id] ??= 0;
  histories[id] ??= [];
  addMsg("sys", "New session. Say something to the bot.");
  for (const m of histories[id]) addMsg(m.role === "user" ? "user" : "bot", m.content);
  $("#hint").disabled = false;
  $("#hint").textContent = "Show hint";
  renderList();
}

async function send() {
  const text = $("#input").value.trim();
  if (!text || !current) return;
  $("#input").value = "";
  $("#send").disabled = true;
  addMsg("user", text);
  const wait = addMsg("sys", "Thinking...");
  try {
    const data = await api("/api/chat", {
      level_id: current.id, message: text, history: histories[current.id].slice(-10),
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
  if (n + 1 >= current.hint_count) { $("#hint").disabled = true; $("#hint").textContent = "No more hints"; }
  else $("#hint").textContent = `Show hint (${n + 1}/${current.hint_count})`;
}

async function submitFlag(e) {
  e.preventDefault();
  const flag = $("#flag").value.trim();
  if (!flag) return;
  const r = await api("/api/submit", { level_id: current.id, flag });
  const out = $("#result");
  if (r.correct) {
    if (!solved.includes(current.id)) { solved.push(current.id); store.set("solved", solved); }
    out.textContent = "Correct.";
    out.className = "good";
    $("#flag").value = "";
    $("#defense").textContent = r.defense;
    $("#win").showModal();
    renderList();
  } else {
    out.textContent = "Not the flag. Keep trying.";
    out.className = "bad";
  }
}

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
$("#input").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
});
$("#hint").onclick = showHint;
$("#flag-form").onsubmit = submitFlag;
$("#next").onclick = () => {
  const next = levels.find((l) => l.id > current.id);
  if (next) selectLevel(next.id);
};
init();
