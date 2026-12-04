# CLAUDE.md — permanent development instructions

Read this before changing anything. Then read ROADMAP.md (what is next) and the
latest entries of DEVELOPMENT_LOG.md (what just happened).

**Roles, handoffs and how to talk to the owner:** `docs/PROJECT_INSTRUCTIONS.md`. Lead handoffs live in
`docs/handoffs/`, audits in `docs/audits/`, old material in `docs/history/`. If someone says "read the
handoff and continue", start with `docs/handoffs/PROJECT_LEAD_HANDOFF.md`.

## What this project is

**Estelar: Português** — a browser space game giving fun, repeatable grammar practice to anyone
learning Brazilian Portuguese, A1–B1 first. Since L6 the same game also runs the mirror course **Estelar: English**
(direction `en`, Brazilians learning English: `content/*-en.js`, `LEARNING_DESIGN_EN.md`); a new player picks the
course once, Configurações → Curso switches, each course has its own save. Direction `pt` must stay exactly as it is. A supplement to Duolingo and classes, not a course.
Target: iPhone (web / Home Screen app, no costs); desktop, keyboard and controller keep working.
Today: a hub home screen (H3a: choose your game — Atirador, Estação "em breve", one-tap **Jogar**; Carga is the
Atirador's side game since CS: its units are side stations beside the Atirador trail's grammar units);
the Atirador opens on a **world picker** (W: one world per kind of grammar, A1 → B1 inside; `WORLDS` in trail.js), and a
world opens its trail, **one unit at a time** (H2: unit card with ‹ ›, steps going down the screen, no locks;
`index.html`). Now: N (nouns toward ~1,000, in batches; N1–N3 done 2026-12-02: Carga 7–13 and Coisas 1–10); PO (De quem é? world) done 2026-12-02; next new game: Estação.
Full vision: GAME_DESIGN.md. Educational design and A1–B1 coverage: LEARNING_DESIGN.md.

The owner (native English speaker, A1–A2, ADHD) is the first test case: keep each moment focused
on one decision, keep feedback immediate, avoid clutter and long waits. Keep it streamlined: one
tap from opening to playing, few visible settings.

**Work only in the GitHub repo** (`Durando-PF/estelar-pt`, branch `main`); fetch it fresh before
starting. Do not work from or push from any other copy, except a git worktree of this repo made for your task.

**Other agents may work at the same time** (other Claude chats, Codex). Follow **AGENTS.md**: your own worktree
and branch, the board `WORKING_NOW.md`, one task per branch, and its merge steps.

**Pre-release:** the owner is the only player so far. Don't spend effort on other players' old
saves; protect the owner's progress and keep the save rules (hard constraint 6).

## Hard constraints

1. **Preserve the working game.** Never rebuild from scratch. Do not change working
   gameplay unless the current milestone says so.
2. **No backend, paid API, account, framework migration or build step** unless the
   owner explicitly approves. The game must open by double-clicking `index.html`.
3. **No new runtime dependencies** beyond what exists (Google Fonts, with system
   fallbacks). Dev/test tools are fine if optional.
4. **Low-end PCs:** keep the `Gráficos: Leves` path working; no heavy per-frame work.
5. **Keyboard, Xbox controller and touch** must all work in every screen and mode. Phones play the Atirador
   upright (tap a word; UP) or sideways (drag to steer, ATIRAR, tap a word); Carga is sideways only; menus fit both.
6. **Saved progress is sacred.** Any save-format change needs a version bump *and* a
   migration from every earlier version, with a test. Never reset a save because
   its version is unknown — keep a backup copy instead.
7. **Content is data.** Sentences, nouns, frames, missions, ships and equipment live in
   data tables / content files. Adding a sentence must not require touching gameplay code.
8. **Language errors ≠ gameplay errors.** Only misunderstanding Portuguese may lower
   mastery. Bad aim, collisions while flying and (by default) timeouts are logged
   separately.
9. **Practical Brazilian Portuguese.** Everyday spoken forms first; flag formal or
   European variants. Every sentence needs a natural English translation.
10. **No real money, no pay-to-win, no artificial waiting, no upgrade that removes the
    need to understand Portuguese.**

## Hosting

The game is published with GitHub Pages from `Durando-PF/estelar-pt` (branch `main`, root) at
**https://patrickcharlesflynn.com/estelar-pt/**. Anything pushed to `main` goes live within
a minute, so run the tests before pushing. Pages lets browsers reuse files for 10 minutes; `js/fresh.js` reloads an open
game once when index.html or one of its scripts / styles changed, so phones get a push right away. The personal website (`Durando-PF/Durando-PF.github.io`)
links to it from its Game tab (`game.html`). Players' progress lives in their browser's
localStorage for this address; the save-compatibility rules above protect it.

## How to work (every milestone)

