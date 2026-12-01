# UP — the Atirador with the phone upright (plan)

Status: **approved 2026-12-01** (all recommended answers: menu-box stage, A Coluna, tap only, pause on a turn). **Done** (UP1, UP2, UP3 ✅). UP2 (toasts at the bottom upright; Tela cheia on the pause screen upright where the browser allows it). Comes after CS and before C1 (Estação).
Owner decision (2026-12-01): the Atirador must be playable with the phone upright; sideways-only is frustrating.
Landscape and desktop stay exactly as they are; Carga stays landscape-only.
Priorities: never lose progress (no save-format change), never mis-measure learning.

Mockup: https://claude.ai/artifact/D179LnGL2zhYfAVyAKcr8j: the portrait play screen, layout options A and B, at
iPhone 15 and SE sizes (moments: question, wrong answer, Ouvir, keyboard / controller, Carga upright).

---

## 1. What exists today (checked in the code)

- `js/game/util.js`: one fixed stage `W=1280, H=720`. Everything in play is in stage pixels: tile positions
  (`questions.js`: `xs=[330,640,950]` / `[250,505,775,1030]`, `y=340+(i%2)*26`), the ship's box (`render.js` `update`:
  x 40–1240, y 190–690), stars, the backdrop draw, ATIRAR and the HUD (CSS in stage pixels inside `#box`).
- `js/game/screens.js` `fit()`: landscape = the 1280×720 stage letterboxed; portrait = a **560-wide box as tall as
  the screen** (`PW`) for menus only. `updRotate()` shows "Gire o celular" for every run in portrait and pauses.
- Touch answers: `tileAt` / `tapShoot` (render.js) turn a tap on a word tile into a homing shot from the ship that
  answers through `answer(o,'shot')`; the tile's hit area is its plate (`o.rw`, `BASER.pod`) plus a finger margin.
  Taps reach the stage through `toStage` (`STG.x / y / s`), so they work at any stage size.
- Every Atirador question is a gap with 2–4 word tiles (words only, both courses); the order scenes (zones, colours,
  name tags) are no longer asked in the Atirador. Escrever (the write screen) is Carga only.
- Pause shifts `q.t0` by the paused time (`resumeGame`), so a pause never inflates a decision time.
- `manifest.webmanifest` says `"orientation": "landscape"` (Android's Home Screen app locks sideways; iOS ignores
  it); `toggleFS` locks landscape when going full screen (Android).
- The end-of-run summary, reward moment, Unidade completa, pause and Por quê? already have portrait CSS (menus), but
  no run has ever ended upright, so they were never checked at the end of an upright run.

## 2. Stage: recommended "the menu box" (560 wide × screen height)

In portrait, **play uses the same box as the portrait menus**: 560 stage pixels wide and as tall as the screen's
shape (`PH = 560 × height / width`, kept between 900 and 1300; outside that range the stage letterboxes as today).
iPhone 15 (390×844): 560×1212. iPhone SE (375×667): 560×996. In Safari with its bars: about 560×950.

Why this and not a fixed 720×1280 stage:
- Everything is about **29% bigger on the phone**: a word tile (72 stage px tall) is ~50 pt on an iPhone 15 (Apple's
  minimum touch target is 44 pt); at 720 wide it would be ~39 pt. The sentence (33 px) is ~23 pt instead of ~18 pt.
- No black bands: the screen is used top to bottom; the pause, summary and Unidade completa screens use the box they
  already use in portrait (no second portrait size to test).
- Cost: the height varies, so the layout is computed (anchored to the top and bottom, tiles in the middle), not fixed
  numbers. That is a small function (`portraitLayout()`), and it is what the tests check at each phone size.

Effects:
- **Rendering:** `W` / `H` become the current stage size (`let`, set by `fit()`): 1280×720 in landscape, 560×PH in
  portrait. The canvas backing store follows (same `K` cap: 1.5 high, 0.8 Leves). Stars are re-spread when the size
  changes. Nothing else in the draw code changes; objects keep their sprites and sizes.
- **Hit areas:** unchanged. Tiles keep `BASER.pod` and their `o.rw`; `tileAt` keeps its margins; `toStage` already
  maps any box. Only where the tiles sit changes. **`BASER` is not touched.**
- **Backdrop (`bakeBg`):** a portrait version baked once per quality (the nebula cropped to cover a tall frame, the
  far planet low on one side, the same dimming), kept beside the landscape one (key = orientation + quality), so
  turning the phone never re-bakes twice.
