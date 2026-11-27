# DEVELOPMENT_LOG.md — completed work, known issues, decisions

Newest first.

## 2026-11-27 — M0: baseline and documentation

**Done**
- Created repo at `Documents\estelar-pt`. Committed the working game (`index.html`,
  ~1,330 lines, unchanged; SHA-256 `e7b9009c…c5d5`) as the recoverable baseline, tagged
  `v1.0-baseline`.
- Added CLAUDE.md, GAME_DESIGN.md, LEARNING_DESIGN.md, ROADMAP.md, this log.
- Added `tests/smoke_test.py` (Playwright, offline): page loads without JS errors, menu
  shows, all 8 levels start, 3,440 generated questions checked. **Result: PASS.**

**Architecture found**
- Single self-contained HTML file; vanilla JS in one block scope; canvas 2D rendering;
  WebAudio synth; Web Speech TTS; Gamepad API; localStorage save `estelar_pt_v1` (`v:1`).
- No build, no dependencies except Google Fonts (with system-font fallback).
- Content already mostly data-driven (see LEARNING_DESIGN.md).

**Known issues (not fixed in M0)**
- Save loader replaces any save whose `v !== 1` with a fresh state → a version bump would
  wipe progress. Fix first in M1.
- Language vs aim/timeout errors are not separated (LEARNING_DESIGN.md E1–E2).
- No retention-by-day, modality or context tracking (E3–E6).
- Depth rows imply fixed distances for aqui/aí/lá (E7) — accepted for Mode 1, addressed in Mode 2.
- Content notes: "nada de" gloss (E8), formal *Afaste-se* (E9).
- Minor code debt: unused `shootHeld`, `fpsAcc/fpsN`, `#fps`; dead branch
  `(o.kind==='pod'&&false)`; `speechSynthesis&&…` in `endRun` would throw where the API
  is missing entirely.

**Decisions**
- Keep the single-file, no-build approach; split into plain `<script>` files only when
  content or a second mode needs it (M1 content file).
- Tests use Python Playwright (dev-only; the game itself needs nothing installed).
