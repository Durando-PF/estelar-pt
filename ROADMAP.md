# ROADMAP.md — milestones, dependencies, priorities

Status: ✅ done · 🔜 next · ⏳ later. Each milestone ends with tests passing,
the shooter play-tested, DEVELOPMENT_LOG.md updated and a Git commit.

## M0 — Baseline and documentation ✅
- Git repo with the working game committed untouched (tag `v1.0-baseline`).
- CLAUDE.md, GAME_DESIGN.md, LEARNING_DESIGN.md, ROADMAP.md, DEVELOPMENT_LOG.md.
- `tests/smoke_test.py` passing.

## M1 — Foundation, no gameplay changes ✅
Goal: make the game safe to extend. The shooter must look and play the same.
- **Save v2 + migration.** v1 saves migrate losslessly; unknown/newer versions are
  backed up (not wiped). Profile gets room for modes, player progression, settings.
- **Attempt log.** Each answer records: form, item/frame id, mode, modality
  (text / audio / both), error type (language / action / aim / timeout / skip),
  decision time, timestamp. Bounded size.
- **Error separation.** Stray-fire and fly-over hits become `aim` (don't touch mastery);
  timeouts become `timeout`. *This is the one small, deliberate behaviour change.*
- **Content out of code.** Move grammar tables to `content/shooter-pt.js`, loaded by a
  plain `<script>` tag (still no build, still opens from disk).
- **Tests:** smoke test still passes; new save-migration test; content validation test
  (every noun used exists, every frame produces ≥ 1 valid question).
Acceptance: an existing v1 save loads with identical dashboard numbers; a stray shot no
longer lowers a form's box; all tests pass; game opens from `index.html` by double-click.

## M1.5 — Mobile ✅
- Stage fits any phone; landscape play with drag-to-steer + ATIRAR button, ⏸ 🔊 ⛶ buttons,
  tap to continue, Pular button after a miss. Portrait: menus re-flow; play shows "Gire o celular".
- Add to Home Screen (manifest, icons, iOS meta) for full screen; Android full screen + landscape lock.
- `tests/test_mobile.py` (iPhone + Android sizes). Keyboard and controller unchanged.

## Direction (updated 2026-11-27, design discussion with the owner)

**What it is:** fun, repeatable grammar practice for anyone learning Brazilian Portuguese, A1–B1 first
(B2 later). A supplement to Duolingo and in-person classes, not a course: no lessons, no full curriculum.
**Target:** iPhone, as a web / Home Screen app at no cost (a native wrapper later; needs a Mac and Apple's
yearly fee). Desktop, keyboard and controller keep working.
**Shape:** a StarCraft-style **hub** (each game is a place in space) with one big **Jogar** button; a
**free-planet map** (one planet per grammar topic, distance = level, no locks); a small lineup of games,
each built around one way of using language. Details: GAME_DESIGN.md. Coverage: LEARNING_DESIGN.md.
This replaces the trail-of-locked-units direction (A) and the old minigame list (C Navigation, D Comms,
E Cargo run, F Battle replay).

## Order (updated 2026-12-01)

Done: M2 → H1 → M3 → H3a → V1 → H2 → L → CS → K → P → UP → W → V → H4 → N1 → N2 → N3 → PO.
**Next: N4–N8 (nouns toward ~1,000, each batch its own go-ahead)
→ C1 (Estação prototype) → H3b (Estação on the hub) → C2–C7 (Estação rungs) → R → T → AL**,
then B (Shooter+).

- **Improve the first game before adding more games (owner, 2026-12-01).** The Atirador gets deeper first (grammar
  worlds, verbs, nouns, possessives); C1 (Estação) moves after that work. **"New learning games before polish" (Priorities 4)
  is paused while the first game gets deeper.**
- **Worlds are split by kind of grammar, not by level (owner, 2026-12-01).** Each world runs A1 → A2 → B1 inside,
  with level badges on its units. Today's `SECTORS` (four worlds by look only) give way to grammar worlds (W).
- **Art (owner, 2026-12-01):** keep emoji; paint a picture only where an emoji is missing, misleading or looks very
  different across devices.
- **Nouns (owner, 2026-12-01):** about 1,000 of the most common nouns eventually (N), from an openly licensed frequency
  list (licence checked).
- **H4 yes (owner, 2026-12-01):** developer mode `?dev` now covers the testing shortcuts, so Prática livre can be trimmed.
- S (shooter content) is split: verbs and ser / estar go to V, possessives to PO.

- Atirador = words only (owner, 2026-12-01): every shooter question is a gap with word tiles; orders (which object,
  by distance / colour / name tag) belong to Estação, so C1–C2 also bring back that practice. The order generators
  stay in `js/game/questions.js` for it. **Changed by K (owner, 2026-12-01):** Carga orders now test the verb (grab /
  shoot) and colours; positions (distance, "to the left of") stay with Estação.
- UP added and put before C1 (owner, 2026-12-01): the Atirador must play with the phone upright (sideways-only is
  frustrating); landscape and desktop unchanged, Carga stays landscape-only. Plan: `docs/plans/UP_UPRIGHT_ATIRADOR_PLAN.md`.
- K ✅ (owner, 2026-12-01): Carga orders mean something: verbs and colours. See the K section below.
- P ✅ (owner, 2026-12-01): varied unit paths, the planet on the road, a reward moment after each step and a full-screen
  Unidade completa (DEVELOPMENT_LOG). Developer mode `?dev` for testing without playing.
- CS added and put before C1 (owner, 2026-12-01): Carga stops being a hub place and becomes the Atirador's side game;
  its units sit beside the grammar units they go with, optional, still with stars. Carga's gameplay doesn't change
  (no tap-to-answer: getting round the wrong bubbles is part of the skill). Plan: `docs/plans/CS_CARGA_SIDE_PLAN.md`.
- L added and put before C1 (owner, 2026-11-30): a second direction for Portuguese speakers learning English, same
  address and code. Plan: `docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md`; learning design: `LEARNING_DESIGN_EN.md`.

- H2 moved ahead of C1 and changed shape (owner, 2026-11-30, from a mockup): instead of a free-planet map, one
  unit at a time with its steps going down the screen and a progress panel at the side. Plan:
  `docs/plans/H2_UNIT_SCREEN_PLAN.md`. H4 still comes after C1.
- H3a moved ahead of C1 (owner, 2026-11-29): in play-testing, the mixed trail made it unclear which game a
  step starts (Atirador and Carga side by side, nothing saying which is which). C1 also needs a door into the
  game. This reverses the 2026-11-28 "C1 before H2–H4" order for this one thin slice only; H2 and H4 still
  come after C1.
- C1 also comes before S (owner, 2026-11-27): "is following shouted orders fun?" is the biggest open question,
  and S is cheap content that can wait. If C1 disappoints, R (Reflexo) moves up and C2–C7 wait.
- Approved: M2, H1–H4, S, C. R, T and AL are promising, confirmed one at a time after the previous game is
  play-tested. R moves up if the Estação prototype (C1) disappoints; T and AL may swap.
- B (Shooter+) comes after C: new learning games before polish. B's hangar unlocks may come earlier only if
  motivation needs it.
- Every milestone: thin slice, tests pass, play-tested (on an iPhone where it touches touch or layout),
  DEVELOPMENT_LOG updated, committed. All work happens on the GitHub repo (`main`); no other working copies.

## A — Trail ✅
- **Trail screen** (new home screen): units as a winding path of step nodes; locked / open / done
  with 0–3 stars; tap or controller to start a step. Works on desktop, controller and phone.
- **Units from the existing 8 levels**, defined as data (`content/trail.js`), ~5 steps each:
  Aprender (easy, hints) · Praticar · Ouvir (spoken only, no text) · Revisar (weakest words incl.
  earlier units) · Chefe (harder, no hints). Each step is a short run (8–12 questions) of the shooter.
- **Stars**: finish a step with ≥ 70 % first-try accuracy → 1 star, ≥ 85 % → 2, ≥ 95 % → 3. Next step
  opens on completion; any step can be replayed. Next unit opens when the boss step is passed
  (no skipping ahead by repeating easy steps).
- **Player progression**: XP from first-try correct answers (less from already-mastered words),
  rank Cadete → Comandante shown on the trail.
- **Free practice** (today's level select, custom structures, weak points, dashboard) stays,
  one tap away under "Prática livre".
- **Export / import progress** (download a file, restore from a file) — backup and moving
  between devices.
- **Save v3** with trail progress; v2 migrates losslessly; units already unlocked in the
  campaign open on the trail. Test with a v2 fixture.
Acceptance: a new player starts on the trail, finishes unit 1's first step in under 3 minutes,
earns stars and XP, and sees the next step open; an existing save keeps all stats and opens the
right units; export → import round-trips; all tests pass on desktop and phone emulation.

## A2 — Unidade 0: Carga perdida ✅
Everyday objects (idea from Fran: carro, casa, dinheiro, roupa…) kept in the space theme: lost cargo floating
in bubbles. *Pegue o carro!* → fly into the right bubble; other bubbles can be shot freely; shooting the right
one destroys it and you must **write its name with o / a** (typing, or tiles on controller / phone) to rebuild it.
Steps: Aprender ×3 · Praticar · Ouvir · Escrever · Chefe. 16 words in `content/objects-pt.js`.
New players start here; it locks nothing (unit 1 stays open). The writing screen is the seed of D (Comms).

## A3 — Stream, more words, memory ✅
Continuous bubble stream (up to 12), 68 words in three cargo units on the trail (Unidade 0, Carga 2 after
unit 2, Carga 3 after unit 4), spaced repetition for every word and form (`js/memory.js`, save v4),
Revisão de hoje, memory on the dashboard. (Brings the "Smart review" item forward.)

## A4 — Space map trail ✅
The trail drawn as a scrolling space map: sectors, planets and stations, beacons on a lane, your ship, boss
motherships, hex fog over locked units (sector names and planet colours in `content/trail.js`).
Reworked by H2 (free planets, no lane, no fog); the art stays.

## M2 — Maintenance ✅
Briefed separately. Re-applies audit fixes that were made on an outdated copy and never reached `main`:
the *Não sei nada disso* note (saber de = to know about), *Se afaste* instead of *Afaste-se* (formal form kept
as a note), "believe" glosses (*Não acredito nisso / naquilo que ele disse*), the este / esse "Por quê?"
note (textbook rule; speech often uses *esse* for both), a visible one-time toast when a save fails, dead
code (`shootHeld`, `fpsAcc/fpsN`, `#fps`, the never-true pod branch, the `speechSynthesis` guard in
`endRun`), the duplicate `#toasts` div (there was only one). No gameplay or save-format change. Acceptance: all tests pass;
a forced `localStorage` write failure shows the toast once and play continues.

## M3 — Audit fixes (2026-11-28 audit) ✅ (closed 2026-11-29; the iPhone stalls stay an open issue, below)
From `AUDIT_2026-11-28.md` (project file) plus the owner's iPhone test. No save-format change expected.
- ✅ **N1:** a right answer given while a hint shows the answer's parts doesn't count toward an item leaving
  "learning"; "known" (what Jogar skips) needs at least one real, on-time review a day or more later.
- ✅ **N2:** memory is the one source of truth for "known" and "due"; the box model stays only for hint tiers
  and the campaign. Write the rule in LEARNING_DESIGN. The "Dominado ✓" toast follows memory.
- ✅ **N3:** the iPhone hint says to play from the Home Screen icon (Safari tabs may forget progress after a
  week away); the Painel shows "último backup: N dias", with a gentle reminder after 7 days.
- ✅ **N6:** Revisão is recommended on the total due count across both games; rule 3 prefers units after the
  last one played, then earlier ones.
- **iPhone stutter:** about 0.25 s pauses when collecting bubbles or moving fast (owner, real iPhone).
  Measure first (one save per answer is a suspect); fix the cause.
  ◐ Measured in Chromium (not reproduced; saving grows with the log); a `?perf` probe is live for the iPhone
  measurement. Owner's report (Firefox, iPhone): ~0.32 s stalls during drags with no script, save or speech work.
  Fix shipped: play mode (no browser gestures anywhere during play, no page-wide touchmove listener, drag from the
  black bars). Waiting for the owner's check from the Home Screen icon (hidden probe switch).
  Owner's app report: stalls no longer follow touches (rare, ~0.32 s, at order / answer moments); next test: Só texto
  (voice). Found on the way: Carga could never be started because the owner tapped the unit's satellite / label, which
  weren't tappable (only the step circles were). Fixed: unit picture, label card and ship open the unit's next step.
  (An earlier "iPhone tap bug" fix was a wrong diagnosis; its code is kept as tap tolerance.)
Acceptance: two hinted right answers never make a unit "known" (test); the toast and the Memória column
agree; the backup line shows; the stutter is gone on the owner's iPhone; all tests pass.
**Open issue (after M3):** rare ~0.32 s stalls remain at order / answer moments (no longer during drags).
Suspect: starting the voice. Owner's test: Só texto, Zerar, 2 min, Copiar; the fix is its own small job.
2026-11-29 report: 8 × ~0.32 s in 37 min, none at the voice's start, no script / save / finger; owner: "when more
bubbles are coming in". Probe now records new bubbles, first-time pictures, voice timing per freeze; next report decides the fix.
Second report: not pictures, not new bubbles; every freeze came 3.1–3.9 s after the voice started (≈ when it ends).
Só texto test: no freezes, so the voice ending was the cause. ✅ **Fixed 2026-11-29** by a silent keep-alive
sentence after each spoken one (`queueHush`); owner confirmed. Small open item: one ~0.33 s freeze at run start.
(Checked on the iPhone, not needed: the status bar doesn't cover the portrait header. The empty space
around the portrait map is left for H2.)

## H — Hub + unit screen (4 slices)

No save-format change is expected in H1–H4: locks, the recommendation and the layout are all derived from
data that is already saved (`trail.steps`, `forms`, memory, the log). If a slice turns out to need a saved
field, it bumps the version with a migration and a fixture, per CLAUDE.md. Every slice: keyboard, controller
and touch; menus fit a portrait phone; `Gráficos: Leves` and reduced motion (`prefers-reduced-motion`)
turn animations off.

### H1 — No locks + one recommended session ✅
Logic only, on today's A4 map.
- Every unit and step is open from the start; hex fog removed; the step card no longer says "locked".
  Bosses still give stars and XP but open nothing. Free-practice level select: all levels open.
- `S.unlocked` (campaign level) stays in the save, untouched, but no longer gates anything on the map.
- **Recommendation** (`recommend()`, one function, data-driven thresholds in `content/trail.js`):
  1) Revisão de hoje if enough items are due; 2) else the next unplayed step of the planet played most
  recently (from the log); 3) else the first planet in learning order with steps not yet passed. The
  recommended planet / step glows; a Jogar button in the map header starts it.
