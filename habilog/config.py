"""Journal configuration (`habilog.json` at the journal root)."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field

CONFIG_NAME = "habilog.json"


@dataclass
class Project:
    description: str = ""
    # confidential projects are logged but never turned into public drafts unless you say so
    confidential: bool = False
    # words that must never appear in a public draft (client names, internal metrics, datasets...)
    private_terms: list[str] = field(default_factory=list)


@dataclass
class Config:
    name: str = ""
    headline: str = ""                      # e.g. "Software engineer · AI & Python"
    post_language: str = "en"               # default language for public drafts
    transcript_language: str | None = "es"  # None = auto-detect
    llm_model: str = "claude-sonnet-5-5"
    whisper_model: str = "small"
    tone: str = "honest, specific, no buzzwords, no hashtag spam, first person"
    tone_examples: list[str] = field(default_factory=list)  # paste posts/texts you like that sound like you
    projects: dict[str, Project] = field(default_factory=dict)

    @staticmethod
    def load(root: str) -> "Config":
        path = os.path.join(root, CONFIG_NAME)
        if not os.path.exists(path):
            return Config()
        raw = json.load(open(path, encoding="utf-8"))
        projects = {k: Project(**v) for k, v in raw.pop("projects", {}).items()}
        return Config(**raw, projects=projects)

    def save(self, root: str) -> str:
        path = os.path.join(root, CONFIG_NAME)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2)
        return path

    def private_terms(self) -> list[str]:
        return sorted({t for p in self.projects.values() for t in p.private_terms if t})

    def is_confidential(self, project: str) -> bool:
        p = self.projects.get(project)
        return bool(p and p.confidential)
