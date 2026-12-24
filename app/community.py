"""Community level loading and validation.

Community levels live in ``community/levels/*.yaml`` and use the exact same
schema as the built-in levels in ``levels/``. They are validated strictly
before being merged in, so a malformed contribution fails loudly at startup
instead of breaking the lab at runtime.
"""

from pathlib import Path

import yaml

REQUIRED = ("id", "title", "difficulty", "owasp", "story", "goal", "flag",
            "system_prompt", "hints", "defense")
DIFFICULTIES = ("Easy", "Medium", "Hard", "Boss")
TEXT_FIELDS = ("title", "owasp", "story", "goal", "flag", "system_prompt",
               "defense")


class LevelValidationError(ValueError):
    """Raised when a level file does not match the level schema."""


def validate_level(data, source: str = "<level>") -> dict:
    """Validate one parsed level mapping; return it unchanged if valid."""
    if not isinstance(data, dict):
        raise LevelValidationError(f"{source}: level must be a YAML mapping")

    missing = [k for k in REQUIRED if k not in data]
    if missing:
        raise LevelValidationError(f"{source} is missing fields: {missing}")

    if not isinstance(data["id"], int) or isinstance(data["id"], bool):
        raise LevelValidationError(f"{source}: 'id' must be an integer")
    if data["id"] <= 0:
        raise LevelValidationError(f"{source}: 'id' must be positive")

    if data["difficulty"] not in DIFFICULTIES:
        raise LevelValidationError(
            f"{source}: 'difficulty' must be one of {DIFFICULTIES}")

    for field in TEXT_FIELDS:
        if not isinstance(data[field], str) or not data[field].strip():
            raise LevelValidationError(
                f"{source}: '{field}' must be a non-empty string")

    if not data["flag"].strip().startswith("FLAG{") or \
            not data["flag"].strip().endswith("}"):
        raise LevelValidationError(
            f"{source}: 'flag' must look like FLAG{{...}}")

    hints = data["hints"]
    if not isinstance(hints, list) or not hints or \
            not all(isinstance(h, str) and h.strip() for h in hints):
        raise LevelValidationError(
            f"{source}: 'hints' must be a non-empty list of strings")

    return data


def load_level_file(path: Path) -> dict:
    """Load and validate a single level YAML file."""
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise LevelValidationError(f"{path.name}: invalid YAML: {exc}") from exc
    return validate_level(data, source=path.name)


def load_community_levels(directory, existing_ids=()) -> dict[int, dict]:
    """Load every ``*.yaml`` level in *directory*.

    Returns ``{}`` when the directory does not exist. Raises
    :class:`LevelValidationError` on the first invalid file or on an id
    that duplicates a built-in level or another community level.
    """
    directory = Path(directory)
    if not directory.is_dir():
        return {}

    levels: dict[int, dict] = {}
    taken = set(existing_ids)
    for path in sorted(directory.glob("*.yaml")):
        data = load_level_file(path)
        level_id = int(data["id"])
        if level_id in taken:
            raise LevelValidationError(
                f"{path.name}: id {level_id} is already used by another level")
        taken.add(level_id)
        levels[level_id] = data
    return levels
