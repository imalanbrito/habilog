"""Command line: `habilog <command>` (run `habilog -h`).

    habilog init                         create the journal + habilog.json
    habilog add video.mp4 [-p proyecto]  transcribe, file an entry, show the reporter's questions
    habilog ask last                     answer the questions (typing, or --voice answer.m4a)
    habilog post last [--lang en]        LinkedIn draft
    habilog cv | habilog digest          CV bullets + interview stories / weekly digest
    habilog list | habilog show last
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import tempfile

from .config import Config, Project
from .entry import QA
from .llm import AnthropicLLM, load_dotenv
from .store import Journal

DEFAULT_JOURNAL = os.environ.get("HABILOG_HOME", "~/habilog-journal")


def _llm(cfg: Config):
    return AnthropicLLM(cfg.llm_model)


def _file_date(path: str) -> str:
    return dt.date.fromtimestamp(os.path.getmtime(path)).isoformat()


def _transcribe(path: str, cfg: Config, workdir: str, track: int | None):
    from .transcribe import timestamped, transcribe

    print(f"· Transcribiendo {os.path.basename(path)} (whisper {cfg.whisper_model})…")
    t = transcribe(path, workdir, model=cfg.whisper_model, language=cfg.transcript_language, track=track)
    return t, timestamped(t["segments"])


def cmd_init(j: Journal, a) -> None:
    j.init()
    cfg = Config.load(j.root)
    if a.name:
        cfg.name = a.name
    if a.headline:
        cfg.headline = a.headline
    print("Bitácora lista en", j.root, "· config:", cfg.save(j.root))
    print("Tip: registra tus proyectos con `habilog project <nombre> -d \"descripción\" [--confidential]`.")


def cmd_project(j: Journal, a) -> None:
    cfg = Config.load(j.root)
    p = cfg.projects.get(a.name, Project())
    if a.description:
        p.description = a.description
    if a.confidential is not None:
        p.confidential = a.confidential
    if a.private:
        p.private_terms = sorted(set(p.private_terms) | set(a.private))
    cfg.projects[a.name] = p
    cfg.save(j.root)
    print(f"Proyecto '{a.name}':", p)


def cmd_add(j: Journal, a) -> None:
    from .media import duration
    from .reporter import file_entry

    j.init()
    cfg = Config.load(j.root)
    src = os.path.abspath(a.media)
    with tempfile.TemporaryDirectory() as tmp:
        t, text = _transcribe(src, cfg, tmp, a.track)
    print("· El reportero está leyendo tu historia…")
    e = file_entry(_llm(cfg), cfg, text, date=a.date or _file_date(src), project_hint=a.project or "",
                   source=src, duration_s=duration(src))
    e.id = j.unique_id(e.id)
    path = j.save(e)
    print(f"\n✔ {e.title}\n  {path}\n")
    if e.sensitive:
        print("⚠ Revisa antes de publicar:", *[f"  - {s}" for s in e.sensitive], sep="\n")
    if e.followups:
        print("El reportero tiene preguntas (responde con `habilog ask last`):")
        for q in e.followups:
            print("  ?", q.question)


def cmd_ask(j: Journal, a) -> None:
    from .reporter import integrate_answers

    cfg = Config.load(j.root)
    e = j.get(a.entry)
    if a.voice:
        with tempfile.TemporaryDirectory() as tmp:
            t, _ = _transcribe(os.path.abspath(a.voice), cfg, tmp, None)
        e.followups.append(QA("Respuesta en audio a las preguntas del reportero", t["text"]))
    else:
        pending = e.open_questions()
        if not pending:
            print("No hay preguntas pendientes.")
            return
        print(f"{e.title}\n(Enter para saltar una pregunta)\n")
        for q in pending:
            q.answer = input(f"? {q.question}\n> ").strip()
    e = integrate_answers(_llm(cfg), cfg, e)
    print("✔ Entrada actualizada:", j.save(e))


def cmd_post(j: Journal, a) -> None:
    from .generate import linkedin_post, privacy_issues

    cfg = Config.load(j.root)
    e = j.get(a.entry)
    if e.open_questions() and not a.force:
        print("Aún hay preguntas sin responder; el post sale mejor si las contestas (`habilog ask`). "
              "Usa --force para generarlo igual.")
        return
    lang = a.lang or cfg.post_language
    text = linkedin_post(_llm(cfg), cfg, e, lang=lang, style=a.style)
    path = j.save_draft(e.id, f"linkedin-{lang}-{a.style}.md", text)
    print(text, "\n\n✔ Borrador:", path)
    issues = privacy_issues(text, cfg, e)
    if issues:
        print("⚠ Ojo, el borrador menciona términos privados:", ", ".join(issues))


def _since(entries, days: int | None, project: str | None):
    if project:
        entries = [e for e in entries if e.project == project]
    if days:
        cut = (dt.date.today() - dt.timedelta(days=days)).isoformat()
        entries = [e for e in entries if e.date >= cut]
    if not entries:
        raise SystemExit("No hay entradas en ese rango.")
    return entries


def cmd_cv(j: Journal, a) -> None:
    from .generate import cv_bullets

    cfg = Config.load(j.root)
    text = cv_bullets(_llm(cfg), cfg, _since(j.entries(), a.days, a.project), lang=a.lang)
    print(text, "\n\n✔", j.save_draft("_cv", f"cv-{a.lang or cfg.post_language}.md", text))


def cmd_digest(j: Journal, a) -> None:
    from .generate import digest

    cfg = Config.load(j.root)
    text = digest(_llm(cfg), cfg, _since(j.entries(), a.days, a.project), lang=a.lang)
    print(text, "\n\n✔", j.save_draft("_digest", f"digest-{dt.date.today().isoformat()}.md", text))


def cmd_list(j: Journal, a) -> None:
    if not j.entries():
        print("La bitácora está vacía. Usa `habilog add <video>` para tu primera entrada.")
    for e in j.entries():
        pend = len(e.open_questions())
        print(f"{e.date}  {e.project:<14} {e.title}" + (f"  [{pend} ?]" if pend else "") + f"\n            {e.id}")


def cmd_show(j: Journal, a) -> None:
    print(j.get(a.entry).to_markdown())


def main(argv=None):
    load_dotenv()
    p = argparse.ArgumentParser(prog="habilog", description="Tu reportero personal: video → bitácora → posts.")
    p.add_argument("--journal", default=DEFAULT_JOURNAL, help=f"carpeta de la bitácora (default {DEFAULT_JOURNAL}, o $HABILOG_HOME)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="crear la bitácora")
    s.add_argument("--name")
    s.add_argument("--headline")
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("project", help="registrar/editar un proyecto")
    s.add_argument("name")
    s.add_argument("-d", "--description")
    s.add_argument("--confidential", action=argparse.BooleanOptionalAction, default=None)
    s.add_argument("--private", nargs="*", help="términos que nunca deben salir en un post")
    s.set_defaults(fn=cmd_project)

    s = sub.add_parser("add", help="agregar un video/audio a la bitácora")
    s.add_argument("media")
    s.add_argument("-p", "--project")
    s.add_argument("--date", help="YYYY-MM-DD (default: fecha del archivo)")
    s.add_argument("--track", type=int, help="pista de audio (p. ej. 3 = solo mic en OBS)")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("ask", help="responder las preguntas del reportero")
    s.add_argument("entry", nargs="?", default="last")
    s.add_argument("--voice", help="responde con un audio en vez de escribir")
    s.set_defaults(fn=cmd_ask)

    s = sub.add_parser("post", help="borrador de post de LinkedIn")
    s.add_argument("entry", nargs="?", default="last")
    s.add_argument("--lang", help="en / es (default: post_language de la config)")
    s.add_argument("--style", default="story", help="story | lesson | update | behind")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_post)

    for name, fn, help_ in (("cv", cmd_cv, "viñetas de CV + historias STAR"), ("digest", cmd_digest, "resumen de progreso")):
        s = sub.add_parser(name, help=help_)
        s.add_argument("--days", type=int, default=None if name == "cv" else 7)
        s.add_argument("--project")
        s.add_argument("--lang")
        s.set_defaults(fn=fn)

    sub.add_parser("list", help="listar entradas").set_defaults(fn=cmd_list)
    s = sub.add_parser("show", help="ver una entrada")
    s.add_argument("entry", nargs="?", default="last")
    s.set_defaults(fn=cmd_show)

    a = p.parse_args(argv)
    a.fn(Journal(a.journal), a)


if __name__ == "__main__":
    main()
