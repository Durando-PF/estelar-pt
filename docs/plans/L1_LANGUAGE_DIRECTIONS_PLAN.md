# L — Two directions: English → Português and Português → English (plan, draft 2026-11-30)

Status: **approved 2026-11-30** (owner decisions at the end of this file). **L0 and L1 built 2026-11-30**; L2 next.
L1 as built: the pt content files stay where they are (no `content/pt/` move); `content/en.js` registers
`ESTELAR_PACKS.en`, `js/direction.js` picks the direction and borrows any part the en pack lacks from pt, so
`?lang=en` plays on its own save before any English content exists.
**L2 built 2026-11-30, changed from the plan:** no `T('key')` calls in the code. The code and index.html keep their
original text; in direction en, `js/direction.js` translates text as it appears on screen from the pack's `ui` table
(key = the exact original text; `{n}` number / `{s}` text patterns, nested) with a MutationObserver, plus title /
aria-label / placeholder. The help screen is one Portuguese block (`uiHtml`). Direction pt runs none of it, so the pt
game is byte-for-byte as before (one code change: the summary message is wrapped in `<span>`s, same visible text).
`window.__uiMiss` lists untranslated text; `test_directions.py` tours every screen in en and fails on anything that
is not borrowed pt content.
**L3 built 2026-11-30:** English Carga. Content in `content/objects-en.js` (key = English word, `mean` = Portuguese
with its article, `ARTICLES:{}`, `WRITE_HINT`, a Portuguese `WHY` template), `trail-en.js` (units `en-c1..3`, step ids
`en-…`), `hub-en.js`. Code reads these instead of pt assumptions: `OBJART` / `objName` (no article in en), `gradeWrite`
(word alone; a leading the / a / an is fine), `writeTiles` (no article tiles), the write line, `friendly` (pack `WHY`),
speech language from `meta.speech` (voices, utterances, Testar line), recordings only in pt-BR. The dashboard's grammar
table and Prática livre appear only when the trail has grammar units. English recordings (Piper en-US) wait for L6.
**L4 built 2026-11-30:** the English Shooter, engine `gaps` (`content/shooter-en.js`, 75 sentences, Units 1–3).
Changes from the plan: items carry their topic (`t`) and forms are `<topic>:<word>` (`place:in` and `time:in` are
tracked apart); `-` = no article (shown —); questions stay `type:'comp'` with `q.gap` (the scene, speech and answer
flow are reused); Prática livre / the level campaign stay pt only. Not done: `variant` answers for gaps (none needed
yet: sentences with two natural answers were left out).
**L5 built 2026-11-30:** Units 4–6. A topic may carry a `scene` table, and then its words also come as orders
(`genScene`, `type:'instr'`, mixed with gaps like the pt engine's `ST.mix`): `zones` (two rows, near / far, with the
pack's zone labels; plural words need two targets) and `owners` (one row, name tags drawn under each object; *its* is
gaps only). Unit 6 (do / does) is gaps only. Gap pods now hold only the item's own wrong options (padding from the
topic could add a second right answer, e.g. *Do you want the apple?*).
**L6 built 2026-11-30:** the picker shows only when there is no choice and no save in either direction (so the
owner never sees it); it is a game screen (`#s-lang`, written in both languages, keyboard / controller / touch).
Configurações → Curso saves `estelar_dir` and reloads; `?lang=` still works but is not remembered. Export files carry
`dir`; import refuses the other course's file (older files count as pt). Open: the friend's check of the Portuguese,
a per-course Home Screen name (manifest).
Not translated yet: the pt grammar's free-practice legend and "Por quê?" explanations
(replaced in L4), voice-setup warnings (L3, with the English voice), canvas zone labels (pt engine).

## The one question

Can a Brazilian open the same game and practise **English**, in the same fun, focused way, without
putting the owner's Portuguese progress at any risk?

## The idea in one picture

| | Direction **pt** (today) | Direction **en** (new) |
|---|---|---|
| Player speaks | English | Portuguese |
| Learns | Brazilian Portuguese | English |
| Game words, menus, orders | Portuguese (immersion) | English (immersion) |
| "Por quê?" explanations, translations | English | Portuguese |
| Voice | pt-BR | en-US |
| Save | `estelar_pt_v1` (unchanged) | `estelar_en_v1` (new, separate) |

