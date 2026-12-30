"""Progress export/import validation for SilverTongue.

Progress lives in the browser; this lets players back it up as JSON
and restore it, with strict validation so a bad file can't break the UI.
"""
import json

MAX_LEVELS = 200

def export_progress(progress: dict) -> str:
    clean = _validate(progress)
    return json.dumps({"app": "SilverTongue", "version": 1, "progress": clean},
                      indent=2, sort_keys=True)

def import_progress(text: str) -> dict:
    data = json.loads(text)
    if not isinstance(data, dict) or data.get("app") != "SilverTongue":
        raise ValueError("Not a SilverTongue progress file")
    return _validate(data.get("progress", {}))

def _validate(progress) -> dict:
    if not isinstance(progress, dict) or len(progress) > MAX_LEVELS:
        raise ValueError("Invalid progress data")
    clean = {}
    for key, value in progress.items():
        level_id = int(key)  # raises ValueError on junk keys
        if not isinstance(value, dict):
            raise ValueError("Invalid level entry")
        clean[str(level_id)] = {
            "solved": bool(value.get("solved", False)),
            "hints": max(0, int(value.get("hints", 0))),
            "seconds": max(0, int(value.get("seconds", 0))),
            "messages": max(0, int(value.get("messages", 0))),
        }
    return clean

def search_levels(levels: list[dict], query: str = "", difficulty: str = "") -> list[dict]:
    """Filter public level views by text and/or difficulty (case-insensitive)."""
    q, d = query.strip().lower(), difficulty.strip().lower()
    out = []
    for level in levels:
        hay = " ".join(str(level.get(k, "")) for k in ("title", "owasp", "story", "goal")).lower()
        if q and q not in hay:
            continue
        if d and str(level.get("difficulty", "")).lower() != d:
            continue
        out.append(level)
    return out
