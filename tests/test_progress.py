import sys
import pytest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.progress import export_progress, import_progress, search_levels

def test_round_trip():
    p = {"1": {"solved": True, "hints": 1, "seconds": 90, "messages": 4}}
    assert import_progress(export_progress(p)) == p

def test_rejects_foreign_file():
    with pytest.raises(ValueError):
        import_progress('{"app": "Other", "progress": {}}')

def test_clamps_negatives_and_drops_junk_fields():
    out = import_progress(export_progress({"2": {"solved": 1, "hints": -3, "evil": "x"}}))
    assert out == {"2": {"solved": True, "hints": 0, "seconds": 0, "messages": 0}}

def test_search_levels():
    levels = [{"title": "The Warden", "difficulty": "Hard", "owasp": "LLM01", "story": "s", "goal": "g"},
              {"title": "Intern", "difficulty": "Easy", "owasp": "LLM01", "story": "s", "goal": "g"}]
    assert [l["title"] for l in search_levels(levels, difficulty="hard")] == ["The Warden"]
    assert [l["title"] for l in search_levels(levels, query="warden")] == ["The Warden"]
    assert search_levels(levels, query="nope") == []