Rule: **the game speaks the language you are learning; help speaks the language you already know.**
Today's game already works this way (Portuguese menus, English explanations), so direction `en` is the mirror image.

## What stays the same

- **Direction pt plays exactly as today.** Same files, same strings, same save key, same tests passing.
- **No save-format change and no migration.** Each direction has its own save under its own key; the
  owner's save is never read or written by direction `en`. Hard constraint 6 is kept without touching `js/save.js` versions.
- Gameplay, art, ship, controls (keyboard / controller / touch), hub, trail screen, stars, XP, ranks,
  spaced repetition (`js/memory.js`), Leves graphics. All shared, no copies.
- Still no build step, no backend, no new runtime dependency; still opens by double-clicking `index.html`.

## How it works (code)

### 1. Content packs (one per direction)

Every content file registers under its direction instead of straight into `ESTELAR_CONTENT`:

```
content/pt/shooter.js  objects.js  trail.js  hub.js  ui.js     → window.ESTELAR_PACKS.pt
content/en/shooter.js  objects.js  trail.js  hub.js  ui.js     → window.ESTELAR_PACKS.en
```

`index.html` loads both packs (plain `<script>` tags, a few KB each), then a tiny boot script sets
`window.ESTELAR_CONTENT = ESTELAR_PACKS[dir]` before the game files load. Switching direction = save the
choice and reload the page. (The existing pt files only move and change their last line; their data is untouched.
Tests that read `content/*.js` paths get the new paths.)

Each pack also declares its language facts: `lang:'pt-BR'|'en-US'`, the help language, how an object's
name is written with its article (`o carro` / `a car`, `an apple`), and the TTS voice filter.

### 2. Which direction

- Stored in its own tiny key `estelar_dir` (`'pt'` or `'en'`).
- **Existing save found, no choice stored → `pt`, no question.** The owner never sees a new screen.
- No save at all (a new player) → one screen with two big buttons:
  **"I speak English → Learn Portuguese"** / **"Falo português → Aprender inglês"**. One tap, then the hub.
- Configurações gets one line to switch direction (both saves kept).
- Until direction `en` is ready, it is reachable only with `?lang=en` in the address (dev flag), and the
  first-launch picker is off. Turned on in the release slice.

### 3. Interface text

Menu, button, toast and help text written straight into `index.html` and `js/game/*.js` (about 90 places in
`index.html`, more in `screens.js`, `state.js`, `panel.js`, `audio.js`) moves into the pack's `ui.js` table and
is read with `T('key')`. The pt table holds **the exact text shown today**, so the pt game and the tests that
find buttons by their text stay identical. Mostly mechanical, but touches many files: its own slice.

### 4. Question engines

The Atirador engine today is built on Portuguese grammar (`C()` contractions, gender, aqui / aí / lá
families in `js/game/grammar.js`, `genComp` / `genDem` / `genColor` / `genPara` in `questions.js`). English has
none of that, so a pack names its engine:

- `engine:'pt-forms'` — today's generators, unchanged (direction pt).
- `engine:'gaps'` — **new, data-driven:** each item is one sentence with one gap, written out in full:

  ```js
  {id:'in-country-1', s:'I live {_} Brazil.', a:'in', opts:['on','at'],
   pt:'Eu moro no Brasil.', why:'Países e cidades: in. (on = em cima de uma superfície; at = um ponto exato.)'}
  ```

  The answer word (`in`) is the "form" the learner / memory track, so boxes, review, stars and the dashboard
  work unchanged. It reuses the fill-the-gap scene (answer pods). Ids are saved: never rename one (like step ids).
  Later the pt pack may use `gaps` too for things the generators can't make.
- Instruction scenes for English (later slice): **this / that / these / those** reuse the existing zone
  mechanic (this = near / aqui, that = far / lá); **his / her** ("Shoot her ship!") — a classic Brazilian
  mistake, because *seu / sua* agrees with the thing, not the owner.

Carga (`genObj`, bubble stream, writing screen) is already almost language-free: it needs the object list,
the article rule and the order templates from the pack (`Grab the {n}!` → `Pegue {X}!` in reverse).

### 5. Voice

- Web Speech: `lang` and the voice filter (`/^pt/` today) come from the pack; the "no voice found" help text
  moves into `ui.js` (in Portuguese for direction en).
- Recorded lines: `tools/make_voice.py --voice en_US-…` with an English Piper voice, from an English line list.
  Files are named by a hash of the text, so both directions share `voice/` without clashing.

