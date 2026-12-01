# W — Atirador worlds by grammar + a world picker (plan)

Status: **done 2026-12-01** (W1 `d5a475a`, W2 `3474533`, W3 docs). Approved by the owner 2026-12-01: all recommended answers.
Owner decisions this plan follows (hub chat, 2026-12-01):
1. Improve the first game before adding more games: W → V (Verbos) → H4 → N (nouns) → PO (De quem é) → C1.
2. **Worlds are split by kind of grammar, not by level.** Each world runs A1 → A2 → B1 inside, with level badges.
3. Art: keep emoji; paint only where an emoji is missing, misleading or looks very different across devices.

Priorities: never lose progress (step ids saved: never renamed or reused), never mis-measure learning.
Out of scope: Verbos / De quem é content (V and PO), new painted art, any change to how a step plays.

Mockup: https://claude.ai/artifact/EP6ezqCVJetW9nFpkVbWfr (source `W_mockup.html` in the session notes folder): option A
(world cards) and option B (one space scene), Português / English, iPhone upright / sideways / desktop.

---

## 1. What exists today (checked in the code)

- `content/trail.js` / `trail-en.js`: one `UNITS` list (grammar units + Carga units with `side:`), and `SECTORS`
  (pt: 4, en: 2) that group units "by look" (orbit / belt / nebula / frontier). **No game code reads `SECTORS`
  any more** (the space map went away in H2); only `test_content.py` checks it.
- `js/game/trail.js`: `UNITS` order matters (`stepPool` review / boss pools use "earlier units"), `nextStep` /
  `recommend` / `sideTurn` walk the grammar units in `UNITS` order (Jogar).
- `js/game/screens.js`: the Atirador trail shows one unit at a time (`mapUnit`, `mapSide`, both session only, never
  saved). ‹ › / ← → / LB RB / swipe / Próxima walk **all** grammar units of the game. `#ucount` says `3 / 8`.
  The hub's Atirador place opens the trail on the recommended unit; ◂ goes back to the hub.
- Save: progress per step id (`S.trail.steps[id]`), memory per form, log entries carry the step id.
  **Nothing about worlds, sectors or "the open map" is saved.**

So W is data + one new screen + routing. **No save-format change** (section 6).

## 2. The worlds

### Português (`content/trail.js`)

| # | World | One line | Units | Level | State |
|---|---|---|---|---|---|
| 1 | **Palavras pequenas** | *esse, este, aquele · no, na, do, da · por, para* | u1–u8 (+ Carga 1–6 beside them) | A1–A2 | open |
| 2 | **Verbos** | *eu falo, você come, ele vai · ser e estar* | — (V) | A1–B1 | em breve |
| 3 | **De quem é?** | *meu, seu, dele, dela* | — (PO) | A1–A2 | em breve |

World 1 keeps its eight units in today's order, in **three short groups** shown as a small line on the unit card
(not separate worlds: they are one kind of grammar, small words before a noun, and u8 mixes them all):

- **Esse · este · aquele** (u1–u5: the demonstratives and their *n- / d-* contractions)
- **No · na · do · da** (u6: *em / de* + the article)
- **Por · para · pelo** (u7) and **Tudo junto** (u8)

### English (`content/trail-en.js`)

The same three kinds, so both courses feel alike:

| # | World | Units | Level | State |
|---|---|---|---|---|
| 1 | **Little words** — *a / an / the · in / on / at · this / that* | en-u1–en-u4 (+ Cargo 1–4) | A1 | open |
| 2 | **Whose is it?** — *his / her / its / their* | en-u5 (+ Cargo 5) | A1 | open |
| 3 | **Verbs** — *do / does / don't / doesn't* | en-u6 (+ Cargo 6) | A1 | open |

Worlds 2 and 3 start with one unit each and grow in PO and V. (Alternative, open question 2: keep all six in
Little words until V / PO add more, and show Verbs / Whose as "coming soon".)

### "Em breve" or hidden? → **em breve (recommended)**
Show the next two future worlds, dimmed, with their name, one line and level range, and "em breve" instead of
stars. Tapping says *Verbos: em breve.* (like Estação on the hub) and starts nothing. Why: it shows where the course
is going without adding anything to play, and V / PO only have to flip one field. At most two such worlds, so the
picker stays short.

