"""Thin LLM layer. Everything else talks to `LLM.complete(system, user) -> str`.

Default backend is the Anthropic API (needs ANTHROPIC_API_KEY). Tests use `FakeLLM`.
Swapping providers (OpenAI, a local model...) means writing another class with `complete`.
"""
from __future__ import annotations

import json
import os
import re
from importlib import resources


class LLM:
    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:  # pragma: no cover
        raise NotImplementedError


class AnthropicLLM(LLM):
    def __init__(self, model: str):
        import anthropic

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("Falta ANTHROPIC_API_KEY (ponla en tu entorno o en un archivo .env).")
        self.client = anthropic.Anthropic()
        self.model = model

    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:
        r = self.client.messages.create(model=self.model, max_tokens=max_tokens, system=system,
                                        messages=[{"role": "user", "content": user}])
        return "".join(getattr(b, "text", "") for b in r.content)


class FakeLLM(LLM):
    """Returns canned answers in order; records the prompts it received."""

    def __init__(self, *answers: str):
        self.answers = list(answers)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:
        self.calls.append((system, user))
        return self.answers.pop(0) if self.answers else ""


def prompt(_name: str, **values) -> str:
    """Load habilog/prompts/<name>.md and fill {placeholders} (other braces are left alone)."""
    text = resources.files("habilog").joinpath("prompts", f"{_name}.md").read_text(encoding="utf-8")
    for k, v in values.items():
        text = text.replace("{" + k + "}", str(v))
    return text


def parse_json(text: str):
    """Extract the first JSON object/array from a model answer (tolerates ```json fences and prose)."""
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1)
    start = min([i for i in (text.find("{"), text.find("[")) if i >= 0], default=-1)
    if start < 0:
        raise ValueError("no JSON found in model answer")
    return json.JSONDecoder().raw_decode(text[start:])[0]


def load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader (KEY=VALUE lines) so we don't need python-dotenv."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
