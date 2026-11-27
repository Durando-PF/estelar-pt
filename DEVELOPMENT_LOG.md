# DEVELOPMENT_LOG.md — completed work, known issues, decisions

Newest first.

## 2026-11-27 — Direction: trail of minigames

**Decision:** restructure around a Duolingo-style trail (units → steps, stars, XP, rank, ship unlocks),
each step a minigame session. Build the trail first with the shooter as the only step type (A), then
make the shooter more engaging (B: combat breaks, boss fights, hangar), then add one minigame per
milestone (C Navigation, D Comms, E Cargo, F Battle replay). Smart review scheduling and couch co-op later.
**Why:** fastest route to a feeling of progress; variety and grammar coverage come from minigames,
added one polished slice at a time rather than several shallow ones at once.
**Replaced:** the old M2 (learning engine) / M3 (shell) / M4 (navigation) plan; its parts are folded into A–D and Later.
**Combat rule:** never while a sentence is on screen (ADHD: one thing at a time).
**Voice:** recorded voice options discussed (Microsoft neural via a free Azure account; Piper offline;
a real speaker); on hold by owner's choice. ~1,180 distinct lines, ~26,000 characters.

## 2026-11-27 — Mobile fixes from a real older phone

Feedback: "hard to move around, and you can't see the instructions at the top when you turn
your phone sideways". Not reproducible in emulation; hardened against the likely causes:
- Size the stage from the smallest reliable visible area (layout viewport, unzoomed visual
  viewport); block pinch/double-tap zoom in the game (iOS ignores user-scalable=no); undo stray
  scrolling after rotation; re-fit twice after orientation changes.
- ⏸ 🔊 ⛶ moved to the right edge (they covered the LÁ/AÍ/AQUI labels).
- Slow devices: if 90 frames average > 28 ms during play, switch once to light graphics (toast).
- Steering: finger marker; drag sensitivity 1.4 → 1.6; first-play hint "Arraste em qualquer lugar
  para mover"; new setting Controle por toque → "Seguir o dedo" (ship flies to just above the finger).
- New setting `touch` added with a default; no save-version change needed (settings merge defaults).

**Open:** confirm on the friend's phone (model, browser, opened from a chat app's built-in browser?).

## 2026-11-27 — M1.5: mobile

**Done**
- Fixed phone scaling: the stage was a 1280px absolute element, so phone browsers zoomed the
  page out (black screen in portrait, cropped in landscape). `#box` is now `position:fixed`
  and `fit()` uses the visual viewport.
- Portrait: menus use a narrow 560px-wide stage and re-flow (one column, stacked settings,
  scrollable tables). Starting or continuing play in portrait shows "Gire o celular" and pauses.
- Touch controls (shown only on touch screens): drag anywhere to steer (relative, 1.4x, capped
  speed so the bump/aim heuristic still sees a real path), ATIRAR button (a single tap always
  fires once), ⏸ / 🔊 / ⛶ buttons, tap-to-continue, Pular after a miss. Bigger menu targets.
- Add to Home Screen: `manifest.webmanifest` (fullscreen, landscape), icons, iOS meta tags.
  Android: ⛶ requests full screen and locks landscape. iPhone: ⛶ hidden (unsupported); the menu
  explains Share → Add to Home Screen.
- Voice help text for iPhone and Android when no Portuguese voice is installed.
- `tests/test_mobile.py`; ALL PASS. Desktop: no touch controls, keyboard hints as before.

**Known limitations**
- On iPhone, a game added to the Home Screen keeps its own progress, separate from Safari.
- Tested in Chromium phone emulation; real-device checks (Safari speech, notch) still to do.

## 2026-11-27 — Published on GitHub Pages

- Repo `Durando-PF/estelar-pt` (public), Pages from `main` / root.
- Live at https://patrickcharlesflynn.com/estelar-pt/ (inherits the custom domain of the
  user site `Durando-PF.github.io`). Website Game tab: https://patrickcharlesflynn.com/game.html
- Progress saved while playing from the local file stays with the local copy; the hosted
  game starts fresh. (Export/import of progress is a candidate small feature.)

## 2026-11-27 — M1: foundation (save v2, attempt log, error separation, content file)

**Done**
- **Content out of code.** 19 content tables (nouns, frames, sentences, instruction templates,
  English explanation texts) moved verbatim to `content/shooter-pt.js`. Verified identical to
  the v1.0 tables with a deep-equality check.
- **Save v2** in `js/save.js`. v1 saves migrate losslessly; the original is kept as
  `estelar_pt_v1_backup_v1_<time>`. Unreadable or newer-version saves are backed up and the
  player is told, instead of being silently wiped. Same storage key as before.
- **Attempt log** (`S.log`, last 3,000 events): time, mode, form, item key, question type,
  modality (text/audio/both), result (ok/language/action/aim/timeout/skip), response time, chosen word.
  Counters in `S.events`.
- **Error separation.** Blocked shots and accidental bumps are `aim` ("desvio"): no points lost,
  question stays open, mastery untouched. Timeouts no longer lower mastery. Wrong action
  (shooting instead of collecting) still counts. Help screen and dashboard mention this.
- **Tests:** `run_all.py` + content, save-migration and error tests. ALL PASS.
  Dashboard numbers verified identical to v1.0 for the same old save.

**Behaviour changes (intended)**
- Bumps/blocked shots no longer cost points or count as mistakes.
- Timeouts still show the answer and reset the combo, but don't lower the form's memory box.

**Known limitations**
- The aim heuristic forgives a deliberate wrong shot when the target is directly behind it,
  and counts the first object hit when flying straight through a row.
- Response time still includes flying time (E5 → M2).
- Log is in localStorage; at 3,000 entries the save is roughly 300–400 KB (limit ≈ 5 MB).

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