## English curriculum (first draft, for LEARNING_DESIGN_EN.md)

Chosen for the mistakes Portuguese speakers actually make, A1 → B1:

| Unit | Topic | Typical mistake it fixes |
|---|---|---|
| Carga 0–2 | Everyday objects, writing them | vocabulary, spelling |
| 1 | a / an / no article | "The life is hard", "I am engineer" |
| 2 | in / on / at — places | "in the bus", "at Brazil" |
| 3 | in / on / at — time | "in Monday", "on the morning" |
| 4 | this / that / these / those (zones) | "this ones", near vs far |
| 5 | his / her / its / their | "My sister and his car" |
| 6 | do / does / did — questions, negatives | "You like?", "She don't" |
| 7 | be vs have | "I have 20 years", "I have hunger" |
| 8 | it / there (no hidden subject) | "Is raining", "Have a problem" |
| 9 | countable or not | "informations", "advices", "a furniture" |
| 10 | false friends | actually, pretend, push, library, parents |
| 11 (B1) | past simple vs present perfect | "I have seen him yesterday" |

Every sentence: natural everyday English (US, if the owner agrees) with a natural Brazilian Portuguese
translation and a short explanation in Portuguese.

## Slices (one commit series each; tests pass after each)

| Slice | What | Visible to the owner? | Size |
|---|---|---|---|
| **L0** | Owner decisions; LEARNING_DESIGN_EN.md (coverage map, unit list, sentence rules) | — | small, docs |
| **L1** | Packs + direction: move pt content into `content/pt/`, `ESTELAR_PACKS`, boot, `estelar_dir`, separate save key, `?lang=en` flag, empty en pack | **no change** | small–medium |
| **L2** | Interface text into `ui.js` (`T('key')`); pt text byte-for-byte as today; en table written | no change in pt | medium (many files) |
| **L3** | English Carga: objects, Carga trail units, en hub / step names, English TTS, Portuguese help — **first playable English** (behind `?lang=en`) | no | medium |
| **L4** | `gaps` engine + Atirador units 1–3 (articles, in / on / at) | no | **large** (engine + writing) |
| **L5** | Zones (this / that…) and his / her instructions; units 4–6 | no | large |
| **L6** | Release: first-launch picker on, direction switch in Configurações, recorded English voice, a native-speaker check of the Portuguese text, CLAUDE.md / README updated for two directions | **yes** | small–medium |
| later | Units 7–11, Estação in both directions | | |

L1–L3 make the system real with little risk; L4 is where most of the work (and most of the value) is.

## Tests

- **New `test_directions.py`:** an existing pt save opens pt with no picker and is byte-identical after a
  session in direction en; no save → picker (once L6 is on); switching direction keeps both saves; `?lang=en`
  works; every screen in direction en has no Portuguese UI text left over (and pt none of the English help in UI).
- **`test_content.py`** checks both packs. For `gaps` items: exactly one `{_}`, answer not among the options,
  options unique, `pt` and `why` present, ids unique.
- `smoke_test.py` generates questions in both directions.
- `test_mobile.py`, `test_hub.py`, `test_trail.py`, `test_objects.py`: run once more with `?lang=en`
  where the screen differs (picker, hub, Carga).
- All existing tests must pass unchanged in direction pt after every slice.

## Risks

- **L2 touches most UI code.** Mitigation: pt strings identical, tests find buttons by text, done in
  small batches, play-test every screen.
- **Portuguese explanations must be natural.** The owner is A1–A2 in Portuguese, so a native Brazilian
  speaker should read the en pack's Portuguese text before L6.
- **Name.** "Estelar: Português" names one direction; the title, manifest and Home Screen icon need a
  neutral name or one per direction.
- **Scope.** This is a second course. It competes with Estação (C1) and H2 slice 3 for time.

## Owner decisions (2026-11-30)

1. **English variety:** "English". Built as **US English** (spelling, voice) unless the owner says UK;
   it is content only, so it can change later.
2. **Address:** the same address and code; picker for new players; the owner goes straight to Portuguese.
3. **Name:** the title follows the direction: **Estelar: Português** / **Estelar: English**
   (page title, logo text, Home Screen name where it can follow).
4. **Portuguese check:** the owner's Brazilian friend reads the en pack's Portuguese before L6.
5. **When:** **before** Estação (C1) and H2 slice 3.
