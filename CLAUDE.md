# CLAUDE.md — habilog

Guía para Claude (Claude Code / VS Code) al trabajar en este repo. Léela completa antes de cambiar código.

## Qué es habilog

Un **reportero personal**. El autor (Alan) graba videos o notas de voz hablando de lo que construye;
habilog los transcribe, archiva una **entrada de bitácora** estructurada, le hace **preguntas de
seguimiento** como haría un buen reportero, y genera borradores: **posts de LinkedIn**, **viñetas de CV +
historias STAR para entrevistas** y **resúmenes de progreso**.

Por qué existe: el autor está buscando empleo, construye mucho (streamcut, visión por computadora con
YOLO, proyectos con Raspberry Pi…) pero odia LinkedIn y no quiere "venderse". habilog convierte hablar de
sus proyectos —lo que sí disfruta— en documentación y posts que suenan a él.

Nombre: *habitaculum* (donde vivía la brújula y la bitácora en un barco) + *log*. Ver `docs/NAME.md`.

## Estado

- **v0.1** funcional: `init`, `project`, `add`, `ask`, `post`, `cv`, `digest`, `list`, `show`.
- 11 tests (`pytest -q`) sin red ni media. Transcripción probada con un audio real.
- Aún no se ha probado con la API real a gran escala: **ajustar prompts con grabaciones reales** es lo que
  más mejora la calidad (ver `docs/ROADMAP.md`).

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
cp .env.example .env            # ANTHROPIC_API_KEY
habilog --journal /tmp/hj init  # usa una bitácora temporal para probar, no la real del autor
```

Requisitos de sistema: ffmpeg/ffprobe. Whisper corre local en CPU (modelo `small`, int8).

## Arquitectura (resumen; detalle en `docs/ARCHITECTURE.md`)

`media` (ffmpeg → wav 16 kHz) → `transcribe` (faster-whisper por bloques de 15 min) → `reporter.file_entry`
(LLM → JSON → `Entry` + preguntas) → `reporter.integrate_answers` → `store.Journal` (JSON = fuente de
verdad, `.md` se regenera) → `generate` (post, CV, digest, `privacy_issues`).

- El LLM está detrás de **un solo método**: `LLM.complete(system, user) -> str`. Backend por defecto:
  Anthropic (`AnthropicLLM`). En tests: `FakeLLM`. Nunca llames al SDK fuera de `llm.py`.
- Los **prompts son archivos** en `habilog/prompts/*.md` con `{placeholders}` (`llm.prompt(nombre, **vals)`).
  Cambia la conducta del reportero editando prompts, no código.
- La **bitácora vive fuera del repo** (`~/habilog-journal` o `$HABILOG_HOME`), en archivos planos.

## Reglas (NO romper)

1. **Cero hechos inventados.** Ni métricas, ni resultados, ni tecnologías que el autor no dijo. Si falta
   algo, el reportero **pregunta**. Esta regla vive en `prompts/system_reporter.md` y `system_writer.md`.
2. **La voz del autor.** Reusar sus palabras; nada de "excited to announce", "game-changer", "leverage",
   muros de emojis ni más de 3 hashtags.
3. **Privacidad primero.** Proyectos `confidential` se registran pero **nunca** generan borradores
   públicos. Los borradores se revisan contra `private_terms` y `sensitive`. Ejemplo real: ProyectoLarvas
   es propiedad de la universidad → confidencial por defecto.
4. **Nada se publica automáticamente.** habilog produce borradores; el autor copia y publica.
5. **Tests sin red ni media**: usa `FakeLLM` y fixtures pequeños. Agrega tests para cada función pura.
6. Nunca subir al repo: media, la bitácora personal, `.env`, modelos (ver `.gitignore`).

## Convenciones

- Python ≥ 3.10, funciones pequeñas; dataclasses para datos.
- Código, comentarios y commits **en inglés**; mensajes de la CLI y nombres de secciones de la bitácora
  **en español** (el autor habla español); los posts por defecto en **inglés** (`post_language`).
- Dependencias mínimas: numpy, faster-whisper, anthropic. Nada de frameworks pesados en v0.x.

## Relación con streamcut

`../streamcut` (mismo autor) ya resuelve transcripción de streams, clips verticales con subtítulos y
detección de cara. habilog reutiliza su forma de transcribir; en v0.3 usará streamcut para generar un
clip vertical del mejor momento de cada grabación. No dupliques lógica de video aquí: impórtala o
llámala.

## Siguientes pasos sugeridos

1. Probar con 3–5 grabaciones reales del autor y ajustar `prompts/extract.md` y `prompts/linkedin.md`.
2. `habilog watch <carpeta>` y un bot de Telegram para notas de voz (v0.2).
3. Miniatura con detección de cara y captura de pantalla cuando muestra código (v0.3).
4. Página de portafolio generada desde entradas públicas (v0.4).