- **Performance and Leves:** fewer pixels than landscape. iPhone 15, high: 840×1818 = 1.5 M pixels (landscape today:
  1920×1080 = 2.1 M); Leves: 448×970 = 0.43 M (today 0.59 M). Same sprites, one more baked backdrop (~0.5 MB high,
  ~0.15 MB Leves). No per-frame work added.
- **Safe areas (iPhone status bar, notch, home bar):** `fit()` reads `env(safe-area-inset-top / bottom)` once (a
  probe element) and turns it into stage pixels; the top strip sits below the status bar (iPhone 15: ~68 stage px),
  the ship above the home bar (~49 stage px). Landscape keeps today's letterbox.

## 3. Layout (portrait play)

Top to bottom (iPhone 15 numbers, stage px; the mockup shows both options):
1. **Status bar band** (empty: space background).
2. **Top strip** (~60 px): ⏸ on the left; the score and combo small in the middle (`120 · x3`) with the question
   count (`3/10`); 🔊 and 🐢 on the right. Round buttons 60 px (~42 pt) with space between them. ⛶ is not shown
   upright (an iPhone can't go full screen from a page; the Home Screen app already is); it stays on the pause screen
   and in landscape.
3. **Question panel** full width (12 px margins): the sentence (wraps to 2–3 lines), the hint, the feedback, and
   inside it as today Pular ▸, Por quê?, Mostrar texto, the timer bar and "toque para continuar".
4. **Word tiles** in the middle band between the panel and the ship:
   - **Option A — Coluna (recommended):** one tile per row, all the same width (the widest word + padding, at least
     300 px), centred; gap 20 px (14 on a short screen). 4 tiles = 348 px tall. Easiest to read (look-alike words
     line up letter under letter, so the bright differing letters stand out), the biggest targets, never too wide
     whatever the word, and ↑ / ↓ is the obvious keyboard / controller order.
   - **Option B — Grade 2×2:** two columns (3 tiles = 2 + 1 centred). Closer to the landscape look and shorter
     thumb travel, but each tile is at most ~250 px wide (long words like *naquelas* / *doesn't* fit; a longer one
     would need a smaller font), and the look-alike letters no longer line up.
   - The band is placed **below the panel's real height**: when the panel grows (a wrong answer's feedback), the
     tiles glide down (they already ease to their target `ty`), never under the panel. Tested for overlap.
5. **The ship** at the bottom centre (above the home bar), drawn as today. A tapped tile gets a homing shot from it
   (as today); the ship tilts toward the tile.
6. **First-play hint** ("👆 Toque na palavra certa") just above the ship.
7. **Por quê?** opens the same box as today (`.portrait .exbox`, full width, scrolls inside). Got it closes it.

## 4. Movement: tap only (recommended)

- Upright, the ship **does not move**: no steering, no drag, **ATIRAR hidden**. You answer by tapping a word, which
  is how the owner already plays in landscape. A drag does nothing (no accidental moves).
- Nothing can block a shot (the shot homes in on the tapped tile only), so upright play has no aim misses at all; a
  tapped wrong word is a Portuguese answer, exactly as a tapped wrong word is today.
- **Keyboard / controller upright** (a portrait desktop window, or a controller paired with the phone): ↑ ↓ (also ←
  →, W / S, D-pad, stick) move a highlight ring between the tiles; Space / A fires at the highlighted tile (the same
  homing shot as a tap). Other keys as today (R / Y replay, V / Back slow, E / X Por quê?, Enter / B skip, Esc /
  Start pause).
- Landscape keeps everything as it is: drag steering, Seguir o dedo, ATIRAR, tap a word.

## 5. Turning the phone during a run

- **Atirador run:** the run **pauses** (pause screen, like locking the phone), the stage switches to the new
  orientation, the current question's tiles and the ship are re-placed for it, and a shot in flight is dropped (it
  answers nothing). Continuar goes on with the same question. The pause shifts `q.t0`, so the decision time doesn't
  include the turn. If the Por quê? box or the write screen was open, it stays open and re-flows.
- **Carga run:** turning upright shows "Gire o celular" with ◂ Voltar and pauses (as today).
- **Menus / trail:** as today (they already re-flow).
- The manifest's `orientation` becomes `any` and ⛶ no longer locks landscape (Android), so the Home Screen app can
  turn; iPhone is unaffected (it ignores both).

## 6. Other modes and screens