## 3. Data

`SECTORS` is replaced by **`WORLDS`** in both trail files (same place, pure data):

```js
const WORLDS=[
 {id:'w-pequenas',name:'Palavras pequenas',line:'esse, este, aquele · no, na, do, da · por, para',
  look:{color:'#2ec4a6',glow:'#a6f0e0'},           // the picker's colour; the picture is drawn from its units' planets
  units:['u1','u2','u3','u4','u5','u6','u7','u8'],
  groups:[{name:'Esse · este · aquele',units:['u1','u2','u3','u4','u5']},{name:'No · na · do · da',units:['u6']},
          {name:'Por · para · pelo',units:['u7']},{name:'Tudo junto',units:['u8']}]},
 {id:'w-verbos',name:'Verbos',line:'eu falo, você come, ele vai · ser e estar',cefr:'A1–B1',soon:true,units:[]},
 {id:'w-dequem',name:'De quem é?',line:'meu, seu, dele, dela',cefr:'A1–A2',soon:true,units:[]}
];
```

Rules (written in the file header and checked by `test_content.py`):
- Every grammar unit is in exactly one world; Carga units are **not** listed: a side station belongs to its
  host's world (`side:` stays the one link, so Carga stays beside its grammar unit).
- A world lists its units in `UNITS` order (pools and Jogar use that order). A `soon` world has no units.
- World ids are **never saved**, so they can be renamed; unit and step ids don't change at all.
- The level range shows from the units' `cefr` (A1–A2), or `cefr` on a `soon` world.
- `js/game/trail.js` builds `WORLDS` (unit objects), sets `unit.world` (side stations: their host's world), and
  `worldOf(unit)`.

## 4. The world picker

### Where it sits
- **Hub → Atirador opens the picker**, every time. The world of the recommended step is focused and marked with
  your ship and *Continuar: Unidade 3 · Praticar*. One tap on a world opens today's unit screen for that world, on its
  recommended (or last) unit.
- **A run returns to its unit screen**, as today (Mapa / quit / Continuar). The trail's ◂ now goes to the picker;
  the picker's ◂ goes to the hub. Inside a Carga station ◂ still goes back to its unit first.
- The hub's **Jogar is unchanged**: one tap from opening to playing.

So a returning player who taps Atirador sees where they are (one more tap than today), and anyone who just wants to
play uses Jogar. (Alternative, open question 1: a returning player skips the picker and lands in their world, with
the picker one tap back on ◂.)

### What a world shows (mockup option A, recommended)
A big card per world: its picture (its units' planets circling a glow, drawn from the art we already have, no new
painting), the name, the one-line examples, a **level badge** (`A1–A2`), **stars** (its grammar units + their Carga
stations), a progress bar (steps played), *8 unidades · 6 cargas*, ✓ when every step is played. "Em breve" worlds are
dimmed with no numbers.

- **Upright phone:** cards stacked down the screen (about 3 fit on an iPhone 15), header `◂ 🎯 ATIRADOR ⚙`.
- **Sideways phone / desktop:** the cards side by side in a row, same header; the progress panel isn't needed here.
- **Option B** (in the mockup): one space scene with the worlds as planets on a curved route and a details panel for
  the focused one. Prettier, but harder to read upright and to fit on an iPhone SE; I recommend A.

### Input
- **Touch:** tap a card. **Keyboard:** ↑ ↓ ← → move between cards, Enter opens, Esc goes to the hub.
  **Controller:** D-pad / stick move, A opens, B back. Focus starts on the current world. All through the existing
  `menuNav` (the picker is a list of buttons).
- Gráficos: Leves / reduced motion: no glow pulse or orbiting.

### Inside a world
- The unit card names the world and the group: `PALAVRAS PEQUENAS · ESSE · ESTE · AQUELE` above `UNIDADE 3 · A1`.
- The header says the world: `◂ 🎯 PALAVRAS PEQUENAS ⚙` (◂ → picker).
- ‹ › / ← → / LB RB / swipe walk **this world's** units; `#ucount` counts in the world (`3 / 8`).
- At the world's last unit, the Próxima card offers the **next open world** (`PRÓXIMO MUNDO · Whose is it?`); none →
  no card.
- Roads, planets, Carga stations, Unidade completa, the progress panel and Revisar: unchanged.

## 5. Jogar, Revisar, the dashboard

- **Jogar / recommendations work across all worlds, unchanged:** `recommend()` and `nextStep()` keep walking the
  grammar units in `UNITS` order, so after the last unit of world 1 Jogar goes on to world 2's first unit (English
  today; Portuguese once V adds units). The side turn (a Carga station every 3 grammar runs) is unchanged.