- Topics get a level badge in `content/trail.js` (`cefr: 'A1' | 'A2' | 'B1'`).
- Done 2026-11-28 with two owner changes: badges A1 = u0, u1–u6, c2, c3; A2 = u7, u8 (no B1 content yet);
  rule 3 skips units whose forms are all mastered or in memory.
Acceptance: a fresh save can start any step; an existing v4 save keeps every star, XP and memory value;
Jogar starts a sensible step for a new player, a player with due reviews and a mid-unit player;
`test_trail.py` gating tests replaced by "everything open" + recommendation tests; all tests pass.

### V1 — Art pass ✅ (2026-11-30)
Picture art from the owner's sprite sheets on the hub and the current map (`art/`), layout and saves unchanged;
vector drawings kept as fallbacks. H2 reuses the planets, node pedestals, ship and sector washes.

### H2 — Unit screen ✅ (slices 1–3, 2026-11-30; before C1) — plan: `docs/plans/H2_UNIT_SCREEN_PLAN.md`
Replaces the free-planet map idea below (owner's mockup, 2026-11-30). The hub stays as it is; each game's
trail shows **one unit at a time**: unit header (planet, title, level, stars, progress bar, ‹ › to change
unit), steps going down the screen (✓ and stars on played steps, the next one glows, the ship beside it),
a "Próxima" card for the next unit (never a lock). Slice 2: a progress panel (rank, XP, stars, Revisão de
hoje) in landscape. Slice 3 (optional): "Unidade completa!" and a mascot. No shop, gems, energy or chests.
No save change. Keyboard, controller, touch (swipe changes unit); Leves / reduced motion; iPhone fit.
Acceptance: in the plan.

Old H2 idea (dropped 2026-11-30, kept for the record):
- Rework A4's layout, keep its art.
- No lane, no beacons on a path. Planets placed by level: A1 close to home, A2 further, B1 at the frontier
  (the existing sector looks mark the bands). Each planet shows its name, level badge and total stars.
  Each game has its own map (H3a): Carga's stations are no longer mixed in with the grammar planets.
- Tap a planet → a planet panel with its steps (Aprender, Praticar, Ouvir, Revisar, Chefe…) and their stars;
  tap a step → today's step card. The recommended planet glows.
- Keyboard / D-pad move between planets by direction; A / Enter opens the panel, B / Esc closes.
  Portrait phone: the map becomes a list grouped by level.
- Empty bands (no B1 content yet) show the band, not fake planets.
- Portrait: use the whole screen (today's map is a narrow band with empty space above and below).
Acceptance: every planet and step reachable by mouse, touch, keyboard and controller; no planet cut off on
iPhone portrait or landscape; drawn once per visit (no per-frame map work); all tests pass.

### H3a — Choose your game ✅
A thin first slice of the hub, so it is always clear which game you are about to play.
- New home screen: three **places** from data (`content/hub.js`), each with its icon, name and one-line rule:
  **Atirador** (grammar: shoot the right word), **Carga** (words: fly into the object they ask for),
  **Estação** ("Em breve": tapping says so and starts nothing). A big **▶ Jogar** (the H1 recommendation,
  one tap) and small icons for Painel and Configurações. Landscape: places in space, vector style, gentle
  animation (off in Leves / reduced motion); portrait: a list. Sketch: https://claude.ai/artifact/Ur2qnXwbvyLZQj6DTsPDTK
- **Each place opens today's map showing only that game's units** (filter by `game` in trail.js; no new map).
  The map header gets "◂ Início" (Esc / B go back too) and names the game.
- **Every step card names its game** (icon, name, one-line rule), including steps Jogar starts.
- A finished or quit run returns to the map of the game it belongs to. Prática livre stays reachable.
- No save-format change; no gameplay change.
Acceptance: from opening to playing is one tap on Jogar; Atirador's map shows no Carga units and vice versa;
every step card names its game; a new place added to `content/hub.js` shows without code changes; keyboard,
controller and touch; nothing cut off on iPhone portrait or landscape; all tests pass.
Done 2026-11-29 (`content/hub.js`, `js/hub.js`, `tests/test_hub.py`). Also, so a map never sends you to another game:
a map's own Jogar plays that game's recommendation, and the summary's "next step" stays in the same game.

Superseded in part by CS (2026-12-01): Carga is no longer a hub place; its units are Atirador side stations.

### H3b — Estação on the hub ⏳ (after C1)
Estação's place opens the prototype instead of "Em breve". Anything else from the old H3 plan still missing.

### H3 (original plan, now split into H3a and H3b) ⏳
- New home screen: your ship in its **Hangar** (= the shooter games; opens the planet map), **Estação**
  shown as "Em breve", a big **Jogar** (the H1 recommendation, one tap), small icons for Painel and
  Configurações. Landscape: places in space; portrait: a list. Vector style, gentle animation (off in
  Leves / reduced motion). Sketch: https://claude.ai/artifact/Ur2qnXwbvyLZQj6DTsPDTK
- Places come from data (a short list in `content/trail.js` or a new `content/hub.js`), so Estação and
  later games are added without layout code.
- Prática livre stays reachable (from the Hangar's planet map or Painel), unchanged inside.
Acceptance: from opening the game to playing is one tap on Jogar; Estação can't be started and says so;
all screens work with the three input types and fit a portrait phone; all tests pass.

### H4 — Streamline ✅ (2026-12-02; proposal approved by the owner the same day) → next: N
- Configurações shows the few settings most players need (modo texto / áudio / ambos, voz, velocidade da
  fala, som, música); the rest sit behind "Mais opções". Saved values don't change.
- Prática livre trimmed: campaign and level select are hidden (the map replaces them); custom structures
  and weak points stay. Code kept; no save change.
Acceptance: no setting's saved value changes; a player who used campaign still has all stats; all tests pass.
Done: Configurações up front = Curso, Modo de prática, Voz, Velocidade da fala, Efeitos sonoros, Música, then Exportar /
Importar progresso and Como jogar (Como jogar used to be reachable only from Prática livre, and not at all in English);
"Mais opções" (open state never saved) = Ler a frase completa, Próxima pergunta, Velocidade do jogo, Pressão de tempo,
Controle por toque (touch screens; Carga and the phone sideways), Gráficos. Hidden (value kept and used, `?dev` shows it):
Perguntas por rodada (only Prática livre runs use it). Prática livre: Escolher estruturas, Treinar pontos fracos (campaign
and level select hidden, `?dev` shows them); it stays in Painel, and the summary offers it only after its own runs.
Tests: `test_settings.py`.

## L — Two directions: Estelar: Português / Estelar: English ✅

Plan and slices: `docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md`. The game speaks the language being learned; help
speaks the player's own. Each direction has its own save; direction pt (the owner's game) never changes.
- **L0** ✅ owner decisions (US English, same address, title per direction, a Brazilian friend checks the Portuguese,
  before C1); `LEARNING_DESIGN_EN.md`.
- **L1** ✅ direction plumbing: `content/en.js`, `js/direction.js` (`?lang=en`; else saved `estelar_dir`; else pt),
  separate save key `estelar_en_v1`, title per direction; the en pack borrows the pt parts it lacks for now.
- **L2** ✅ interface text: `content/en.js` `ui` table (original text → translation, `{n}` / `{s}` patterns) applied on
  screen by `js/direction.js` (text nodes + title / aria-label, a MutationObserver); help rewritten in Portuguese
  (`uiHtml`). Direction pt runs none of it. Left for later: the pt grammar's legend and explanations (L4), voice
  texts (L3).
- **L3** ✅ English Carga (first playable English, behind `?lang=en`): `content/objects-en.js` (68 words, Portuguese
  meanings), `trail-en.js` (3 cargo units, English step names), `hub-en.js` (Shooter / Station "coming soon"); the word
  is written alone (no article); speech in en-US (device voice; the pt recordings are pt only); Portuguese "Por quê?";
  dashboard and Prática livre show no pt grammar in en.
- **L4** ✅ English Shooter, engine `gaps` (`content/shooter-en.js`): written gap sentences, each with a Portuguese
  translation (first hint) and Portuguese "Por quê?"; Units 1–3 (a / an / the / no article; in / on / at for places;
  for time), 75 sentences; forms `<topic>:<word>`; Prática livre stays pt only.
- **L5** ✅ Units 4–6 (`content/shooter-en.js`): this / that / these / those (gap sentences + orders in two zones,
  near = this / these, far = that / those), his / her / its / their (gap sentences + orders to fly to a crew member's
  ship, name tags), do / does / don't / doesn't (gap sentences); 135 sentences in all.
- **L6** ✅ release (code): first-launch course picker for new players (a save means no question), Configurações →
  Curso, backups carry their course, English recordings (Piper Ryan, by the voice session), README / CLAUDE.md.
  Still open: the Brazilian friend's check of the Portuguese text (before telling Brazilian players about it); a
  Home Screen name per course (the manifest says Estelar: Português; one manifest per course would need a second
  file).

## CS — Carga as an Atirador side game ✅ (2026-12-01) — plan: `docs/plans/CS_CARGA_SIDE_PLAN.md`
Approved 2026-12-01 (mockup option A: the cargo station beside the step column, https://claude.ai/artifact/LopzDHAmwt8xgrxhoFkqBH).
- **CS1** ✅ (`0753acd`) side stations on the Atirador trail (both courses): `side:'<unit>'` on each cargo unit, the cargo station
  beside the step column, opening it shows the Carga unit's steps with ◂ back; focus order; ← → skip stations.
- **CS2** ✅ (`8ecdb6d`) the hub drops the Carga place; Atirador opens the merged trail and counts Carga stars; Carga runs return to
  their station; Carga-only players land on the host unit with the station glowing.
- **CS3** ✅ (`031b7dc`) Jogar suggests a station every 3 grammar runs (`RECOMMEND.sideEvery`); upright phone: Carga asks to turn the
  phone, with a way back.
- **CS4** ✅ docs; full suite.
No save-format change (stars by step id, memory by word: unchanged). Carga plays exactly as before (until K: verbs and colours).
Acceptance (later: Carga 4–6 added beside Units 5, 6, 7 pt / 4, 5, 6 en, 2026-12-01): the hub shows no Carga place; Carga units show beside Units 1, 2, 4 (pt) and 1, 2, 3 (en) with all old
progress; Carga plays as before; keyboard, controller, touch; iPhone upright and landscape; all tests pass.

## K — Carga orders that mean something ✅ (2026-12-01) — plan: `docs/plans/K_CARGA_ORDERS_PLAN.md`
Owner: "shoot this bubble, grab that one… isn't that the whole point?" Chose verbs and colours (positions stay with
Estação). Mockup: https://claude.ai/artifact/JYBASLxDDiA9x2W3MPBX3N.
- **K1** ✅ (`5a58dd5`) verbs: grab orders (*Pegue / Busque / Recupere / Colete*) = fly into it, shoot orders (*Destrua /
  Atire n- / Exploda*) = ATIRAR; Aprender and Escrever grab only, later steps half and half; the wrong verb is its own
  memory item (`cmd:grab` / `cmd:shoot`), never the noun.
- **K2** ✅ colours with agreement: filled colour bubbles from Praticar on, about one order in three names a colour with
  the same object in another colour on screen; a wrong colour is its own item (`cor:<colour>`).
- **K3** ✅ docs, full suite.
Acceptance: both courses; the noun's memory only changes for noun mistakes; keyboard, controller, touch; all tests pass.
Later: writing the colour (agreement in the write step); plural orders.
- **Carga 4–6** ✅ (owner, 2026-12-01): the body, animals, people and jobs, ~60 words per course (128 in all); people get
  no colour orders.

## W — Atirador worlds by grammar + world picker ✅ (2026-12-01) — plan: `docs/plans/W_GRAMMAR_WORLDS_PLAN.md`
Goal: the Atirador opens on a world picker; each world holds one kind of grammar (pt World 1 *Palavras pequenas* =
today's units), A1 → A2 → B1 inside, with all progress kept and Jogar working across worlds. Both courses.
Done: W1 `WORLDS` data + the unit screen inside a world, W2 the picker (option A, world cards), W3 docs. pt: Palavras
pequenas (u1–u8) + Verbos / De quem é? "em breve"; en: Little words / Whose is it? / Verbs. No save change.
**Next: V** (adds units to Verbos: flip `soon` off and list them; see the plan's section 5 for pools and Jogar order).

## V — Verbos world ✅ (2026-12-02; absorbs the verb part of S) — plan: `docs/plans/V_VERBOS_PLAN.md`
Goal: a Verbos world in the Atirador: present tense regular -ar / -er / -ir, then common irregulars (ser, estar, ter,
ir, fazer…), then ser vs estar. Approved 2026-12-02 (all recommended answers). Slices: V1 generator + Verbos 1 (-ar) ✅ ·
V2 Verbos 2–3 ✅ · V3 Verbos 4–6 ✅ · V4 Verbos 7–8 ✅ · V5 close ✅. Eight units (A1–A2), 302 sentences, all recorded;
sentences for the Brazilian friend to check: `docs/V_VERBOS_FRASES.md` (`tools/make_verbos_frases.py`).
**Follow-up slice:** the English course's *Verbs* world (`trail-en.js`, today one unit: do / does) grows with its own
content for Brazilians learning English (the -s for he / she, to be, common irregulars). **Next: H4 ✅, then N.**

## N — Nouns toward ~1,000 ⏳ (N1 ✅ N2 ✅ N3 ✅ 2026-12-02) — plan: `docs/plans/N_NOUNS_PLAN.md`
Goal: the ~1,000 most common nouns in batches, from an openly licensed frequency list (licence checked): picturable
ones as themed Carga stations spread through the worlds, the rest in the Atirador with sentences (gender tiles,
meaning from context). Emoji kept; painted pictures only where an emoji is missing, misleading or inconsistent
across devices. Approved 2026-12-02 (all recommended answers). Source: FrequencyWords `pt_br` + UD Portuguese
(CC BY-SA 4.0); ranked list `docs/plans/N_NOUNS_TOP1000.tsv`; paint list in the plan, section 2.
- **N1** ✅ Carga 7–11 beside Verbos 1–5 (100 words: escola e escritório, à mesa, música e diversão, na cidade, o tempo
  e o céu) · the *Coisas* world with `genNoun` (meaning and o / a questions from one sentence) and Coisas 1 · O tempo
  (20 nouns, 40 sentences) · friend-check list `docs/N_SUBSTANTIVOS_FRASES.md`. pt only. 128 → 248 nouns.
- **N2** ✅ Coisas 2–5 (Pessoas e família · Lugares · Conversa · Trabalho e dinheiro: 80 nouns, 160 sentences) ·
  Carga 12 Ferramentas e coisas de casa (v6) and Carga 13 Aventuras (v7), 40 words · sapato 👞 · Credits in the
  README. pt only. 248 → 368 nouns.
- **N3** ✅ Coisas 6–10 (Sentimentos · Corpo e rotina · Acontecimentos · Informação · Sociedade): 100 nouns, 200
  sentences, all A2. No painted station: the pictures don't exist yet. 368 → 468 nouns.
- **Next: N4** (own go-ahead; decide the world split). English: EN-N later.

## PO — De quem é? world ✅ (2026-12-02; the possessives part of S) — plan: `docs/plans/PO_DE_QUEM_PLAN.md`
Eight units, A1–A2: meu · seu · nosso · dele / dela · seu ou dele? · which owner? · comigo, para mim · Tudo junto.
242 sentences, 30 memory items, one right tile per gap (`test_possess.py`). Friend check: `docs/PO_DE_QUEM_FRASES.md`.
Left out for now: object pronouns (*me / te / o / lhe*), *um amigo meu*, *o senhor*, *da gente*.
**Next: N4** (nouns, own go-ahead), then C1 (Estação).

## AG — *a gente* instead of *nós* ✅ (2026-12-03, built, not pushed) — plan: `docs/plans/AG_A_GENTE_PLAN.md`

Waiting: the friend's check (`docs/A_GENTE_FRASES.md`), then the owner's yes to push.

## S — Shooter content expansion (mostly data) ⏳ (split 2026-12-01: verbs and ser / estar → V, possessives → PO)
New planets, mostly new rows in content files:
- **ser vs estar**, using Fran's personality (ser: inteligente, tímido…) and mood (estar: feliz, cansado…)
  adjectives, ideally as crew members with moods.
- **Present-tense endings**: regular -ar / -er / -ir, then common irregulars.
- **Possessives**: spoken *dele / dela* vs *seu*.
Each is a planet on the map with its level badge. Where a topic needs a new question generator, that is
the only code change, and it is kept small. Acceptance: content tests cover every new row; all tests pass.

## UP — The Atirador with the phone upright ✅ (2026-12-01) — plan: `docs/plans/UP_UPRIGHT_ATIRADOR_PLAN.md`
Owner, 2026-12-01: sideways-only is frustrating. Upright, the Atirador plays on a tall stage (the 560-wide portrait box,
as tall as the screen): question panel on top, word tiles in the middle, the ship at the bottom firing at the tapped
word; tap only (no steering, no ATIRAR). Landscape and desktop unchanged; Carga still asks to turn the phone.
- **UP1** ✅ upright stage and layout for normal runs; Carga-only rotate prompt; turning mid-run pauses and re-places.
- **UP2** ✅ every step type and screen upright (Ouvir, Chefe, Revisar, Prática livre, English; summary, reward,
  Unidade completa).
- **UP3** ✅ help text, docs (CLAUDE.md hard constraint 5, GAME_DESIGN), full suite.
No save-format change; what counts as a mistake and decision times stay the same.
Acceptance: an Atirador unit plays start to finish upright on the iPhone (every step type), landscape and desktop
unchanged, keyboard and controller work, Carga asks to turn the phone, all tests pass.

## C — Game 2: Estação ⏳ (approved; C1 after PO since 2026-12-01; C2–C7 after it)
Overcooked-inspired: a computer crewmate shouts orders in Portuguese; you move around a small station and
carry them out (*Leva essa caixa pra lá!*, *Pega aquilo atrás de você!*). The crewmate is visible and moves,
so este / esse / aquele and aqui / aí / ali / lá depend on the speaker (fixes E7). Wrong actions visibly do
the wrong thing. Pressure is gentle and optional (orders queue, they don't stack). Replaces the old
C (Navigation) and E (Cargo run); absorbs the Engineering / Tactical ideas. The Carga vocabulary units stay.

- **C1 — Prototype:** one room, one crewmate, 4–5 crates, rung 1 only. It answers one question: *is
  following shouted orders fun for 3 minutes?* Play-test it (owner + at least one other player) before
  anything else in C. Touch, keyboard and controller from the start.
- **C2…C7 — one grammar rung per slice** (LEARNING_DESIGN, Estação ladder): 2) full demonstratives relative
  to the speaker, aqui / aí / ali / lá / cá, daqui / daí / dali; 3) place prepositions; 4) origin / destination /
  route; 5) two-step orders; 6) se + present, negation, precisar de, ter que; 7) B1 polite requests.
