"""Drafts built from journal entries: LinkedIn posts, CV bullets, weekly digests."""
from __future__ import annotations

import json
import re

from .config import Config
from .entry import Entry
from .llm import LLM, prompt

STYLES = {
    "story": "a short story: the problem you hit, what you tried, what worked, one lesson",
    "lesson": "one concrete technical lesson, explained simply, with the project as the example",
    "update": "a progress update: what shipped this time, one detail that makes it real, what's next",
    "behind": "behind the scenes: a decision you made and why, including the trade-off",
}


def _entry_brief(e: Entry) -> str:
    d = e.to_dict()
    for k in ("transcript", "source", "duration_s", "id"):
        d.pop(k, None)
    return json.dumps(d, ensure_ascii=False, indent=2)


def _tone(cfg: Config) -> str:
    ex = "\n\n".join(f"<example>\n{t}\n</example>" for t in cfg.tone_examples[:3])
    return cfg.tone + (f"\n\nWriting samples that sound like the author:\n{ex}" if ex else "")


def privacy_issues(text: str, cfg: Config, e: Entry | None = None) -> list[str]:
    """Private terms or flagged sensitive items that leaked into a draft (case-insensitive)."""
    terms = cfg.private_terms() + (e.sensitive if e else [])
    low = text.lower()
    return [t for t in terms if len(t) > 2 and re.search(r"\b" + re.escape(t.lower()) + r"\b", low)]


def linkedin_post(llm: LLM, cfg: Config, e: Entry, lang: str | None = None, style: str = "story") -> str:
    if cfg.is_confidential(e.project):
        raise SystemExit(f"El proyecto '{e.project}' está marcado como confidencial; no genero borradores públicos. "
                         "Cambia `confidential` en habilog.json si ya puedes hablar de él.")
    user = prompt("linkedin", entry=_entry_brief(e), lang=lang or cfg.post_language,
                  style=STYLES.get(style, style), tone=_tone(cfg), name=cfg.name or "the author",
                  headline=cfg.headline or "")
    return llm.complete(prompt("system_writer"), user, max_tokens=1500).strip()


def cv_bullets(llm: LLM, cfg: Config, entries: list[Entry], lang: str | None = None) -> str:
    public = [e for e in entries if not cfg.is_confidential(e.project)]
    user = prompt("cv", entries="\n\n".join(_entry_brief(e) for e in public), lang=lang or cfg.post_language)
    return llm.complete(prompt("system_writer"), user, max_tokens=2000).strip()


def digest(llm: LLM, cfg: Config, entries: list[Entry], lang: str | None = None) -> str:
    user = prompt("digest", entries="\n\n".join(_entry_brief(e) for e in entries), lang=lang or cfg.post_language,
                  tone=_tone(cfg))
    return llm.complete(prompt("system_writer"), user, max_tokens=2000).strip()