| What | Upright |
|---|---|
| Aprender, Praticar | as above: 3 tiles early, 4 when the form is well known; hints fade as today |
| **Ouvir** (audio) | same layout; the panel shows the listening line and Mostrar texto (button, T, LB); tiles show the words as today; the first-tap speech priming and the "voice never started" safety net are unchanged |
| **Chefe** (boss) | 4 tiles, no hints; the timer bar (if Tempo adaptativo is on) inside the panel as today |
| **Revisar**, Revisão de hoje | Atirador reviews play upright; a Carga review (due Carga words) is a Carga run, so it asks to turn the phone |
| **Prática livre** (campanha, níveis, escolher, pontos fracos) | all Atirador gap questions: upright works |
| **Escrever / write screen** | Carga only, so never upright in play (Carga asks to turn first); its portrait CSS stays |
| **Pause** | today's portrait pause screen; ⛶ Tela cheia stays there |
| **End-of-run summary, reward moment** (stars pop, +XP counts up, rank bar, firsts) | the same screens in the portrait box; checked to fit at iPhone 15 and SE sizes with nothing cut off |
| **Unidade completa** (P) | full screen in the portrait box; Continuar / tap / Enter as today |
| **English course** (`?lang=en`) | same engine (gap tiles, 2–4 options, Portuguese hints and Por quê?): upright works; interface text translated |
| Order scenes (zones, colours, name tags) | not asked in the Atirador (words only); kept for Estação, landscape only |

Carga: a Carga step card keeps "↻ Carga se joga com o celular deitado." upright; `updRotate`'s `need` becomes
**Carga runs only** (`G.q.type==='obj'`, i.e. the run's game is Carga).

## 7. Learning: nothing changes in what counts

- Same questions, same options, same hints, same memory rules, same stars. A tapped wrong word is a language
  mistake upright and sideways, as today. No aim misses can happen upright (nothing to block a shot).
- **Decision times stay comparable:** the decision time is measured from the moment the question can be answered
  (`q.t0`) to the answer. Upright the shot travels further (ship at the bottom, ~550 px instead of ~300), so the
  upright shot's speed is set to arrive in the same time a tapped shot takes sideways (~0.2 s). Pauses (including
  a turn of the phone) are excluded as today.
- No new data saved: the attempt log is unchanged (no orientation field), **no save-format change**.

## 8. Slices (each: its tests, DEVELOPMENT_LOG entry, commit + push to `main`, a note for the owner's iPhone)

- **UP1 — upright stage and layout for normal runs.** `fit()` play stage 560×PH in portrait, `W` / `H` per
  orientation, safe areas; `portraitLayout()` (tiles in option A or B, ship, hint); the portrait backdrop; tap only
  (no drag, ATIRAR hidden), keyboard / controller highlight; `updRotate` need = Carga runs only; turning mid-run
  pauses and re-places; manifest `any`, no landscape lock. New `tests/test_upright.py`: an Atirador run starts
  upright with no rotate prompt at iPhone 15 / SE / Pro Max portrait sizes; tiles inside the stage and the safe area,
  no tile over another, over the panel (also after a wrong answer's feedback) or over the ship; HUD buttons inside the
  screen and not overlapping; a tap on a tile answers (wrong → retry, right → resolved); keyboard / controller
  highlight shoots; a Carga run upright still shows Gire o celular; turning mid-run pauses and re-places and the
  decision time is unchanged; the backdrop is baked per orientation (Leves half size). Existing: `test_mobile.py`,
  `test_mobile_touch.py`, `test_tap_words.py`, `test_play_art.py`, `test_side.py` (their portrait "Gire" checks move
  to Carga runs).
- **UP2 — every step type and screen upright.** Ouvir, Chefe (4 tiles), Revisar / Revisão de hoje, Prática livre,
  English; the pause screen, Por quê? box, summary, reward moment and Unidade completa after an upright run, checked
  to fit with nothing cut off (iPhone 15, SE). Fix whatever doesn't fit. Tests added to `test_upright.py` (split into
  `test_upright_more.py` if it passes ~30 s).
- **UP3 — polish and docs.** First-play hint and help text for upright; CLAUDE.md hard constraint 5 ("phones play the
  Atirador upright or sideways; Carga sideways"), GAME_DESIGN, README if it mentions turning the phone; full suite
  once; ROADMAP marks UP done.

Done when: an Atirador unit plays start to finish upright on the iPhone (tap to answer, every step type), landscape
and desktop unchanged, keyboard and controller work, Carga still asks to turn the phone, the full suite passes before
the final push, ROADMAP marks UP ✅.

## 9. Owner decisions needed (recommended first)

1. Stage: **the menu box, 560 wide × screen height** (recommended) / a fixed 720×1280 stage with black bands.
2. Tiles: **A, Coluna** (recommended) / B, Grade 2×2.
3. Movement upright: **tap only, ship fixed, no ATIRAR** (recommended) / keep drag steering upright too.
4. Turning mid-run: **pause, then Continuar** (recommended) / switch at once without pausing.
