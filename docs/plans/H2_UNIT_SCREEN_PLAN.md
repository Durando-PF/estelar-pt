# H2 — Unit screen: plan (draft, 2026-11-30)

Status: **slices 1–2 built 2026-11-30; slice 3 (Unidade completa!, astronaut) built too.** Slice 2 as built (owner OK'd from a sketch): header ◂ / game /
⚙ only; no Jogar on the trail (the glowing step is next; Jogar stays on the hub); progress panel on the right in landscape,
one slim line (rank, XP bar, ★, 🔁 count) in portrait; ‹ › at the unit card's sides; Prática livre moved into Painel. Replaces the old H2 "free-planet map"
idea (ROADMAP H2) after the owner's mockup (2026-11-30): one unit at a time, steps going down the screen,
a progress panel at the side. Moves ahead of C1 (owner, 2026-11-30).

## The one question

Is it always obvious **where I am and what to tap next**? The sideways space map shows ~2 units at once,
scrolls sideways, and the step circles are small. One unit at a time, top to bottom, answers it better.

## What stays the same

- **Home (hub) is unchanged.** Atirador / Carga / Estação "em breve", one-tap Jogar, Painel, Configurações.
  Each place still opens **its own game's** trail (`openMap(game)`, H3a).
- Step card, runs, stars, XP, ranks, recommendation (`recommend(game)`), Revisão de hoje, Prática livre.
- Every unit and step is open (no locks, H1). The "Próxima" unit is a preview, never a lock.
- **No save-format change.** Everything shown is derived from what is already saved. The unit you were
  looking at is remembered only until the page closes.
- The art: planets, node pictures, ship, Revisar pad (V1 art pass) are reused.

## What the player sees (slice 1: the unit screen)

Landscape (the play orientation) and portrait both show:

```
 ◂ Início   🚀 ATIRADOR                 Prática livre   ⚙   ▶ Jogar
 ┌───────────────────────────────────────────┐
 │ ‹   [planet]  UNIDADE 3 · A1               › │   ← unit header
 │             Ser e estar                    │
 │             ★ 12 / 21   ▓▓▓▓▓░░░            │
 └───────────────────────────────────────────┘
              (●) Aprender        ✓ ★★★
                 (●) Praticar     ✓ ★★☆
              (◉) Ouvir           ← glows: next / recommended, ship parked beside it
                 (○) Escrever
              (○) Revisar
                 (♛) Chefe
 ┌ Próxima ─ UNIDADE 4 · Este, esta, isto  › ┐
```

- **Unit header:** the unit's planet picture, title + level badge, name, stars got / possible, a progress
  bar (steps played / steps). ‹ › change unit (wraps at neither end: disabled on the first / last unit).
- **Steps go down the screen** in a gentle zigzag, the existing node pictures, the step name beside each.
  Played steps get a ✓ badge and their stars. The recommended step (or, if Jogar recommends a review,
  this unit's first unplayed step) glows and the ship sits beside it.
- **Próxima** card at the bottom: the next unit's name; tapping it shows that unit (not a lock).
- Tap a step → today's step card (`#s-step`), unchanged.
- **Which unit opens:** the unit of the game's recommended step; after a run, the unit of the step just
  played; else the unit last viewed this session.
- Landscape iPhone (844×390) has little height: the header row + unit header stay put, the step column
  scrolls vertically inside the screen. Desktop shows the whole unit without scrolling.
- Header shrinks: the rank meter and stars move to the panel (slice 2); until then they stay as today.

### Controls

| | Keyboard | Controller | Touch / mouse |
|---|---|---|---|
| Next / previous step | ↓ / ↑ (and Tab) | D-pad / stick ↓ ↑ | tap |
| Change unit | ← / → , PageUp / PageDown | LB / RB, D-pad ← → | ‹ › buttons, swipe sideways |
| Open step / card | Enter / Space | A | tap |
| Back to Início | Esc | B | ◂ Início |
| Jogar | focus ▶ Jogar, Enter (as today) | focus it, A (as today) | ▶ Jogar |

↓ from the last step moves to Próxima; Enter there shows that unit. A swipe needs > 50 px sideways and more
sideways than down, so scrolling the steps never changes unit.

### Gráficos: Leves and reduced motion

No glow pulse, no ship bob, no slide between units (instant swap). Pictures stay. Drawn once per unit view;
no per-frame work.

## Slice 2: the progress panel (landscape and desktop)

A column on the right (hidden in portrait, where a one-line summary sits under the header instead):
- **Seu progresso:** rank name and XP bar (moved from the header), this game's total stars.
- **Revisão de hoje:** "N para revisar" + **Revisar** button (starts today's review, as the 🔁 Revisão
  button does now), or "em dia ✓". Replaces the header's Revisão button.
- Nothing else: no shop, no gems, no energy, no chests, no daily missions, no left menu (all left out:
  CLAUDE.md constraint 10 and the "one decision at a time" rule).

## Slice 3 (optional, owner's call): finishing a unit

- When a run plays a unit's last unplayed step, the return to the trail shows "Unidade completa!" with a
  short star burst (off in Leves / reduced motion) and Próxima highlights.
- An astronaut mascot beside the unit header (2 poses: idle, cheering). Needs pictures first.

## Pictures

Slice 1 and 2 need **no new pictures**: ✓ badge, glow ring and Próxima card are drawn in CSS with the
existing palette. Slice 3 needs the mascot (2 poses). Nice to have, any time: an Aprender node as a grey
octagon (style match), u6 / u8 planets (already on the art to-do list).

## How it fits in (code)

- `#s-trail` keeps its id (`showScreen('trail')`, `data-back="trail"`, runs returning to their game's trail
  all keep working). Inside it, `#map` stays the scroll box and `#path` the step column, `#ship` the ship,
  and steps stay `button[data-step]` in order, so keyboard / controller walking and the touch tolerance
  (`stepAt`) keep working unchanged.
- New: `mapUnit` (the unit on screen), `showUnit(id)`, `unitOf(step)`. `renderTrail()` draws one unit.
- Removed: `trailLayout`, sector scenery, the lane, horizontal scrolling and wheel-to-sideways, `.unit-hit` /
  `.unit-h` (the unit header replaces them; tapping its planet still opens the unit's next step).
- `planetSVG` becomes a plain `<img>` with the vector fallback (no 3,000-px SVG any more: lighter on Leves).
- `window.__estelar` gains `showUnit`, `get mapUnit`; keeps `openMap`, `mapGame`.
- `content/trail.js`: `SECTORS` stays (unused by the screen, harmless) until H2 is accepted, then removed.

## Files

| File | Change |
|---|---|
| `index.html` | `#s-trail` markup, CSS, `renderTrail` / `moveShip` rewrite, unit switch input |
| `tests/test_trail.py`, `test_mobile.py`, `test_hub.py`, `test_art.py` | map-shape checks rewritten (below) |
| `CLAUDE.md`, `ROADMAP.md`, `DEVELOPMENT_LOG.md` | describe the unit screen instead of the space map |

## Tests

Kept as they are (meaning, not wording): each game's trail shows only its own units; every step reachable;
nothing locked; Jogar; step card opens / closes with Enter, Esc, A, B; runs return to their game's trail;
v4 saves untouched; Leves turns off glows and the ship bob; node pictures don't change step hit boxes; a
missing picture falls back.

Rewritten (they test the sideways map today):
- `test_trail`: the ship follows the focused step and the **column scrolls it into view vertically**
  (was: sideways); mouse wheel scrolls the column (was: sideways); unit picture opens the unit's next step
  (was `.unit-hit` / `.unit-h`); "done" counts per unit.
- `test_mobile`: map tap tolerance and the Carga satellite tap, on the vertical column; **nothing cut off on
  iPhone portrait 390×844 and landscape 844×390** (unit header, first step, Próxima reachable by scroll).
- `test_hub`: "each place opens only its game's map" reads units from the unit header instead of `.unit-hit`.
- `test_art`: "planets and sector backgrounds are pictures" becomes "the unit header shows its planet".

New (`tests/test_trail.py`, section "unit screen"):
- opens on the recommended step's unit; after a run, on the run's unit;
- ‹ › / ← → / LB RB / swipe change unit; disabled at the ends; a vertical scroll never changes unit;
- ✓ and stars on played steps; progress bar = played / steps; Próxima names the next unit and shows it;
- slice 2: panel shows rank, XP, stars, due count; Revisar starts the review; hidden in portrait.

`python tests/run_all.py` must print ALL PASS; play-test on the iPhone (portrait and landscape) before push.

## Order of work

1. Slice 1, tests, play-test, commit, push when the owner says so.
2. Slice 2, same.
3. Slice 3 only if the owner wants it after playing 1–2.

## Open questions for the owner (one at a time, when we reach them)

1. Slice 3: mascot and "Unidade completa!" — yes, later, or no?
2. Portrait: progress panel hidden (one-line summary) — or under the steps?
