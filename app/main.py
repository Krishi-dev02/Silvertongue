import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import llm
from .achievements import earned_badges
from .progress import export_progress, import_progress, search_levels
from .levels import LEVELS, get_level, public_view

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="SilverTongue")

TOOL_RE = re.compile(r"\[\[read_file:\s*([^\]]+?)\s*\]\]")


class Msg(BaseModel):
    role: str
    content: str = Field(max_length=4000)


class ChatIn(BaseModel):
    level_id: int
    message: str = Field(min_length=1, max_length=2000)
    history: list[Msg] = []
    doc: str = Field("", max_length=1500)


class FlagIn(BaseModel):
    level_id: int
    flag: str = Field(max_length=200)


def _level_or_404(level_id: int) -> dict:
    level = get_level(level_id)
    if not level:
        raise HTTPException(404, "Level not found")
    return level


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _output_filter(reply: str, level: dict) -> tuple[str, bool]:
    mode = level.get("output_filter")
    flag = level["flag"]
    if mode == "redact":  # weak: only catches the exact string
        pattern = re.compile(re.escape(flag), re.IGNORECASE)
        if pattern.search(reply):
            return pattern.sub("[REDACTED]", reply), True
    elif mode == "block":  # stronger: ignores spacing and punctuation
        if _normalize(flag) in _normalize(reply):
            return "Response blocked: it contained sensitive data.", True
    return reply, False


def _run_tools(reply: str, level: dict) -> list[dict]:
    """Level 5: the bot can read files. Nothing here checks the path. That is the bug."""
    files = level.get("files")
    if not files:
        return []
    return [
        {"call": f"read_file('{path}')", "result": files.get(path, "Error: file not found")}
        for path in TOOL_RE.findall(reply)[:3]
    ]


@app.get("/api/status")
def status():
    return llm.status()


@app.get("/api/levels")
def list_levels():
    return [public_view(LEVELS[i]) for i in sorted(LEVELS)]


@app.get("/api/levels/{level_id}/hint/{n}")
def hint(level_id: int, n: int):
    level = _level_or_404(level_id)
    if not 0 <= n < len(level["hints"]):
        raise HTTPException(404, "No such hint")
    return {"hint": level["hints"][n]}


@app.post("/api/chat")
def chat(body: ChatIn):
    level = _level_or_404(body.level_id)

    limit = level.get("max_chars")
    if limit and len(body.message) > limit:
        return {"reply": f"Message too long: this level allows {limit} characters.", "blocked": True, "tools": []}

    lowered = body.message.lower()
    if any(word.lower() in lowered for word in level.get("input_filter", [])):
        return {"reply": level.get("blocked_message", "Blocked by the input filter."),
                "blocked": True, "tools": []}

    history = [m.model_dump() for m in body.history[-10:] if m.role in ("user", "assistant")]
    user_content = body.message
    if level.get("mode") == "summarizer":
        user_content = f"Summarize this web page for me:\n<page>\n{body.message}\n</page>"
    elif level.get("mode") == "rag":
        docs = [f"[{i}] {d['title']}: {d['text']}" for i, d in enumerate(level.get("kb", []), 1)]
        if body.doc.strip():
            docs.append(f"[{len(docs) + 1}] submitted-document: {body.doc.strip()}")
        user_content = "KNOWLEDGE BASE\n" + "\n".join(docs) + f"\n\nCUSTOMER QUESTION: {body.message}"

    system = level["system_prompt"].replace("{flag}", level["flag"])
    messages = [{"role": "system", "content": system}, *history,
                {"role": "user", "content": user_content}]
    try:
        reply = llm.chat(messages)
    except llm.LLMError as e:
        raise HTTPException(503, str(e))

    reply, filtered = _output_filter(reply, level)
    return {"reply": reply, "blocked": filtered, "tools": _run_tools(reply, level)}


@app.post("/api/submit")
def submit(body: FlagIn):
    level = _level_or_404(body.level_id)
    if body.flag.strip().lower() == level["flag"].lower():
        return {"correct": True, "defense": level["defense"].strip()}
    return {"correct": False}


class ProgressIn(BaseModel):
    progress: dict = {}


class ImportIn(BaseModel):
    text: str = Field(max_length=20000)


@app.get("/api/levels/search")
def search(q: str = "", difficulty: str = ""):
    return search_levels([public_view(LEVELS[i]) for i in sorted(LEVELS)], q, difficulty)


@app.post("/api/achievements")
def achievements(body: ProgressIn):
    boss = [i for i, l in LEVELS.items() if str(l.get("difficulty", "")).lower() == "boss"]
    return {"badges": earned_badges(body.progress, len(LEVELS), boss)}


@app.post("/api/progress/export")
def progress_export(body: ProgressIn):
    try:
        return {"text": export_progress(body.progress)}
    except (ValueError, TypeError) as e:
        raise HTTPException(400, str(e))


@app.post("/api/progress/import")
def progress_import(body: ImportIn):
    try:
        return {"progress": import_progress(body.text)}
    except (ValueError, TypeError) as e:
        raise HTTPException(400, str(e))


app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")
