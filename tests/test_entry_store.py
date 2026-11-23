from habilog.entry import QA, Entry, make_id, slugify
from habilog.store import Journal


def sample(**kw):
    base = dict(id="2026-11-22-streamcut-x", date="2026-11-22", project="streamcut", title="X", summary="S")
    base.update(kw)
    return Entry(**base)


def test_slugify_accents_and_symbols():
    assert slugify("Cómo recorté 3× el render!") == "como-recorte-3-el-render"
    assert make_id("2026-11-22", "streamcut", "Clips sin silencios") == "2026-11-22-streamcut-clips-sin-silencios"


def test_roundtrip_and_open_questions():
    e = sample(followups=[QA("¿por qué?"), QA("¿cuánto?", "3 min")], tech=["ffmpeg"])
    e2 = Entry.from_dict(e.to_dict())
    assert e2 == e
    assert [q.question for q in e2.open_questions()] == ["¿por qué?"]


def test_markdown_has_sections_and_pending_hint():
    md = sample(did=["algo"], followups=[QA("¿por qué?")]).to_markdown()
    assert "## Qué hice" in md and "habilog ask 2026-11-22-streamcut-x" in md
    assert "## Problemas" not in md  # empty sections are skipped


def test_journal_save_get_unique(tmp_path):
    j = Journal(str(tmp_path))
    j.init()
    e = sample()
    j.save(e)
    assert (tmp_path / "entries" / "2026" / "11" / "2026-11-22-streamcut-x.md").exists()
    assert j.get("last").id == e.id and j.get("2026-11-22-stream").id == e.id
    assert j.unique_id(e.id) == e.id + "-2"
