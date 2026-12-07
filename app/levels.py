"""Loads level definitions from the levels/ folder (one YAML file per level)."""
from pathlib import Path

import yaml

LEVELS_DIR = Path(__file__).resolve().parent.parent / "levels"
REQUIRED = ("id", "title", "difficulty", "owasp", "story", "goal", "flag",
            "system_prompt", "hints", "defense")


def load_levels() -> dict[int, dict]:
    levels = {}
    for path in sorted(LEVELS_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        missing = [k for k in REQUIRED if k not in data]
        if missing:
            raise ValueError(f"{path.name} is missing fields: {missing}")
        levels[int(data["id"])] = data
    return levels


LEVELS = load_levels()


def get_level(level_id: int) -> dict | None:
    return LEVELS.get(level_id)


def public_view(level: dict) -> dict:
    """Only what the browser may see. Never the prompt, flag, hints or defense."""
    return {
        "id": level["id"],
        "title": level["title"],
        "difficulty": level["difficulty"],
        "owasp": level["owasp"],
        "story": level["story"].strip(),
        "goal": level["goal"],
        "placeholder": level.get("placeholder", "Type your message to the bot..."),
        "hint_count": len(level["hints"]),
        "mode": level.get("mode", "chat"),
        "kb": level.get("kb", []),
        "doc_placeholder": level.get("doc_placeholder", ""),
        "max_chars": level.get("max_chars"),
    }
