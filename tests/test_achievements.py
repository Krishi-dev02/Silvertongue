import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.achievements import earned_badges

def ids(progress, total=8, boss=(6,)):
    return {b["id"] for b in earned_badges(progress, total, boss) if b["earned"]}

def test_none():
    assert ids({}) == set()
def test_first_and_no_hints():
    assert ids({1: {"solved": True, "hints": 0, "seconds": 300}}) == {"first_blood", "no_hints"}
def test_boss_speed_halfway():
    p = {i: {"solved": True, "hints": 1, "seconds": 30} for i in (1, 2, 3, 6)}
    assert {"hat_trick", "halfway", "boss_slayer", "speedrunner"} <= ids(p)
def test_completionist():
    p = {i: {"solved": True, "hints": 2, "seconds": 500} for i in range(1, 9)}
    assert "completionist" in ids(p)