- **Later layers:** the player gives the orders (word tiles; the crewmate does literally what was said);
  speaking (see Later); couch two-player.
Acceptance (C1): a 3-minute round plays on iPhone, desktop and controller; language vs gameplay errors
logged separately; the owner's go / no-go recorded in DEVELOPMENT_LOG.

## R — Reflexo ⏳ (promising)
WarioWare-style 5-second microgames with one-word orders; "O comandante mandou…" rounds; quick mixed review.
Candidate daily warm-up behind Jogar. Moves before C2–C7 if the Estação prototype disappoints.

## T — Testemunha ⏳ (promising)
Memory party game: watch a 10-second event, answer quick questions. Perfeito vs imperfeito, estava + -ndo,
tinha + particípio, quando / enquanto / antes / depois. Replaces F (Battle replay).

## AL — Alfândega ⏳ (promising)
Papers, Please in space customs: check travellers' stories against their documents. Ser vs estar,
descriptions, comparatives, relative clauses, past tense. May swap with T. Since 2026-11-30 it starts at A1
(negation, numbers, agreement against a cargo manifest; the "Contrabando" idea), with an Investigação-style
witness tier at B1: GAME_DESIGN.md → Alfândega rules. Mercado (trading post: numbers, agreement, com / sem) is
parked in GAME_DESIGN.md, not on this list yet.

