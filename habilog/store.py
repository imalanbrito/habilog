"""The journal on disk.

    <root>/
      habilog.json                 configuration
      entries/YYYY/MM/<id>.md      human-readable entry
      entries/YYYY/MM/<id>.json    machine-readable entry (source of truth)
      drafts/<id>/linkedin-en.md   generated drafts
      media/<id>/                  audio + raw transcript (git-ignored by default)
"""
from __future__ import annotations

import glob
import json
import os

from .entry import Entry


class Journal:
    def __init__(self, root: str):
        self.root = os.path.abspath(os.path.expanduser(root))

    # ---- paths -----------------------------------------------------------------------------
    def entry_dir(self, e: Entry) -> str:
        y, m = e.date[:4], e.date[5:7]
        return os.path.join(self.root, "entries", y, m)

    def drafts_dir(self, entry_id: str) -> str:
        return os.path.join(self.root, "drafts", entry_id)

    def media_dir(self, entry_id: str) -> str:
        return os.path.join(self.root, "media", entry_id)

    # ---- io --------------------------------------------------------------------------------
    def init(self) -> None:
        for d in ("entries", "drafts", "media"):
            os.makedirs(os.path.join(self.root, d), exist_ok=True)
        gi = os.path.join(self.root, ".gitignore")
        if not os.path.exists(gi):
            open(gi, "w").write("media/\n*.wav\n*.mp4\n*.mov\n*.m4a\n*.ogg\n")

    def save(self, e: Entry) -> str:
        d = self.entry_dir(e)
        os.makedirs(d, exist_ok=True)
        base = os.path.join(d, e.id)
        open(base + ".json", "w", encoding="utf-8").write(e.to_json())
        open(base + ".md", "w", encoding="utf-8").write(e.to_markdown())
        return base + ".md"

    def entries(self) -> list[Entry]:
        files = glob.glob(os.path.join(self.root, "entries", "*", "*", "*.json"))
        out = [Entry.from_dict(json.load(open(f, encoding="utf-8"))) for f in files]
        return sorted(out, key=lambda e: (e.date, e.id))

    def get(self, entry_id: str) -> Entry:
        """Exact id, unique prefix, or 'last'."""
        es = self.entries()
        if not es:
            raise SystemExit("La bitácora está vacía. Usa `habilog add <video>` primero.")
        if entry_id in ("last", "ultima", "última"):
            return es[-1]
        hits = [e for e in es if e.id == entry_id] or [e for e in es if e.id.startswith(entry_id)]
        if len(hits) != 1:
            raise SystemExit(f"No encontré una entrada única para '{entry_id}' ({len(hits)} coincidencias).")
        return hits[0]

    def unique_id(self, wanted: str) -> str:
        ids = {e.id for e in self.entries()}
        if wanted not in ids:
            return wanted
        n = 2
        while f"{wanted}-{n}" in ids:
            n += 1
        return f"{wanted}-{n}"

    def save_draft(self, entry_id: str, name: str, text: str) -> str:
        d = self.drafts_dir(entry_id)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, name)
        open(path, "w", encoding="utf-8").write(text.strip() + "\n")
        return path