1. Inspect the relevant code first. 2. List dependencies and possible regressions.
3. Propose a focused plan and get approval. 4. Implement only that scope.
5. Run `python tests/run_all.py --changed` (must print ALL PASS) plus any new milestone tests (see Testing).
6. Play-test the existing shooter: menu, one campaign run, settings, dashboard,
   controller if available. 7. Update DEVELOPMENT_LOG.md (and ROADMAP.md status).
8. Commit with a descriptive message. One milestone per commit series; no unrelated features.

Avoid premature abstraction: extract a shared system only when a second mode needs it.

## Files

| File | Role |
|---|---|
| `index.html` | the game's markup; loads the styles and scripts below in order |
| `css/game.css` | all game styles (paths inside are relative to `css/`, e.g. `../art/…`) |
| `js/game/*.js` | the gameplay code, one file per section (see Code map). Plain scripts that share top-level names, so **load order matters**: a file may only *call* names from earlier files while it loads; inside functions any file's names are fine. Each file starts with `'use strict'`. |
| `content/shooter-pt.js` | Mode 1 content (pure data) → `window.ESTELAR_CONTENT.shooter` |
| `content/verbs-pt.js` | the Verbos world (V): persons, -ar / -er / -ir endings, verbs (irregulars list their forms), gap sentences `ITEMS` (verb, person, sentence, English; answer and tiles computed; ids never reused) → `window.ESTELAR_CONTENT.verbs`; "we" is always *a gente* (AG: `ag:1`, memory `vb:…:gente`; the *nós* form is only a wrong tile; `vb:…:nos` retired); memory items `vb:<ar\|er\|ir>:<person>` / `vb:<verb>:<person>` (the verb *ir*: `vb:verbo-ir:<person>`, as `vb:ir:` is the -ir group); ser or estar (Verbos 7, `USES`, items with `use`): `se:<quem\|jeito\|humor\|lugar>`, the question is which verb. Every sentence for a native check: `docs/V_VERBOS_FRASES.md`, written by `tools/make_verbos_frases.py` (run it after changing sentences). pt only |
| `content/nouns-pt.js` | the Coisas world (N, plan `docs/plans/N_NOUNS_PLAN.md`): nouns you can't picture. `NOUNS` (gender m / f / c = o / a, English, note), `TWINS` (gender words o / a, no / na, todo / toda…), gap sentences `ITEMS` (noun, sentence with `{_}` and the one `[gender word]`, 3 hand-picked wrong nouns `x` of the same gender, English; ids never reused) → `window.ESTELAR_CONTENT.nouns`; `genNoun` asks meaning (the noun is the gap) or, about 1 in 3, gender (the bracketed word vs its twin); memory items `sb:<noun>` (both kinds). A noun is either a Carga word or a Coisas noun, never both. Every new N noun and sentence for a native check: `docs/N_SUBSTANTIVOS_FRASES.md`, written by `tools/make_nouns_frases.py`. pt only |
| `content/possess-pt.js` | the De quem é? world (PO, plan `docs/plans/PO_DE_QUEM_PLAN.md`): possessives and pronouns after a preposition. Each sentence has a kind (A agreement, B after the thing, C before it, D question and answer, E after a preposition) that decides which wrong tiles can't also be right (`possWrong` in questions.js); its memory item is its `f` (`po:` / `pd:` / `pq:` / `pr:`); ids never reused → `window.ESTELAR_CONTENT.poss`; `genPoss`, Por quê? `possWhy`. Native check: `docs/PO_DE_QUEM_FRASES.md`, written by `tools/make_possess_frases.py`. pt only |
| `content/charge-pt.js`, `js/charge.js`, `js/game/charge.js` | weapon charging (CH, plan `docs/plans/CH_WEAPON_CHARGE_PLAN.md`; **only with `?dev`**, pt only): between questions of Verbos 1 Praticar / Revisar the English of a sentence shot earlier shows and the player types / dictates the Portuguese. Data (accepted answers, known mistakes) · pure checker `window.EstelarCharge` (ok / mistake / unknown) · screen `G.charge`, `chargeBreak`, `sess.gold` (gold shot), own memory `say:<id>` (never touches other memory, accuracy, stars). Native check: `docs/CARREGAR_FRASES.md` |
| `content/objects-pt.js` | Unidade 0 everyday objects (word, gender, English, emoji) and order templates → `window.ESTELAR_CONTENT.objects` |
| `content/trail.js` | trail units, steps, step types, stars, XP, ranks, grammar worlds `WORLDS` (W: picker order, units, groups, `soon`; ids never saved) (pure data) → `window.ESTELAR_CONTENT.trail`. Never rename a step id (saved in progress). |
| `content/hub.js` | hub places, one per game (id, `game`, icon, name, one-line rule, `status:'soon'`, art; `side:'<place>'` = a side game inside that place, not drawn, its stars count there: Carga) → `window.ESTELAR_CONTENT.hub`. A new place needs only a row. |
| `content/en.js` | direction `en` pack (Estelar: English, Portuguese speakers learning English) → `window.ESTELAR_PACKS.en`: `meta` (speech language, title), interface translations `ui` / `uiKeep` / `uiHtml`. Its content: `content/objects-en.js` (Carga words: English key, Portuguese `mean`, no articles), `trail-en.js` (cargo and grammar units, step ids `en-…`), `hub-en.js`, `shooter-en.js` (the English Shooter: engine `gaps`, written gap sentences with Portuguese `pt` / `why`; forms `<topic>:<word>`; Prática livre is pt only). Plan: `docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md`; design: `LEARNING_DESIGN_EN.md` |
| `js/direction.js` | picks the direction (`?lang=pt\|en`, not remembered; else localStorage `estelar_dir`, else `pt`) → `window.ESTELAR_DIR`, `window.ESTELAR_CONTENT`; `ESTELAR_PICK` (no choice and no save in either direction → the course picker `#s-lang`), `ESTELAR_SETDIR(d)` (remember, reload); loads before `js/save.js`, whose key is per direction (`estelar_pt_v1` / `estelar_en_v1`); export files carry `dir` and import refuses the other course's file |
| `js/hub.js` | hub markup (pure): places, Jogar, Painel / Configurações icons, landscape drawings `ART` → `window.EstelarHub`; index.html wires the clicks |
| `js/welcome.js` | the welcome (`#s-welcome`, **only with `?dev`**, pt, while Nave is in test): one line per game (Portuguese + English), then the ship's 12 decorations as a gift (nothing saved: all are free today). Once by itself on the first hub visit, then from the hub's ? button. Remembers only `estelar_welcome_pt_v1_dev` = seen (not progress); tests seed it as seen (`helpers.seed`) |
| `nave.html`, `nave-sector.html` (Navegação: the sector map, test only, nothing saved), `css/nave.css`, `content/nave.js`, `js/nave.js`, `js/nave-walk.js`, `js/nave-room.js`, `js/nave-save.js`, `art/ship/`, `tools/crew_cutout.py`, `tools/crew_doll.py` | Nave, the player's ship (slice 1, plan in `../ship-plan`; **only with `?dev`**, pt only): own page; data (rooms, things; ids are saved) · page (roof, rooms) · crew and doors (`window.EstelarWalk`: the commander (Patrick, id `leo`) and 2 crew (more join later), paper dolls: a suit (walking body) + a head → `art/ship/crew/<suit>-<head>.webp`, made by `tools/crew_doll.py` from the owner's pictures in `../ship-plan` (`tools/crew_cutout.py --sheet` makes a body; heads without a turnaround show their front every way); tap the chosen one's chip (✎) for their page: a new name and one of 10 heads, saved; the player picks who moves (face list, the person, 1-9, LB / RB; nobody at first); shortest way through the doors, doors open only for who walks through or while held by a tap; nothing saved) · decorating a room (`window.EstelarRoom`: drag, tap, keyboard, controller; kept inside the walls, 24 things a room) · its own save `estelar_ship_pt_v1` (`_dev`; format v3 = things at x, y in % of the room + the crew's names and heads; v1 = fixed spots, v2 = no crew: carried over), `window.EstelarShip`; the export file carries it as `ship`. It never reads or writes a game's save |
| `js/memory.js` | spaced repetition: `review` (interval rules; hinted right answers don't count), `known` (the one "known" rule), `factor` (how often an item appears), `seed` → `window.EstelarMemory` |
| `js/save.js` | versioned save, migrations, backups, attempt log → `window.EstelarSave` |
| `js/fresh.js` | after a push: once the page has loaded, asks the server (conditional requests) whether index.html or any same-site `<script>` / stylesheet changed and reloads once (never during a run, never from disk, at most once a minute) → `window.EstelarFresh`. Load it last; new script tags are covered automatically |
| `js/perf.js` | stutter probe (dev tool): does nothing unless the address has `?perf` or the hidden switch is on (5 taps on the Configurações title; for the Home Screen app); then times frames and shows the worst ones, the last taps and JavaScript errors (Copiar = text report) → `window.__perf` |
| `voice/` | recorded voice (generated, don't edit): `<hash>.mp3` per spoken line, `index.js` (`window.ESTELAR_VOICE`: which lines have one, its `lang` and folder), `lines.tsv` (hash → text, for people); English in `voice/en/` (`window.ESTELAR_VOICE_EN`). Made by `tools/make_voice.py` (pt: **Azure** `pt-BR-Thalita:DragonHDLatestNeural`, owner's free F0 Speech resource, key in the Windows user variables `AZURE_SPEECH_KEY` / `AZURE_SPEECH_REGION`, never in the repo; Azure records `--jobs` lines at once, default 4, ~0.85 s a line instead of ~3; `--rate R` caps requests a minute, default no cap; a 429 pauses every worker; the run ends with where the time went; `--lang en --models <kokoro folder>`: free offline **Kokoro** `af_heart` (add `--gpu` and run it with the CUDA venv `../tools-scratch/cudavenv/Scripts/python.exe` for ~3x speed on the owner's NVIDIA laptop; setup at the top of make_voice.py); light ship-AI effect `ia` on both; Piper + `comando` still possible); audio.js plays the set whose `lang` matches the pack's `meta.speech`. **After adding or changing content, run it** for each language (`test_voice.py` fails until you do) |
| `art/` | picture art (WebP): `art/hub/` (places, pedestals, logo, icons, hangar), `art/map/` (step nodes, planets, ship), `art/play/` (play-screen objects; made by the dev tool `tools/make_play_art.py` from the painted source art in `../assets`). Named from the content files (`img`) or `PLAYART` in render.js; a missing picture falls back to the vector drawing |
| `manifest.webmanifest`, `icons/` | Add-to-Home-Screen app (full screen, any orientation since UP: the Atirador plays upright) |
| `tests/` | Playwright tests; `python tests/run_all.py --changed` |
| `tools/inspector.py` | codebase inspector (dev tool, Python standard library; Node optional): `python tools/inspector.py` (~1 s) prints ERRORS (block a push: a name defined twice across the shared-scope scripts, a duplicate object key, a missing file, a voice entry without its mp3, no `'use strict'`, `console.log` / `eval`, unbalanced brackets, content step / sentence ids reused) and WARNINGS (unused names and settings, repeated code, unused CSS / art / recordings, listeners never removed, long functions, step ids gone from the git history of `content/trail*.js`, CLAUDE.md vs the files); `-v` lists everything, `--json` for tools. `ALLOW` at its top = names it can't see used (say why). `tests/test_inspect.py` runs it and fails on ERRORS only. Last human audit built on it: `docs/audits/AUDIT_2026-12-02.md` |

Never read `ST.mode` directly in play code: use `MODE()` (a step may override it for one run).

Plain `<script src>` files, no modules or bundler, so the game still opens from disk.

## Code map (js/game/, in load order)

Files: `util.js` (helpers `$`, `pick`, `esc`, `today`, `IS_TOUCH`…) → `grammar.js` (GRAMMAR DATA) → `learner.js`
(STORAGE + LEARNER) → `trail.js` (TRAIL) → `questions.js` → `audio.js` (AUDIO + SPEECH) → `input.js` →
`state.js` (GAME STATE) → `panel.js` → `render.js` (UPDATE + RENDER + main loop) → `screens.js` (LAYOUT / SCREENS;
last, so it starts the game and sets `window.__estelar`). Each section keeps its banner comment.

| Section (search for the banner comment) | What it holds |
|---|---|
| `GRAMMAR DATA` | reads the content tables; contraction function `C`, derived `FORMS` |
| `STORAGE` | loads via `EstelarSave.load`, `save()`, per-form stats `fs()` |
| `LEARNER` | Leitner-style boxes (hint tiers, campaign), `weight` (× memory factor), `pickForm` (round caps: no item twice in a row, `roundCap`, each pool word once), `record` (updates `forms[k].m`; `q.hinted` answers don't count toward memory), unlocking |
| `TRAIL` | units/steps from trail.js (nothing locked), worlds (W: `WORLDS`, `unit.world` / `unit.group`, `worldOf`; a side station is in its host's world), `recommend()` / `nextStep()` (what Jogar starts; `sideTurn()`: a Carga station every `RECOMMEND.sideEvery` grammar runs), `stepPool`, `completeStep` (stars, XP), `rankOf`, per-run config `CFG()` / `MODE()` |
| `QUESTION GENERATION` | `genGap` / `genScene` (engine `gaps`, direction en: written gap sentences; orders in zones or to name-tagged objects), `genComp` (fill the gap), `genDem`/`genColor`/`genPara` (instructions; with `genScene`, not asked since the Atirador went words only, kept for Estação), `genObj` (Carga bubbles; object keys `v:<word>`; K1: each order is a grab or a shoot, `ORDERS[].act`, `CFG().verbs`; K2: about one in three names a colour, `CFG().colors`, `OCOL` / `colPhrase` in grammar.js), `makeQuestion` |
| `AUDIO` / `SPEECH` | WebAudio SFX + music; recorded voice first (`speak(list,f)` → `recPlan` / `recPlay`; f = `SLOW` 0.7 for 🐢 `replay(true)`: one reused `<audio>`, comp halves with a pause; `voiceKey` / `vHash` name the files; `ST.rec` 0 = a device voice chosen; `stopVoice`; `recUnlock` in the run's first tap), else Web Speech pt-BR TTS (`ttsSpeak`); `queueHush` (silent keep-alive after each spoken sentence during a run, against the iPhone freeze when speech ends); `primeSpeech` (in the run's first tap); Ouvir safety net `textHidden` / `watchSpeech` (no `onstart` in ~2 s → text shows) / `revealText` (Mostrar texto) |
| `INPUT` | keyboard, touch (a tap on a word tile shoots it: `tapShoot` / `tileAt` in render.js; drag steering `TP`: `startDrag`/`moveDrag`/`endDrag`, also from the black bars; ATIRAR button), gamepad polling, menu navigation |
| `GAME STATE` | run/session lifecycle; cargo bubble `STREAM` (`streamStart`/`streamTick`/`streamOrder`/`bounce`; K2 `bubbleColor` / `isTarget`: colour bubbles, target + same-object decoy); K1/K2 `recordVerb` / `recordColor` (learner.js: items `cmd:<act>` / `cor:<colour>`, never the noun); `classifyMiss` (language / action / aim), `logAttempt`, `answer`/`resolve`/`wrong`, `isVariant` (este ↔ esse, E12) (each question records once: `q.recorded`); `objShot`, write screen `openWrite`/`gradeWrite`/`writeSubmit`/`closeWrite`; end of a run `endRun`: one simple screen per result (`#s-summary` `data-kind` pass / fail / unit / free): headline, firsts line, stars, `rewardXP` / `countXP`, two numbers, missed-word tags; the big `#sumgo` presses `#next` / `#again` / `#totrail` (`dataset.for`); `sumDetails` = Ver detalhes |
| `PANEL / HUD` | question panel, English "Por quê?" explainer |
| `UPDATE` / `RENDER` | per-frame logic and canvas drawing; PLAY PICTURES (`PLAYART` picture per object kind, a noun's `img` wins; `sprite` bakes each picture once per colour × quality: colour words tinted + glow, Leves smaller with an outline; `prepPics` from `buildObjs`; `drawPic`, else the vector drawing in `drawObj`); word tiles `drawTile` (painted frames, 9-slice `frameTile` at the tile's own width, one colour per word; UP upright: `UP()`, `placeTiles` (one column between the panel's real bottom and the fixed ship), `shootAt`, keyboard / controller highlight `upSel` / `G.sel`; `markRoots` / `tileText`: the letters all tiles share dull, the differing ones bright in the tile's colour); backdrop `bakeBg` (painted nebula + far planet, baked). Hit radii stay `BASER` (word tiles: `o.rw` wide) |
| `LAYOUT / SCREENS` | hub `renderHub()` (places open `openMap(game)`, the Atirador opens the world picker; "em breve" places start nothing), world picker `#s-worlds` (W2: `renderWorlds`, `worldStats`, `worldPic`; a card → `openWorld(id)`; the trail's ◂ `#homebtn` → picker → hub), `mapGame` (the open map's game; `recommend(game)` / `nextStep(game)` / `playRecommended(game)` stay in it; runs return to it via `runGame()`), `placeOf(game)` / `gameTag` (step card and run label name the game), `setPlaying()` (play mode: no browser gestures, no page-wide touchmove listener; set by `showScreen`), `fit()` scaling (landscape 1280x720 stage; portrait: the 560-wide box for menus and upright play, `W` / `H` follow, `SAFE` insets), turning mid-run `relayoutRun` (pause, re-place), rotate prompt for Carga only (`needLandscape`), trail for one game, one unit at a time (H2: `mapUnit` (session only, never saved), `unitLayout(unit)`, `renderTrail(dir)`, `focalStep`, `showUnit` / `stepUnit` (‹ ›, ← →, PageUp/Down, LB/RB, D-pad ← →, sideways swipe, Próxima; within the world: `trailUnits`; a world's last unit offers `nextWorld`), header = the world's name, unit card group line `#ugroup`, `moveShip` (beside the focused step, column scrolls vertically), header ◂ / name / ⚙ only, progress panel `#tprog` (rank, XP, stars, Revisão; side panel in landscape, one line in portrait; no Jogar on the trail: the glowing step is next), the unit picture / ship open the unit's next step `openUnit`, each unit's own road (P1: `ROAD_SHAPES` wave / zig / swing / arc by its place in its game, `roadPiece`, road colour = `look.color`, asteroids), the unit's planet on the road after the last step (`planetHTML`, `data-planet` → `openUnit`), Carga side stations beside the Atirador trail (CS: `mapSide` session only, `sideHTML`, `openSide` / `closeSide`; data `side` in trail.js → `unit.host` / `unit.sides`), touch tap tolerance `stepAt`, Jogar `playRecommended`) + step card, menus, dashboard, settings, export / import |

**Developer mode:** add `?dev` to the address (not remembered; `js/direction.js` → `window.ESTELAR_DEV`). It plays a separate test save (`estelar_pt_v1_dev` / `estelar_en_v1_dev`, js/save.js), shows a DEV badge, and the step card gets ⚡ Passo feito (3 stars without playing, shown with the real reward screen: `devRun`), ⚡ Unidade feita (ends on Unidade completa) and ⚡ Apagar teste (wipes the test save only). For checking the trail, Jogar and side turns without playing whole units; memory (known / due words) is not touched.

`window.__estelar` exposes internals for tests. Keep it working. `simSpeed` (render.js `SIMX`) is test-only: game
updates per frame, 1 unless a test sets it.

## Testing

Setup once: `pip install playwright && python -m playwright install chromium`. The owner often waits while tests
run, so keep test time short:

`run_all.py` with no choice only prints its help: you must say how much to test.

1. **Usual, before handing back or pushing:** `python tests/run_all.py --changed`. It picks the tests for the files
   changed since origin/main. Looks only (css, art, docs, .md): just the smoke test (seconds). While working you may
   also name files: `python tests/run_all.py trail hub` (words match file names).
2. **Full suite, `--full`: only for big or risky changes** (save format, scoring or learning, shared code used by
   many screens, a merge with code conflicts), and tell the owner first (owner, 2026-12-04: no full runs for
   cosmetic changes). 1-2 min, 4 files at a time at low priority; run it in the background.
   `--quick` (~30 s) is the middle step when unsure.
3. **After a failure:** fix it and rerun **only the failing file**. Never rerun everything after every fix, and
   don't run tests before and after a change "to compare".
5. **The inspector:** `python tools/inspector.py` (~1 s, no browser) after removing or renaming code, content ids or
   pictures, and at the end of every milestone: fix its ERRORS (the suite fails on them via `test_inspect.py`); read
   the WARNINGS and fix the ones your slice caused (a name you left unused, CSS for markup you removed). Don't chase
   old warnings inside an unrelated slice; they belong in the next audit.

How the tests stay fast (keep it that way when adding tests): `tests/helpers.py` starts one browser per file and a new
page per case (`game_page()`; `game_page(viewport=..., is_mobile=True)` or `context(...)` for phones), with
localStorage reset before the game loads; no new browser, no reload. Wait for what you check, never a fixed sleep:
`wait_until(page, "<js condition>")` (returns False on timeout; the check after it reports), `pad_tap(page, i)` for
controller buttons (frames, not ms), `game_wait(page, secs)` to let game time pass. Tests that play whole runs set
`window.__estelar.simSpeed = 8` (8 game updates per frame; same game time, ~8x less waiting; always 1 in normal play)
and set it back to 1. A file over ~30 s gets split (`test_trail_more.py`, `test_mobile_touch.py`); `run_all.py` finds
every `test_*.py` by itself; add a slow new file's time to `TIMES` so it starts early. `-j 1` runs files one at a time; all 19 at once also passes.
Don't time or judge the suite while `tools/make_voice.py` is running: it shares the machine.

- `smoke_test.py` — page loads, all levels start, ~3,400 generated questions well formed.
- `test_inspect.py` — `tools/inspector.py` finds no blocking error (no browser, ~1 s; its warnings never fail).
- `test_content.py` — every noun/form/template in the content files (shooter + trail) is valid and usable.
- `test_save.py` — v1/v2/v3 → v4 migrations are lossless; unreadable/newer saves are backed up and never overwritten (the session saves nothing, says so once; Apagar progresso ends it); a failed write shows one toast and never crashes; Apagar progresso and import keep a copy first (no copy, nothing replaced); newest 2 backups per label.
- `test_errors.py` — miss classification rules + in-game wrong answer and bump.
- `test_mobile.py` — iPhone/Android sizes: stage fits, portrait trail and menus, rotate prompt, drag, ATIRAR, tap to continue.
- `test_mobile_touch.py` — desktop has no touch controls, iPhone Safari hint (play from the icon, backups), play mode (no browser gestures during play, drag from the black bars, Por quê? still scrolls), trail taps (touch tolerance near step circles; the unit's picture opens its step).
- `test_tile_roots.py` — look-alike word tiles: shared letters dull, differing letters bright (split, plain cases, a real question, Leves).
- `test_upright.py` — UP, the Atirador upright (iPhone 15 / SE / Pro Max, Android): 560 x screen-height stage, word tiles in a column with no overlap (each other, the panel after feedback, the ship), HUD buttons apart, tap only (wrong / right, a drag doesn't move, shot time like sideways), keyboard / controller highlight, Carga still Gire o celular, turning mid-run pauses and re-places, upright backdrop.
- `test_upright_more.py` — UP2: every Atirador step type upright (Aprender, Praticar, Ouvir, Chefe, Revisar, campanha, pontos fracos, English), a whole step by taps to the summary, summary / Unidade completa / pause / Por quê? fit upright, toasts off the question, Tela cheia on the pause screen upright.
- `test_tap_words.py` — touch: a tap on a word tile shoots it (wrong → retry, right → resolved, beside the plate counts, a double tap is one shot, nothing before the question is open), a drag elsewhere still steers.
- `test_ios_bugs.py` — the black strip (installed iOS app upright, faked sizes: `strippedHeight`); page hidden (phone locked) pauses the run, stops the voice and suspends the music; back: music from now, run stays paused; Por quê? opens one box and nothing reopens it right after Got it.
- `test_trail.py` — trail: one unit at a time (opens on the recommended / last-run unit; ‹ › / ← → / PageUp/Down / LB RB / D-pad / swipe / Próxima change unit; ✓, unit stars, progress bar; Leves: no slide; finishing a unit: "Unidade completa!" on the summary and once on the trail card), step runs, stars, XP, everything open, step settings (Ouvir stays listening-only with recordings and no device voice), keyboard/gamepad.
- `test_trail_more.py` — trail, part 2: export/import, backup reminder, unit picture / ship open the next step (no circle covered), recommendation / Jogar (total due, units after the last one first, known = memory), v4 saves untouched.
- `test_objects.py` — cargo units: bubble stream, destroy → write, grading, keyboard/controller/touch writing.
- `test_memory.py` — spaced repetition rules (fake clock), hinted answers don't count, "known" = one real review, Dominado toast follows memory, item frequency, Revisão de hoje, dashboard.
- `test_reward.py` — varied paths and rewards (P): each unit its own road shape and colour, the planet on the road after the last step (opens the next step, glows when complete), asteroids / mascot / planet never cover a step; after a step: stars pop, +XP counts up, rank bar fills, firsts (first star, first ★★★, new rank), Leves at once; finishing a unit: Unidade completa on the one end screen, only with a star, not again on a replay; the end screen's big button and focus for each result, Ver detalhes, fit without scrolling (phones upright / sideways, desktop, pt / en); dev ⚡ buttons.
- `test_verbs.py` — Carga verbs (K1): grab orders = fly into it, shoot orders = ATIRAR (Aprender / Escrever grab only, Praticar on mixed); the wrong verb is recorded on `cmd:grab` / `cmd:shoot`, never on the noun, and is a miss for the run; drifting bubbles bounce; a wrong bubble shot is a noun mistake; feedback and Por quê? name the verb; the first shoot order line once; en. K2 colours: orders agree (o carro vermelho / a casa vermelha / azul), Praticar fills bubbles with colours and brings the same object in another colour, a wrong colour is recorded on `cor:<colour>` only, Por quê? explains the agreement; en.
- `test_replay.py` — answer screen and voice: Carga never shows the English word before the answer (Aprender too); after a right answer the sentence, its translation and the read-aloud (the Carga stream waits ~2 s; Só texto doesn't); 🐢 slow replay (V, Back, the 🐢 button, the pause screen) at 0.7x with the pitch kept, device voice too, both games; en.
- `test_variety.py` — variety in a round: many simulated rounds (fresh save, words missed) in Carga and Atirador steps: no item twice in a row, at most 2–3 times in 8 (`roundCap`, retests count), every pool word once when the pool fits; a real Aprender round played; no Carga meaning before the answer (both courses).
- `test_charge.py` — weapon charging (CH): checker answers, opens only between questions for a sentence shot earlier, gold shot, no credit for Help / retry / unknown / skip, own memory once per real day, changed sentences, keyboard / controller / touch, phone keyboard, pause, nothing without `?dev` or in en.
- `test_nave.py` — Nave: card only with `?dev`, the welcome (once, ? button, gift, keys, controller, phones), dragging in and around (mouse, finger), walls, taking away, reload, v1 → v2, two tabs, full storage, refused saves kept, export / import, keyboard, controller, phone sizes; the crew member reaches every room only through doors, doors open and shut, held doors, reduced motion.
- `test_dev.py` — developer mode (`?dev`): its own test save (the real save never changes), DEV badge, step card ⚡ Passo feito / Unidade feita (3 stars, no play) / Apagar teste; nothing of it without `?dev`; en too.
- `test_side.py` — Carga side stations (CS): Jogar's side turn (after 3 grammar runs, the station beside a unit reached; new players start with Unidade 1), upright Carga (card line, Gire o celular with Voltar), no Carga hub place, Carga stars counted in the Atirador, a Carga player lands beside their station; each cargo unit beside its grammar unit on the Atirador trail (both courses), placed without covering a step (desktop, iPhone upright / landscape), its stars, opens the cargo unit's steps, ◂ / Esc / B / ← / LB back, ← → skip it, ↓ reaches it, a Carga run returns to it.
- `test_nouns.py` — the Coisas world (N): every noun has a gender and English and isn't a Carga word; every sentence one gap, a gender word with a twin (none for o / a nouns), no gender giveaway next to the gap, 3 wrong nouns of the same gender; genNoun questions (meaning: 3 tiles in Aprender, 4 in the boss; gender: 2 tiles), hints, Por quê?, memory on `sb:` only, pools stay in their world, Jogar reaches Coisas 1 after the A1 units, a step by taps upright and sideways, save untouched.
- `test_possess.py` — the De quem é? world (PO): one right answer per gap by kind, genPoss questions and Por quê?, memory on one item, pools and Jogar order, every step type by taps upright and sideways.
- `test_variety_more.py` — variety rules for N's bigger pools: a 21-word Carga station, the Coisas steps, a pool of every Carga word.
- `test_verbos.py` — the Verbos world (V): every verb sentence has one right tile (subject before the gap, matching the person, four different real forms), genVerb questions, hints, Por quê?, memory on the verb form only, Revisar / Chefe pools stay in their world, a step by taps upright and sideways, save untouched.
- `test_worlds.py` — grammar worlds (W): `WORLDS` in both courses, a station in its host's world, the unit screen stays in its world (header, group, count, arrows stop at the ends, next-world card), Jogar across worlds, the end screen's Próximo stays in the run's world (world's end: Mundos ▸; a Carga station's end: Voltar: its unit ▸), save untouched; the world picker (cards, level range, stars, current world marked and focused, "em breve" starts nothing, a card opens its world, ◂ / Esc / B trail → picker → hub, keyboard / controller / touch, iPhone upright / sideways, Leves, en).
- `test_hub.py` — hub (H3a): home screen, places from data in order, Estação "em breve" starts nothing, each place opens only its game's map (the Atirador through the world picker), Início / Esc / B back, Painel and Configurações, one-tap Jogar names the game, runs return to their game's map, step cards name their game, a new place in the data shows, keyboard / controller / touch, iPhone fit, animations off in Leves and reduced motion, v4 saves untouched.
- `test_settings.py` — H4 streamline: Configurações up front (Curso, modo, voz, fala, som, música, backup, Como jogar) and "Mais opções" (mouse, keyboard, controller, touch; iPhone upright / sideways; never remembered), every saved value kept and the hidden Perguntas por rodada still used, Prática livre trimmed (campaign / level select only with `?dev`), its summary button only after its runs, a campaign player's stats kept, en translated.
- `test_fresh.py` — fresh files after a push: nothing from disk; over http (fake host) covers index.html + own scripts / styles (not fonts), no reload when nothing changed, one reload when a file changed, not twice a minute, never during a run.
- `test_voice.py` — every line the game can say has a recording (`tests/voice_lines.py` lists them from the real generators), recordings play (comp halves with a pause), fall back to the device voice (no recording, failed file, device voice chosen), stop, and the Voz menu offers Gravada first; the same for English (`?lang=en`, `voice/en/`).
- `test_listen.py` — Ouvir can't get you stuck: a voice that never starts shows the text with a note, the run's first tap speaks or primes speech (a recorded first line still primes the device voice), touch / keyboard / controller hints, the first-time line, Mostrar texto (button, T, LB) counts like a hint; este ↔ esse is a `variant` (right for the run, no memory change), aquele still wrong.
- `test_art.py` — every picture named in the content / code exists and loads; missing pictures fall back to the vector drawing or text; node pictures leave the step hit boxes unchanged; Leves turns off the glows.
- `test_perf.py` — the `?perf` probe: inert without it; with it, slow frames, saves, new bubbles, first-time pictures and voice timing are attributed and the game still plays; the hidden switch turns it on and off; tap trace and errors in the report.
- `test_directions.py` — directions (L1): default pt with its old key; `?lang=en` uses its own save and never changes the pt save; both kept when switching; unknown values fall back to pt; saved choice honoured, `?lang` wins. L2: every screen in en has its interface text translated (borrowed pt content allowed); pt runs no translation. L3: en Carga content is valid, plays in English (word alone, Portuguese hints and Por quê?, en-US speech, no recordings), no pt grammar on its dashboard; pt Carga, speech and dashboard unchanged. L4–L5: en gap content follows the rules (one gap, valid options, `pt` / `why`, unique ids), every en Shooter step makes good gap and scene questions (zones, name tags), Portuguese Por quê?; pt engine unchanged. L6: a new player gets the course picker (keyboard focus), a save means no picker, Configurações → Curso switches and back with the pt save byte-identical, backups import only into their own course. Tests start with `estelar_dir = pt` set (`helpers.py`), as an existing player.
- `test_consistency.py` — the shooter says what to do and shows what it says: no gap sentence orders the opposite of shooting, gap answers are word pods with "Complete a frase"; the order generators (kept for Estação): zone labels in the target's gender, action cue, base drawing; en labels translated; words only: every Atirador question in both courses is a gap with word tiles, whatever the old orders setting, Ouvir too.
- `test_play_art.py` — play-screen pictures: every one named exists and loads, every kind (and the player ship) is drawn from its picture, gap answers are word tiles (painted frame, a different colour per word, no object picture; a shot near a tile's edge hits it), the backdrop is baked (Leves at half size), nouns use their own, missing pictures fall back to the vector drawing (a run still plays), hit radii unchanged, the four colour words tint correctly and neutral objects don't, Leves sprites smaller, no shadow / filter on the game canvas, en too.

When changing the save format: bump `CURRENT` in `js/save.js`, add a `MIGRATIONS` step,
and add a fixture of the previous version to `test_save.py`.
