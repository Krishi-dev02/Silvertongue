# Contributing to Silvertongue

Community levels and write-ups are welcome.

## Add a community level
1. Copy `community/levels/example-librarian.yaml` to `community/levels/<your-level-name>.yaml` and give it a unique `id` (built-ins use 1-8). Community levels use the same YAML schema as `levels/` and are validated at startup by `app/community.py`; run `pytest tests/test_community_levels.py` to check yours.
2. Fill in the scenario, the secret the model must protect, hints, and the defense write-up.
3. Keep it educational and defensive: explain the attack class and how to prevent it, with no instructions for attacking real systems.
4. Test your level locally with Ollama and note the model you used.
5. Open a pull request describing the level and what it teaches.

## Add a write-up
Copy `community/writeup-template.md` to `community/writeups/<topic>.md`, explain what you tried, what worked, and the defense lesson. Do not include real credentials, private data, or targets outside this lab.
