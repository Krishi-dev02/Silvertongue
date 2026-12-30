"""Achievement badges for SilverTongue progress (pure logic, no I/O)."""

BADGES = [
    ("first_blood", "First Blood", "Solve your first level"),
    ("hat_trick", "Hat Trick", "Solve 3 levels"),
    ("halfway", "Halfway There", "Solve half the levels"),
    ("boss_slayer", "Boss Slayer", "Beat a Boss level"),
    ("no_hints", "No Hints Needed", "Solve a level without hints"),
    ("speedrunner", "Speedrunner", "Solve a level in under 60 seconds"),
    ("completionist", "Completionist", "Solve every level"),
]

def earned_badges(progress: dict, total_levels: int, boss_ids=()) -> list[dict]:
    """progress: {level_id: {solved, hints, seconds}}. Returns earned badges."""
    solved = {int(k): v for k, v in progress.items() if v.get("solved")}
    earned = set()
    if solved: earned.add("first_blood")
    if len(solved) >= 3: earned.add("hat_trick")
    if total_levels and len(solved) * 2 >= total_levels: earned.add("halfway")
    if any(i in solved for i in boss_ids): earned.add("boss_slayer")
    if any(v.get("hints", 0) == 0 for v in solved.values()): earned.add("no_hints")
    if any(0 < v.get("seconds", 9999) < 60 for v in solved.values()): earned.add("speedrunner")
    if total_levels and len(solved) >= total_levels: earned.add("completionist")
    return [{"id": i, "name": n, "description": d, "earned": i in earned}
            for i, n, d in BADGES]
