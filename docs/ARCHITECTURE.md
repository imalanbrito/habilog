# Architecture

## Flow

1. **Ingest** (`media.py`): any video/audio → 16 kHz mono WAV with ffmpeg (`--track` picks an OBS track).
2. **Transcribe** (`transcribe.py`): faster-whisper, 15-min chunks, word timestamps, VAD.
   Output `{"text", "segments", "words"}`; `timestamped()` renders `[mm:ss] text` for prompts.
3. **File the entry** (`reporter.file_entry`): LLM reads the transcript + known projects and returns
   JSON → `Entry` (what was done, problems, solutions, decisions, results, learned, next steps, tech,
   tags, literal quotes, sensitive items) + up to 4 **follow-up questions**.
4. **Interview** (`reporter.integrate_answers`): your answers (typed or a voice note) are folded back
   into the entry, keeping your wording.
5. **Store** (`store.Journal`): `entries/YYYY/MM/<id>.json` is the source of truth; `.md` is regenerated.
6. **Generate** (`generate.py`): LinkedIn post (styles: story, lesson, update, behind), CV bullets +
   STAR interview stories, progress digest. `privacy_issues()` scans drafts for private terms.

## Design rules

- **The LLM is behind one method**: `LLM.complete(system, user) -> str` (`llm.py`). Anthropic is the
  default backend; tests use `FakeLLM`. Adding OpenAI/Ollama = one small class.
- **Prompts are files** (`habilog/prompts/*.md`, `{placeholder}` substitution). Iterate on them
  without touching code. The "no invented facts" and "no buzzwords" rules live in the system prompts.
- **JSON in, JSON out**: the reporter answers JSON; `parse_json` tolerates fences/prose around it.
- **No network in tests**, no media in tests: fixtures are tiny JSON/strings.
- **The journal is plain files** so it can be versioned, grepped, synced, and read without habilog.

## Modules

| Module | Responsibility |
|---|---|
| `cli.py` | argparse commands, user-facing messages (Spanish) |
| `config.py` | `habilog.json`: name, headline, tone, languages, models, projects (confidential, private terms) |
| `entry.py` | `Entry` / `QA` dataclasses, Markdown rendering, ids |
| `store.py` | journal layout on disk, lookups (`last`, prefix) |
| `media.py` | ffmpeg/ffprobe helpers |
| `transcribe.py` | faster-whisper |
| `llm.py` | LLM backends, prompt loading, JSON parsing, `.env` loader |
| `reporter.py` | extraction + follow-up integration |
| `generate.py` | drafts + privacy check |
