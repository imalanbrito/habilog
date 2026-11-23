import json

import pytest

from conftest import EXTRACT_ANSWER
from habilog.entry import QA
from habilog.generate import linkedin_post, privacy_issues
from habilog.llm import FakeLLM, parse_json
from habilog.reporter import file_entry, integrate_answers


def test_parse_json_tolerates_fences_and_prose():
    assert parse_json('blah ```json\n{"a": 1}\n``` blah') == {"a": 1}
    assert parse_json('Sure! [1, 2] trailing') == [1, 2]
    with pytest.raises(ValueError):
        parse_json("no json here")


def test_file_entry_builds_entry_and_questions(cfg):
    llm = FakeLLM(EXTRACT_ANSWER)
    e = file_entry(llm, cfg, "[00:00] hola", date="2026-11-22")
    assert e.project == "streamcut" and e.id.startswith("2026-11-22-streamcut-clips-sin-silencios")
    assert len(e.followups) == 2 and e.tech == ["ffmpeg", "Python"]
    system, user = llm.calls[0]
    assert "reporter" in system and "[CONFIDENTIAL]" in user and "[00:00] hola" in user


def test_project_hint_wins(cfg):
    e = file_entry(FakeLLM(EXTRACT_ANSWER), cfg, "t", date="2026-11-22", project_hint="habilog")
    assert e.project == "habilog"


def test_integrate_answers_updates_fields(cfg):
    e = file_entry(FakeLLM(EXTRACT_ANSWER), cfg, "t", date="2026-11-22")
    e.followups[0].answer = "12 minutos, ahora 3"
    updated = json.loads(EXTRACT_ANSWER.split("```json\n")[1].split("\n```")[0])
    updated["results"] = ["render de 12 a 3 min"]
    llm = FakeLLM(json.dumps(updated))
    e = integrate_answers(llm, cfg, e)
    assert e.results == ["render de 12 a 3 min"]
    assert "12 minutos, ahora 3" in llm.calls[0][1]


def test_integrate_skips_without_answers(cfg):
    e = file_entry(FakeLLM(EXTRACT_ANSWER), cfg, "t", date="2026-11-22")
    llm = FakeLLM()
    assert integrate_answers(llm, cfg, e) is e and llm.calls == []


def test_confidential_project_blocks_post(cfg):
    e = file_entry(FakeLLM(EXTRACT_ANSWER), cfg, "t", date="2026-11-22", project_hint="larvas")
    with pytest.raises(SystemExit):
        linkedin_post(FakeLLM("post"), cfg, e)


def test_privacy_issues(cfg):
    e = file_entry(FakeLLM(EXTRACT_ANSWER), cfg, "t", date="2026-11-22")
    e.sensitive = ["cliente Acme"]
    text = "Trabajando con datos de upaep-lab-7 y el Cliente Acme."
    assert privacy_issues(text, cfg, e) == ["UPAEP-Lab-7", "cliente Acme"]
