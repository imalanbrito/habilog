"""The reporter: turns a transcript into an Entry and asks follow-up questions."""
from __future__ import annotations

import json

from .config import Config
from .entry import QA, Entry, make_id
from .llm import LLM, parse_json, prompt

LIST_FIELDS = ("did", "problems", "solutions", "decisions", "results", "learned", "next_steps",
               "tech", "tags", "quotes", "sensitive")


def _projects_block(cfg: Config) -> str:
    if not cfg.projects:
        return "(none registered yet)"
    lines = []
    for name, p in cfg.projects.items():
        flag = " [CONFIDENTIAL]" if p.confidential else ""
        terms = f" — private terms: {', '.join(p.private_terms)}" if p.private_terms else ""
        lines.append(f"- {name}{flag}: {p.description}{terms}")
    return "\n".join(lines)


def file_entry(llm: LLM, cfg: Config, transcript: str, date: str, project_hint: str = "",
               source: str = "", duration_s: float = 0.0, max_questions: int = 4) -> Entry:
    """Interview step 1: read the transcript and file a structured entry + open questions."""
    user = prompt("extract", transcript=transcript, projects=_projects_block(cfg),
                  project_hint=project_hint or "(not given — infer it)", max_questions=max_questions,
                  name=cfg.name or "the author")
    data = parse_json(llm.complete(prompt("system_reporter"), user, max_tokens=3000))
    project = project_hint or data.get("project") or "general"
    title = data.get("title") or "Entrada sin título"
    e = Entry(id=make_id(date, project, title), date=date, project=project, title=title,
              summary=data.get("summary", ""), source=source, duration_s=duration_s, transcript=transcript,
              followups=[QA(q) for q in data.get("questions", [])[:max_questions]])
    for f in LIST_FIELDS:
        setattr(e, f, [str(x) for x in data.get(f, []) if str(x).strip()])
    return e


def integrate_answers(llm: LLM, cfg: Config, e: Entry) -> Entry:
    """Interview step 2: fold your answers back into the entry (keeps your wording)."""
    answered = [q for q in e.followups if q.answer.strip()]
    if not answered:
        return e
    current = {k: getattr(e, k) for k in ("title", "summary", *LIST_FIELDS)}
    user = prompt("integrate", entry=json.dumps(current, ensure_ascii=False, indent=2),
                  qa="\n".join(f"Q: {q.question}\nA: {q.answer}" for q in answered),
                  projects=_projects_block(cfg))
    data = parse_json(llm.complete(prompt("system_reporter"), user, max_tokens=3000))
    e.title = data.get("title") or e.title
    e.summary = data.get("summary") or e.summary
    for f in LIST_FIELDS:
        if f in data:
            setattr(e, f, [str(x) for x in data[f] if str(x).strip()])
    return e
