# CS — Carga becomes an Atirador side game (plan)

Status: **done 2026-12-01** (CS1 `0753acd`, CS2 `8ecdb6d`, CS3 `031b7dc`, CS4 docs). Approved by the owner 2026-12-01: option A, all recommended answers.
Owner decisions this plan follows (hub chat, 2026-12-01):
1. Carga keeps its gameplay exactly: steering, ATIRAR, fly into the ordered object while wrong bubbles block the
   path, then write. No tap-to-answer for Carga (getting round the wrong bubbles is part of the skill).
2. Carga stops being a hub place and becomes a mini-game inside the Atirador.
3. Its units sit **beside** the Atirador trail as optional side stations (like Duolingo's side games), next to the
   grammar unit they go with. They are not steps on the trail. They block nothing (nothing is locked anyway), still
   give stars, and Jogar may suggest them now and then.
4. Carga may stay landscape-only while the Atirador gets upright play.

Priorities: never lose progress (all Carga stars and memory carry over), never mis-measure learning.
Out of scope: new Carga art (a separate brief later) and any change to how Carga plays.

Mockup to pick from: see "Mockup" below (link in the owner summary).

---

## 1. What exists today (checked in the code)

- `content/trail.js` / `trail-en.js`: one `UNITS` list. Cargo units have `game:'objects'`; pt: `u0` (Carga perdida),
  `c2` (after u2), `c3` (after u4); en: `en-c1`, `en-c2`, `en-c3` (all listed before `en-u1`; their sector puts them
  beside en-u1, en-u2, en-u3).
- `js/game/trail.js`: `gameUnits(game)` filters by game; `lastUnit`, `nextStep`, `recommend` take an optional game;
  `stepPool` uses each unit's **position in `UNITS`** ("earlier cargo units", boss pool), so that order must not change.
- `js/game/screens.js`: `mapGame` (which game's trail is open) and `mapUnit` (unit on screen) are **session only,
  never saved**. Hub places come from `content/hub.js`; `placeOf(game)` names a step card's / run's game.
  `runGame()` (state.js) sends a finished or quit run back to its game's map.
- Save: progress per step id (`S.trail.steps[id]`), memory per form (`S.forms['v:carro']` etc.), log entries carry
  the step id. **Nothing about the hub place or "last map" is saved.**

So the whole change is data + presentation + routing. **No save-format change is needed** (section 5).

## 2. The unit screen: side stations

### Recommended look (mockup option A, "Satélite ao lado")
- On the Atirador trail, a grammar unit that has a Carga unit beside it shows the **cargo station picture**
  (`art/map/station.webp`, vector fallback as today) **beside the step column**, joined to the path by a thin dashed
  branch line. It sits on the side the zigzag leaves free, level with a middle step (the first step from the 3rd on
  that swings to the other side), so it never covers a step circle or label.
- Under the picture: `📦 CARGA 2` and its stars `★ 7 / 24` (the Carga unit's own stars), a ✓ when all its steps are
  played. When Jogar's recommendation is in that station, it gets the same glow as the next step.
- Tapping it (or Enter / A on it) **opens the side station**: the same unit screen shows the Carga unit's own trail
  (its steps going down: Aprender 1–4, Praticar, Ouvir, Escrever, Chefe), with its stars, progress bar,
  "Unidade completa!" and the ship, exactly like a unit today (same code, `renderTrail` with that unit).
  The unit card says `📦 CARGA 2 · ao lado da Unidade 2` and its ‹ › arrows become one **◂ Unidade 2** button.
  Esc / B / that button / a sideways swipe go back to the grammar unit (Esc no longer goes to the hub from there).
- Steps inside open today's step card, which names the game: `📦 Carga · Palavras: voe até o objeto que pedirem.`

### Phone portrait
The step column is 360 px wide; nodes swing between x ≈ 100 and x ≈ 260, so the side opposite a left-swinging step
has ~120 px free: enough for a ~90 px station picture and a two-line label. The progress panel stays one line on top.

### Phone landscape and desktop
Same column, same place; there is more room, so the station picture is a bit larger (~110 px). The progress panel
stays at the side. Nothing else moves.

### Focus order (keyboard, D-pad, controller)
- The station is a real `<button>` placed in the DOM **right after the step it sits level with**, so ↑ / ↓ and D-pad
  ↑ / ↓ (today's DOM-order `menuNav`) walk: … step 3, step 4, **station**, step 5 …; the ship flies beside it on
  focus, like a step.
- ← → / PageUp/Down / LB RB / swipe keep changing **grammar units only**; side stations are not in that order and
  `1 / 8` counts grammar units. Inside a side station ← / LB / swipe-right go back to its unit (→ does nothing).
- Screen readers: `aria-label="Carga 2, Em casa e comida, estação lateral, 7 de 24 estrelas"`.

### Alternatives in the mockup
- **B "Cartão lateral"**: a small station card beside the unit card at the top; tapping opens a sheet listing the
  Carga steps. Always visible without scrolling, but the top gets crowded in portrait and the steps lose the trail
  look.
- **C "Parada no fim"**: the station hangs off the end of the path after Chefe. Clean, but in a long unit you only
  see it after scrolling, and it reads like "do this after the boss", which is not what optional means.

## 3. Hub

- `content/hub.js` / `hub-en.js`: the Carga row stays (so step cards and run labels can still name Carga) but gets
  `side:'atirador'`: `js/hub.js` doesn't draw it. A new place still needs only a row.
- The Atirador place opens the merged trail. Its star count on the hub is its own stars + its side stations' stars.
  Its rule line becomes `Gramática: atire na palavra certa · cargas de palavras ao lado.` (en: `Grammar: shoot the
  right word · word cargo on the side.`)
- Landscape: two places (Atirador, Estação "em breve") instead of three; portrait: a two-row list. Check that the
  landscape layout still looks balanced with two (it is a flex row today).
- **Where a Carga-only player lands:** nothing is saved about places, so nothing to migrate. Hub Jogar works as
  today: if their last unit is a Carga unit with unplayed steps, Jogar continues it (rule 2) and names it
  `📦 Carga 2 · Praticar`. Tapping Atirador opens the trail on the grammar unit that **hosts** the recommended or
  last-played Carga station, with the station glowing and focused (not opened, so the trail itself is what they see
  first; one tap opens it).
- `openMap('objects')` (still called by old paths and tests) maps to the Atirador trail with that host unit; a Carga
  run's "Mapa" button and quit return to the **open side station** it came from (`Mapa · Carga`).

## 4. Data

One new optional field on cargo units: **`side:'<grammar unit id>'`**, the unit it sits beside.

| Course | Carga unit | side |
|---|---|---|
| pt | `u0` Carga perdida | `u1` (the first unit: "at the start") |
| pt | `c2` Carga 2 | `u2` |
| pt | `c3` Carga 3 | `u4` |
| en | `en-c1` Lost cargo | `en-u1` |
| en | `en-c2` At home and food | `en-u2` |
| en | `en-c3` Clothes, getting around and nature | `en-u3` |

- `game:'objects'` stays: it still drives play (bubble stream, writing), memory keys (`v:`), Revisão and stats.
- `UNITS` order **does not change** (stepPool's "earlier cargo units" and the boss pool use it). Step ids don't change.
- `js/game/trail.js`: `unit.side` (the host unit object); `MAIN_UNITS` (= units without `side`); `sidesOf(unit)`.
  A trail's game set: the Atirador trail covers `shooter` + `objects` (one map now).
- `SECTORS`: kept for the record (not drawn since H2); the side units stay listed where they are.
- Content test: every `game:'objects'` unit has a `side` naming an existing non-objects unit in the same course;
  at most one side station per host for now (two would need a second position; not needed yet).

## 5. Save and progress

- **No save-format change.** Stars are keyed by step id (unchanged), memory by form (unchanged), the log by step id
  (unchanged). Place / map choice was never saved.
- Test (in `test_trail_more.py`): a v4 save fixture with stars on `u0-…`, `c2-…`, `c3-…` steps and Carga memory
  loads **byte-identical** (nothing written on load), the stars show on the side stations and inside them, the hub
  Atirador count includes them, the Painel numbers are unchanged. Same for an en save (`en-c…`).

## 6. Jogar and recommendations

Today Jogar walks `UNITS` in order, so Carga units come up in line (u0 first for a new player). New rules (the
order of checks stays):
1. **Revisão** when ≥ 5 items are due across both games: unchanged. A Carga Revisão is still a Carga run, so due
   words keep coming back; due Carga words still ride along in Carga Praticar / Ouvir / Escrever (stepPool,
   unchanged).
2. **Continue** the unit played most recently if it has an unplayed step: unchanged (this includes a side station).
3. **Side turn (new):** after `sideEvery` (data, default **3**) grammar step runs since the last Carga step run, if a
   side station whose host is at or before the furthest grammar unit played has a step without a star, Jogar
   suggests that station's first unstarred step. Counted from the saved per-step `last` times, so nothing new is
   saved. A player who keeps choosing Carga is never pushed away from it; one who ignores it just gets the next
   suggestion 3 runs later.
4. **Next grammar step** (today's rule 3) over grammar units only.
- New player: Jogar starts Unidade 1 (Atirador), and Carga perdida comes up after 3 runs (today it starts with
  Carga perdida). See open question 4.
- The Atirador trail's glowing step follows the same rules; when the recommendation is a side station, the station
  glows on its host unit.
- `RECOMMEND={reviewDue:5, sideEvery:3}` in both trail files; the comment block in trail.js is updated.

## 7. Carga play

Unchanged: steering, ATIRAR, the bubble stream, writing, landscape. No change to state.js / render.js / input.js
play code.

**Upright phone** (after the other session's upright Atirador lands): when a Carga run starts in portrait,
- the step card already says it: a small line `↻ Carga se joga com o celular deitado` under Começar, shown only in
  portrait, so it is no surprise;
- the run then opens behind today's "Gire o celular" screen (now shown for Carga only), with a picture of the phone
  turning and a **◂ Voltar** button (today it has none: you are stuck until you turn). Turning starts the run
  (the first tap still primes speech / recordings as today).
This keeps one mechanism, adds a way out, and costs one line of `updRotate` (`need` = portrait and the run is Carga)
plus the button.

## 8. Painel, Revisão screen, English

- **Painel:** no change in numbers. The "Palavras das cargas" table keeps its name; nothing else names the hub place.
- **Revisão de hoje:** keeps its two buttons (Palavras (cargas) / Gramática).
- **Prática livre:** unchanged.
- **English (`?lang=en`):** the same in every slice (data in `trail-en.js` / `hub-en.js`, interface strings in
  `content/en.js` `ui`: "estação lateral", "ao lado da Unidade {n}", "◂ Unidade {n}", the upright line). pt stays
  byte-identical in its save.

## 9. Slices (each: its tests pass, DEVELOPMENT_LOG entry, commit + push to `main`, a note on what to try)

**CS1 — Side stations on the Atirador trail (both courses).** `side` fields; trail.js helpers; the station beside the
step column; opening it shows the Carga unit's trail with ◂ back; focus order; swipe / ← → skip side stations;
station glow when recommended. The Carga hub place still works in this slice (both doors lead to the same units).
Tests: `test_content.py` (side fields valid), `test_trail.py` (station drawn on u1 / u2 / u4 and not elsewhere,
doesn't overlap any step box, opens the side trail, ◂ / Esc / B / swipe back, ← → skip it, D-pad ↓ reaches it after
its step, stars shown), `test_mobile_touch.py` (tap the station on iPhone portrait and landscape, nothing cut off),
`test_directions.py` (en stations beside en-u1..u3), `test_art.py` (station picture + fallback).
iPhone: open Atirador, swipe to Unidade 2, find Carga 2 beside it, open it, play a step, come back.

**CS2 — Hub without Carga, routing.** Carga row `side:'atirador'`; Atirador star count and rule line; Carga runs
return to their side station; `openMap('objects')` → host unit; hub Jogar label; Carga-only landing.
Tests: `test_hub.py` (two places, Atirador opens the merged trail, a Carga run returns to its station, step card
still says Carga, hub stars include Carga, a new place still shows), `test_trail_more.py` (the v4 progress fixture
above, pt and en), `test_objects.py` (runs unchanged; start from the side station), `test_fresh.py` (unchanged,
run once since index.html changes).
iPhone: the hub shows Atirador and Estação; your Carga stars are in the Atirador count and on the stations.

**CS3 — Jogar side turn + upright Carga start.** `sideEvery`; recommend rule 3; portrait line on the step card;
rotate screen with ◂ Voltar for Carga only (needs the upright-Atirador work on `main` first).
Tests: `test_trail_more.py` (fake per-step times: after 3 grammar runs Jogar suggests the side station; never twice
in a row unless continuing; Revisão still first; Carga words still due), `test_mobile.py` (portrait Carga: line on
the card, rotate screen with Voltar, turning starts the run; Atirador not affected).
iPhone: play three Atirador steps with Jogar; the fourth Jogar offers a Carga station. Start Carga upright: you are
asked to turn, and Voltar works.

**CS4 — Docs and done.** CLAUDE.md (hub, files, code map, tests), GAME_DESIGN (done in step 1), ROADMAP marks CS
done; full suite `python tests/run_all.py` in the background before the final push.

## 10. Open questions (with recommendations)

1. **Which look: A, B or C?** Recommend **A** (station beside the column, opens as its own trail).
2. **Where exactly beside the unit?** Recommend level with a middle step, on the free side (computed, no data).
   Alternative: a `sideAt:'<step id>'` field per Carga unit if you want to place each one by hand.
3. **How often does Jogar suggest a station?** Recommend every **3** grammar runs (data `sideEvery`).
4. **New players: start with Unidade 1 or Carga perdida?** Recommend **Unidade 1** (the Atirador is the main game now;
   Carga perdida comes up after 3 runs and is visible beside Unit 1 from the start). Your own save is not affected:
   Jogar continues what you played last.
5. **Upright Carga:** recommend the card line + "Gire o celular" with ◂ Voltar (section 7). Alternative: hide Carga
   stations' Começar in portrait (more confusing).
6. **Name on screen:** keep "Carga" everywhere (station label, step card, run label). Recommend yes; no renaming.
7. **Hub with two places:** keep Estação "em breve" as the second place until C1. Recommend yes.

## Mockup

`CS_mockup.html` (published as an artifact; link in the owner summary): options A, B, C, each in phone portrait,
phone landscape and desktop, and the opened side station for A.
