# Roadmap

## v0.1 — the reporter works (this version)
- [x] `add`: video/audio → transcript → structured entry + follow-up questions
- [x] `ask`: answer by typing or with a voice note; answers folded into the entry
- [x] `post` (LinkedIn, 4 styles, en/es), `cv` (bullets + STAR stories), `digest`
- [x] confidential projects + private terms check
- [ ] first real week of use: tune prompts with real recordings (biggest lever on quality)

## v0.2 — less friction
- [ ] `habilog watch <folder>`: auto-ingest new recordings (phone sync folder, OBS output)
- [ ] Telegram bot: send a voice note from the phone → entry + questions back in the chat
- [ ] `habilog edit` / regenerate a section; keep draft history and which drafts were published
- [ ] Per-entry "public / private" switch

## v0.3 — vision (the detection models)
- [ ] Best thumbnail: face detection (OpenCV) + sharpness + eyes open → `thumbnail.jpg`
- [ ] Screen vs camera detection: when you show code, grab a clean screenshot for the post
- [ ] Optional: your own YOLO model to recognize hardware you show (Raspberry Pi, sensors…) and tag entries
- [ ] Short vertical clip of the best moment, reusing **streamcut** (subtitles, layouts)

## v0.4 — memory across entries
- [ ] Project timelines ("how did streamcut evolve?") and monthly retrospectives
- [ ] Ask the journal questions (`habilog search "por qué elegí ffmpeg"`)
- [ ] Portfolio page generator (static site from public entries, could live in imalanbrito.github.io)

## Later
- MCP server so any agent can read/write the journal
- Web UI
- Other outputs: X/Bluesky threads, blog posts, newsletter, English/Spanish side by side
