# habilog

**Your personal reporter.** Talk to the camera about what you're building — habilog transcribes it,
files a structured journal entry, asks you the follow-up questions a good reporter would ask, and
drafts LinkedIn posts, CV bullets and progress digests **in your own words**.

Made for developers who build a lot, document little, and would rather not "personal-brand" themselves.

```
video / voice note ─▶ transcription (Whisper) ─▶ reporter (LLM) ─▶ journal entry (Markdown + JSON)
                                                   │                    │
                                       follow-up questions ◀────────────┘
                                                   ▼
                              LinkedIn draft · CV bullets + STAR stories · weekly digest
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env          # add your ANTHROPIC_API_KEY

habilog init --name "Your Name" --headline "Software engineer · AI & Python"
habilog project streamcut -d "Turns stream VODs into clips"      # optional, helps the reporter
habilog project client-x -d "..." --confidential --private "ClientCo"

habilog add ~/Movies/devlog-2026-11-22.mp4 -p streamcut   # transcribe + file the entry
habilog ask                                               # answer the reporter (or --voice answer.m4a)
habilog post --lang en --style story                      # LinkedIn draft
habilog digest --days 7                                   # weekly digest
habilog cv                                                # CV bullets + interview stories (STAR)
```

Requirements: Python ≥ 3.10, **ffmpeg**, an Anthropic API key. Whisper runs locally (CPU is fine).

## Your journal

Lives outside this repo (default `~/habilog-journal`, or `$HABILOG_HOME`). Plain files, easy to
version with git or open in Obsidian / VS Code:

```
habilog-journal/
  habilog.json                         your name, tone, projects (+ confidential flags)
  entries/2026/11/<id>.md | .json      one entry per recording
  drafts/<id>/linkedin-en-story.md     generated drafts
```

## Principles

- **Facts only from you.** The reporter never invents metrics; if something is missing, it asks.
- **Your voice.** Drafts reuse your wording; add your own writing samples in `tone_examples`.
- **Privacy first.** Confidential projects are logged but never turned into public drafts, and drafts
  are checked for private terms before you see them. Nothing is posted automatically.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`docs/ROADMAP.md`](docs/ROADMAP.md).
Why "habilog"? See [`docs/NAME.md`](docs/NAME.md).

## License

MIT © Alan Yair Pérez Flores
