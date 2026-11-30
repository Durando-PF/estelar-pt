# Estelar: Português

A browser space game for learning Brazilian Portuguese. Open `index.html` in Chrome or
Edge (best Brazilian voices) — nothing to install.

Two courses in one game: **English → Português** (the original) and **Português → English** (Estelar: English,
for Brazilians learning English). A new player picks one on first launch; switch any time in Configurações → Curso
(each course keeps its own progress). Design of the English course: [LEARNING_DESIGN_EN.md](LEARNING_DESIGN_EN.md).

Docs: [CLAUDE.md](CLAUDE.md) (rules for development) · [GAME_DESIGN.md](GAME_DESIGN.md) ·
[LEARNING_DESIGN.md](LEARNING_DESIGN.md) · [ROADMAP.md](ROADMAP.md) ·
[DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md)

Test (optional): `pip install playwright && python -m playwright install chromium`, then
`python tests/run_all.py`.

Keep the `content/`, `css/`, `js/`, `art/` and `voice/` folders next to `index.html`.