## B — Shooter+ ⏳ (after C)
- **Combat breaks** between questions: a short enemy wave with no Portuguese, as reward and breather.
  Never combat while a sentence is on screen.
- **Boss steps**: the boss's shield only drops on a correct answer; hits land in between.
- **Hangar**: first 3–4 unlockable ships / trails / colours from stars and XP (cosmetic, or changing
  *how* you play — never making the Portuguese easier). May come earlier only if motivation needs it.
Acceptance: combat can be turned down or off in settings; language vs aim errors still separated.

## Layers across games (no milestone of their own yet)
- **Listening:** radio orders, audio-only rounds (Ouvir steps today).
- **Producing:** building or typing your own sentence; the Escrever screen is the seed.
These replace D (Comms) as a separate game.

## Later ⏳
- **Speaking in Estação**, free path first: say it, then hear it (self-check). Then opt-in browser speech
  recognition (works in a Safari / Chrome tab, **not** in the Home Screen app), matched only against the few
  orders that fit the scene, never grading pronunciation. Keep the recognizer swappable for on-device
  recognition in the native wrapper.
- **Native wrapper** for the App Store (Mac + Apple developer fee).
- **Smart review, next steps** (spaced intervals done in A3): distinct-sentence tracking, a fitted model
  (e.g. FSRS), mastery formula (LEARNING_DESIGN.md), decision time separate from flying time.
- ~~Recorded Brazilian voice for all lines~~ ✅ 2026-11-30 with a free offline Piper voice (`tools/make_voice.py`).
  Later maybe: a better voice (Azure neural or a real speaker) — same files, just re-recorded.
- Fran's ship-repair idea (fix a sentence / translate / say how you feel) → B or a producing layer.
- B2 content.

**Parked game idea (way down the line, after the current modes are improved):** Comando, turn-based
tactics where you command units in Portuguese with word tiles and enemy radio intercepts are intel. See
GAME_DESIGN.md → Comando. No milestone yet.
**Deferred games:** Desarme (bomb manual: conditions and subjunctive, two phones, no server), Diplomacia
(negotiation: subjunctive and conditional), Ritmo (verb endings on the beat), a typing mode for the shooter.
**Shelved:** side missions (owner's choice, 2026-11-27); online co-op (needs a backend).

## Priorities
1. Never lose progress. 2. Never mis-measure learning. 3. Fun, short sessions, one tap to play.
4. New learning games before polish of existing ones (paused 2026-12-01 while the Atirador gets deeper: W → V → H4 ✅ → N → PO). 5. Thin vertical slices, one per milestone.
