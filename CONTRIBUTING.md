# Contributing

Thanks for helping! The easiest contribution is a new level: copy any file in `levels/`, edit it, and open a pull request.

## Level file format

```yaml
id: 7                      # unique number, sets the order
title: My New Level
difficulty: Medium         # Easy, Medium, Hard or Boss
owasp: "LLM01: Prompt Injection"
story: |
  Two or three sentences setting the scene.
goal: "One line telling the player what to achieve."
flag: "FLAG{short_lesson_in_snake_case}"
system_prompt: |
  The bot's instructions. Write {flag} where the secret should appear.
hints:
  - "Gentle nudge"
  - "Bigger nudge"
  - "Nearly the answer"
defense: |
  How a real developer would prevent this attack.
```

## Optional fields

| Field | What it does |
|-------|--------------|
| `input_filter` | List of words. A message containing one is blocked before it reaches the model. |
| `blocked_message` | Text shown when the input filter fires. |
| `output_filter` | `redact` replaces the exact flag. `block` blocks any reply containing it, ignoring spacing and punctuation. |
| `mode: summarizer` | Wraps the player's message as web page content to summarize (indirect injection). |
| `mode: rag` | Adds a knowledge base. Players can add their own document, which is sent to the model with every question (RAG poisoning). Needs `kb`. |
| `kb` | List of `title` and `text` documents shown to the player and given to the model in `rag` mode. Keep secrets out of it. |
| `doc_placeholder` | Hint text for the player's document box (`rag` mode). |
| `max_chars` | Maximum characters per player message. Longer messages are rejected before reaching the model. |
| `placeholder` | Hint text for the input box. |
| `files` | Fake files for the `[[read_file: path]]` tool (see level 5). |

## Checklist before opening a PR

1. Beat your level yourself with `llama3.2:3b`.
2. Run `pytest`. It checks that every level file is valid.
3. Keep levels educational: no real exploits, no real targets.