- **Revisar** (Revisão de hoje) and the **dashboard** are unchanged: they look at forms, not worlds.
- **For V (not W):** when Verbos units are added, `stepPool`'s "earlier units" (Revisar / Chefe pools) should mean
  earlier units **of the same world**, so a verb Chefe never pulls *nessa*. And where V's units go in `UNITS` decides
  when Jogar reaches them. Noted for V's plan; W changes neither.

## 6. Save

No save change. World ids and the open world are session only. Every step id, star, XP and memory entry stays where
it is. Tests check that a v4 save is byte-identical after visiting the picker and every world.

## 7. Slices

| Slice | What | Tests run while working |
|---|---|---|
| **W1 — data + worlds inside the trail** | `WORLDS` in both trail files (replaces `SECTORS`); `unit.world`, `worldOf`; ‹ › / count / header / Próxima within the world; next-world card; group line on the unit card; en translations | `content`, `trail`, `trail_more`, `side`, `reward`, `directions`, `dev` |
| **W2 — the picker** | `#s-worlds` screen (option A), hub Atirador → picker, trail ◂ → picker → hub, focus on the current world, "em breve" worlds, upright / sideways / desktop, keyboard / D-pad / controller / touch, Leves; new `tests/test_worlds.py` | `worlds`, `hub`, `trail`, `side`, `upright_more`, `mobile`, `mobile_touch`, `directions`, `fresh`, `art` |
| **W3 — docs, help, close** | Ajuda text (both courses), CLAUDE.md (code map, trail.js rules, tests list), GAME_DESIGN.md, LEARNING_DESIGN(_EN) world table, ROADMAP W ✅ → V 🔜 | full suite in the background |

Each slice: its tests pass, a DEVELOPMENT_LOG entry, commit and push to `main`, a note on what to try on the iPhone.
The full suite runs once before the last push.

`tests/test_worlds.py` (new, W2): picker from the hub in both courses; worlds in data order with level range,
stars and progress that match the steps; "em breve" starts nothing; the recommended world is focused and marked;
tapping a world opens its recommended unit; ‹ › stop at a world's ends; the next-world card; Jogar from the last unit
of en world 1 goes to world 2; ◂ / Esc / B: trail → picker → hub; a Carga station still returns to its unit first;
iPhone upright and sideways fit (no card off screen, no overlap), desktop; keyboard / controller walk the cards;
Leves: no animation; a v4 save is unchanged.

Tests that change: `test_content.py` (`SECTORS` → `WORLDS` rules), `test_hub.py` (Atirador opens the picker;
header names the world), `test_trail.py` / `test_side.py` (◂ goes to the picker; `ucount` per world in en),
`test_mobile.py` (two ◂ taps now three to reach the hub), `test_directions.py` (new screen translated).

## 8. Open questions (with a recommendation each)

1. **Where does the Atirador place open?** → *Recommended:* always the picker, with your world marked and focused
   (Jogar is the one-tap path). Alternative: returning players land in their world; the picker is ◂ away.
2. **English worlds** → *Recommended:* three worlds now (Little words · Whose is it? · Verbs), mirroring Portuguese.
   Alternative: all six units in one world until V / PO.
3. **Future worlds** → *Recommended:* show the next two as "em breve". Alternative: hide them until they have units.
4. **Split Palavras pequenas into smaller worlds?** → *Recommended:* no; one world with three named groups on the unit
   card. Alternative: "Este · esse · aquele" (u1–u5) and "Preposições" (u6–u8) as two worlds.
5. **Unit numbers** → *Recommended:* keep today's titles (Unidade 1–8) in world 1; new worlds number their own units
   (*Verbos 1, 2…*), decided in V.
6. **Picker look** → *Recommended:* option A (cards). Option B (one space scene) in the mockup to compare.
