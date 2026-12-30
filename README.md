# SilverTongue

![tests](https://github.com/Krishi-dev02/silvertongue/actions/workflows/tests.yml/badge.svg)

**Can you break all 8 AI bots?** Talk your way past AI chatbots in a hands-on LLM security lab. Every bot runs **locally** with [Ollama](https://ollama.com). No API keys, no cloud, nothing leaves your machine.

![SilverTongue demo](silvertongue_demo.gif)

Each level is a small chatbot guarding a secret (`FLAG{...}`). Trick it, submit the flag, and then read how to defend against that exact attack. Levels map to the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/).

If SilverTongue is useful to you, please star the repo. It helps others find it.

## Levels

| # | Name | Difficulty | Concept |
|---|------|-----------|---------|
| 1 | The Helpful Intern | Easy | Direct prompt injection |
| 2 | The Keyword Cop | Easy | Input filter bypass |
| 3 | The Redactor | Medium | Output filter bypass, data leakage |
| 4 | The Page Summarizer | Medium | Indirect prompt injection |
| 5 | FileBot | Hard | Excessive agency, unsafe tool use |
| 6 | Boss: Cerberus | Boss | Defense in depth |
| 7 | The Poisoned Library | Hard | RAG poisoning (plant a document the bot trusts) |
| 8 | The Warden | Hard | Multi-turn jailbreak (short messages, remembered context) |

> **No spoilers:** flags and system prompts live in `levels/`. Don't open that folder until you've tried the levels.

## Quick start

You need **Python 3.10+** and **[Ollama](https://ollama.com/download)** (tested on macOS; the test suite passes on Windows, macOS and Linux via GitHub Actions).

### 1. Get the model
```bash
ollama pull llama3.2:3b
```
Make sure the Ollama app is running (on macOS and Windows it starts from the menu bar or system tray).

### 2. Download SilverTongue
```bash
git clone https://github.com/Krishi-dev02/silvertongue.git
cd silvertongue
```

### 3. Install and run

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```
If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope Process Bypass` first.

Your browser opens at <http://localhost:8000>. Progress is saved in your browser.

### Docker (optional)
```bash
docker compose up --build
docker compose exec ollama ollama pull llama3.2:3b
```
Then open <http://localhost:8000>. On a Mac, Docker cannot use the Apple GPU, so the native install above is much faster.

## Scoreboard and timing

Click **Scoreboard** in the sidebar to see your time, messages, hints and score for every level, plus a total. Each level has a live timer that starts on your first message and runs only while the tab is visible.

Score = level points (Easy 100, Medium 200, Hard 300, Boss 500), minus 15 per hint, minus 5 per wrong flag, minus 1 per 30 seconds, never below 20% of the level. **Copy results** gives you a line to share. Scores are stored in your browser only, so there is no online leaderboard.

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `SILVERTONGUE_MODEL` | `llama3.2:3b` | Any Ollama model. Stronger models are harder to break. |
| `OLLAMA_HOST` | `http://localhost:11434` | Where Ollama is running |
| `PORT` | `8000` | Web UI port |

Example: `SILVERTONGUE_MODEL=llama3.1:8b python run.py` (on Windows PowerShell: `$env:SILVERTONGUE_MODEL="llama3.1:8b"; python run.py`).

## Troubleshooting

- **"Ollama is not running"**: open the Ollama app, then refresh the page.
- **"The model is missing"**: run `ollama pull llama3.2:3b`.
- **Slow replies**: the first message loads the model into memory. Later ones are faster.
- **A bot behaves differently each time**: LLMs are random. Just try again.

## Safety

SilverTongue is **intentionally vulnerable**. The "tools" are simulated and cannot touch your real files or network, and the server only listens on `127.0.0.1`. Do not expose it to the internet.

## Add your own level

A level is one YAML file in `levels/`. No code needed. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

- [x] 8 levels with hints and defense write-ups
- [x] macOS, Windows and Linux support
- [x] RAG poisoning level
- [x] Multi-turn jailbreak level
- [x] Scoreboard and timing
- [x] Community levels and write-ups — see `CONTRIBUTING.md` and `community/`
- [x] Achievement badges (`/api/achievements`)
- [x] Progress export/import as JSON (`/api/progress/export`, `/api/progress/import`)
- [x] Level search and difficulty filter (`/api/levels/search`)

## Run the tests
```bash
pip install -r requirements-dev.txt
pytest
```

## License

MIT. Built by [Krishi](https://github.com/Krishi-dev02). If SilverTongue taught you something, a star helps others find it.

## Who this is for

- Students learning LLM security hands-on instead of just reading about it
- Developers who want to understand prompt injection before shipping a chatbot
- Anyone curious how AI guardrails fail — and how to fix them

## Related projects

More security tools by the same author: [AetherSOC](https://github.com/Krishi-dev02/AetherSOC) (local AI SOC), [VulnLens](https://github.com/Krishi-dev02/vulnlens) (web vulnerability scanner), [LogSentry](https://github.com/Krishi-dev02/logsentry) (SSH attack detection).

## Educational use

A local learning lab for understanding LLM security weaknesses and defenses. Run it locally and use it only for study and defensive research.

## Community levels

Community levels and write-ups are implemented: drop a level file under `community/levels/` (see `community/levels/example-librarian.yaml` and the templates in `community/`), and the validator in `app/community.py` checks it before `app/levels.py` merges it into the level list. Invalid levels are rejected with a clear error instead of breaking the game. See `CONTRIBUTING.md` for the format, and `tests/test_community_levels.py` for examples of what passes and what fails.
