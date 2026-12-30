import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_level_search():
    data = client.get("/api/levels/search", params={"difficulty": "easy"}).json()
    assert data and all(l["difficulty"].lower() == "easy" for l in data)
    assert client.get("/api/levels/search", params={"q": "zzzznope"}).json() == []

def test_achievements_endpoint():
    r = client.post("/api/achievements", json={"progress": {"1": {"solved": True, "hints": 0, "seconds": 30}}}).json()
    earned = {b["id"] for b in r["badges"] if b["earned"]}
    assert {"first_blood", "no_hints", "speedrunner"} <= earned

def test_progress_export_import_endpoints():
    p = {"1": {"solved": True, "hints": 1, "seconds": 90, "messages": 3}}
    text = client.post("/api/progress/export", json={"progress": p}).json()["text"]
    back = client.post("/api/progress/import", json={"text": text}).json()["progress"]
    assert back == p
    bad = client.post("/api/progress/import", json={"text": '{"app":"x","progress":{}}'})
    assert bad.status_code == 400
