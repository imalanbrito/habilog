"""A journal entry: what you said, structured the way a reporter would file it."""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import asdict, dataclass, field


@dataclass
class QA:
    question: str
    answer: str = ""


@dataclass
class Entry:
    id: str                       # "2026-11-22-streamcut-cut-silences"
    date: str                     # ISO date of the recording
    project: str
    title: str                    # one-line headline, reporter style
    summary: str                  # 2-4 sentences, plain language
    did: list[str] = field(default_factory=list)          # what was done
    problems: list[str] = field(default_factory=list)     # obstacles hit
    solutions: list[str] = field(default_factory=list)    # how they were solved
    decisions: list[str] = field(default_factory=list)    # choices + why
    results: list[str] = field(default_factory=list)      # outcomes, ideally measurable
    learned: list[str] = field(default_factory=list)
    next_steps: list[str] = field(default_factory=list)
    tech: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    quotes: list[str] = field(default_factory=list)       # literal lines worth reusing in posts
    followups: list[QA] = field(default_factory=list)     # reporter questions and your answers
    sensitive: list[str] = field(default_factory=list)    # things flagged as possibly confidential
    source: str = ""              # original media file
    duration_s: float = 0.0
    transcript: str = ""

    # ---- serialization -------------------------------------------------------------------
    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "Entry":
        d = dict(d)
        d["followups"] = [QA(**q) if isinstance(q, dict) else QA(str(q)) for q in d.get("followups", [])]
        known = Entry.__dataclass_fields__
        return Entry(**{k: v for k, v in d.items() if k in known})

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    def open_questions(self) -> list[QA]:
        return [q for q in self.followups if not q.answer.strip()]

    def to_markdown(self) -> str:
        """Human-readable version (what you open in VS Code / Obsidian)."""
        out = [f"# {self.title}", "",
               f"**Fecha:** {self.date} · **Proyecto:** {self.project}"
               + (f" · **Tech:** {', '.join(self.tech)}" if self.tech else ""), "", self.summary, ""]
        sections = [("Qué hice", self.did), ("Problemas", self.problems), ("Cómo lo resolví", self.solutions),
                    ("Decisiones", self.decisions), ("Resultados", self.results), ("Aprendí", self.learned),
                    ("Siguiente", self.next_steps), ("Frases para reutilizar", [f"“{q}”" for q in self.quotes]),
                    ("⚠ Posiblemente confidencial", self.sensitive)]
        for name, items in sections:
            if items:
                out += [f"## {name}", *[f"- {i}" for i in items], ""]
        if self.followups:
            out.append("## Preguntas del reportero")
            pending = f"_(sin responder: `habilog ask {self.id}`)_"
            for q in self.followups:
                out += [f"- **{q.question}**", f"  {q.answer.strip() or pending}"]
            out.append("")
        if self.tags:
            out += [" ".join(f"#{t}" for t in self.tags), ""]
        out += ["<details><summary>Transcripción</summary>", "", self.transcript, "", "</details>", ""]
        return "\n".join(out)


def slugify(text: str, max_len: int = 48) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return text[:max_len].rstrip("-") or "entry"


def make_id(date: str, project: str, title: str) -> str:
    return f"{date}-{slugify(project, 20)}-{slugify(title, 40)}"
