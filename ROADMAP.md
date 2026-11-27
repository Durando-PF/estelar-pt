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

## Direction (decided 2026-11-27)

The game becomes a **trail** like Duolingo's: units of short steps, each step a minigame session.
Visible progress, stars, XP and ship unlocks carry motivation; minigames give variety and cover
different grammar. One new minigame per milestone, each a thin vertical slice. Details: GAME_DESIGN.md.
The old M2–M4 plan is folded in below (learning data → A and D; navigation → C; smart scheduling → Later).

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

## B — Shooter+ 🔜
- **Combat breaks** between questions: a short enemy wave with no Portuguese, as reward and breather.
  Never combat while a sentence is on screen.
- **Boss steps**: the boss's shield only drops on a correct answer; hits land in between.
- **Hangar**: first 3–4 unlockable ships / trails / colours from stars and XP (cosmetic, or changing
  *how* you play — never making the Portuguese easier).
Acceptance: combat can be turned down or off in settings; language vs aim errors still separated.

## C — Minigame 2: Navigation ⏳
Free top-down flight; follow spoken / written directions. Visible speaker, so aqui / aí / ali / lá
depend on who is speaking, not fixed distances. Venha aqui, Fique aí, Vá até ali, Volte para cá,
Saia daí; perto de / longe de, dentro de / fora de, atrás de / na frente de, ao lado de, entre.
New trail units use it. Share code with the shooter only where this mode needs it.

## D — Minigame 3: Comms ⏳
Decode a transmission: listen, then build the sentence from word tiles (later: type it).
First step where the player *produces* Portuguese. Records listening vs reading separately;
the dashboard shows both.

## E — Minigame 4: Cargo run ⏳
Pick up and deliver: de (from) / para (to) / em (at) / por (through), com / sem, action verbs,
gender and plural agreement.

## F — Minigame 5: Battle replay ⏳
Watch a short event, put it in order or pick the sentence that describes it: perfeito vs imperfeito,
estava + gerúndio, tinha + particípio, quando / enquanto / antes / depois.

## Later ⏳
- **Smart review, next steps** (spaced intervals done in A3): distinct-sentence tracking, a fitted model
  (e.g. FSRS), mastery formula (LEARNING_DESIGN.md), decision time separate from flying time.
- **Couch co-op**: two controllers on one screen (no server needed). Online co-op would need a
  backend — not planned.
- Recorded Brazilian voice for all lines (see DEVELOPMENT_LOG.md, voice options).
- Engineering and Tactical minigames; galaxy-map look for the trail.
- **Side missions** (like Duolingo's side games): optional branches off the trail that mix earlier content.
  Shelved 2026-11-27 by owner's choice.
- **Fran's adjectives** — personalidade (ser: inteligente, tímido…) and estados / sentimentos (estar: feliz,
  cansado…): a ser vs. estar unit, ideally as crew members with moods; plus her ship-repair idea (fix a
  sentence / translate / say how you feel) → fits B (combat breaks) or D (Comms).

## Priorities
1. Never lose progress. 2. Never mis-measure learning. 3. Keep it fun and short-session friendly.
4. New minigames as thin vertical slices, one per milestone.
