"""Loads level definitions from the levels/ folder (one YAML file per level),
plus any validated community levels from community/levels/."""

from pathlib import Path

from .community import REQUIRED, load_community_levels, load_level_file

ROOT_DIR = Path(__file__).resolve().parent.parent
LEVELS_DIR = ROOT_DIR / "levels"
COMMUNITY_LEVELS_DIR = ROOT_DIR / "community" / "levels"


def load_levels(levels_dir=LEVELS_DIR,
                community_dir=COMMUNITY_LEVELS_DIR) -> dict[int, dict]:
    levels = {}
    for path in sorted(Path(levels_dir).glob("*.yaml")):
        data = load_level_file(path)
        levels[int(data["id"])] = data
    # Community levels use the same schema and must not reuse a built-in id.
    levels.update(load_community_levels(community_dir,
                                        existing_ids=levels.keys()))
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
