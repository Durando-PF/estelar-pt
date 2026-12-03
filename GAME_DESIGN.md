# GAME_DESIGN.md — game vision and mechanics

## Vision

Fun, repeatable grammar practice for **anyone learning Brazilian Portuguese**, A1–B1 first (B2 later).
It supplements Duolingo and in-person learning rather than replacing them: no lessons, no full
curriculum, just short sessions where understanding Portuguese *is* the gameplay. Built for the
**iPhone** first (web / Home Screen app, no costs; a native wrapper later); desktop, keyboard and
controller keep working. Streamlined like Duolingo: one tap from opening the game to playing, few
visible settings.

A small lineup of games, each built around one way of using language, shares one profile, one
hangar, one set of controls, one audio / speech system and one learning record. The player rises
from cadet to commander.

The owner (English speaker, A1–A2, ADHD) is the first test case, so the focus rules below apply to
every game.

Design rule: if the player could succeed while ignoring the Portuguese, the
mission is badly designed.

ADHD-friendly rules for every mode:
- One clear decision at a time; the instruction stays visible (unless in a listening challenge).
- Instant, readable feedback (colour, sound, one-line explanation; deeper "Por quê?" on demand).
- Short missions (1–3 minutes), frequent small rewards, no long unskippable sequences.
- No time pressure by default; adaptive pressure is opt-in.

## Current game (Mode 1, implemented)

Fixed 1280×720 stage scaled to the window (upright: 560 wide × the screen height, see Upright below). Player ship at the bottom moves freely
in the lower area and shoots upward.

**Question type: words only** (owner, 2026-12-01: mixing two kinds of question was confusing)
- *Completar a frase:* a sentence with a gap; shoot the word tile with the right word.
  3 words early, 4 when the form is well known. The hint fades: `(em + essa)` → `(? + essa)` → word family.
- *Instrução* (no longer asked in the Atirador; the generators are kept for Estação, the orders game): a spoken/written order. Targets sit in three depth rows labelled
  LÁ / AÍ / AQUI (demonstratives), or are coloured objects (articles, `pelo`, `para`).
  Actions: *Atire / Destrua* = shoot; *Pegue* = fly into it; *Pegue a energia de…* =
  collect the orb tethered to it; *Passe pelo…* = fly through; *Vá para…* = fly to.

**Feedback loop:** correct → points (speed bonus × combo), full sentence read aloud.
Wrong → −25, target marked, short explanation, must hit the marked target (or skip);
the structure returns 2–4 questions later in a different sentence.

**Structure (today):** the hub is the home screen (H3a): Atirador, Carga and Estação ("em breve") as places, plus
Jogar. The Atirador opens its trail (H2, one unit at a time). **Carga is the Atirador's side game** (CS,
owner 2026-12-01): its units are optional side stations beside the grammar unit they go with (Carga perdida by
Unit 1, Carga 2 by Unit 2, Carga 3 by Unit 4; in English by Units 1–3), with their own stars; tap one to see its
steps; Jogar suggests one every few grammar runs; there is no Carga hub place. Every step card and run names its game.
The maps become per-game free-planet maps (ROADMAP H2). *Prática livre*: campaign
(levels 1–8 unlock by readiness), level select, custom structure selection, "weak points" practice, progress dashboard, settings
(text / audio / both, voice, speech rate, game speed, timer, sfx/music,
graphics quality), pause, end-of-round summary.

**Touch, sideways (phones, tablets):** drag anywhere to steer, also on the black bars beside the stage (relative
drag by default; Controle por toque → "Seguir o dedo" makes the ship fly to just above the finger),
tap a word tile to shoot it (Atirador), hold ATIRAR to shoot, tap the highlighted message to continue, Pular to skip
after a miss, ⏸ pause, 🔊 repeat, 🐢 slow, ⛶ full screen.

**Upright (UP, owner 2026-12-01, done; plan `docs/plans/UP_UPRIGHT_ATIRADOR_PLAN.md`):** the Atirador also plays with
the phone upright, on a tall stage (560 wide, as tall as the screen, inside the iPhone's safe areas): a top strip (⏸,
score, question count, 🔊 🐢), the question panel full width, the word tiles in a column in the middle (below the
panel's real height, so feedback never covers them), the ship fixed at the bottom. Tap a word to shoot it; no steering
and no ATIRAR upright; keyboard / controller move a highlight between the tiles and fire at it. Toasts sit at the
bottom; ⛶ is on the pause screen (where the browser can go full screen). Turning the phone mid-run pauses and
re-places the tiles. Carga stays sideways ("Gire o celular" with Voltar). Menus re-flow upright. Nothing changes in
what counts as a mistake; decision times stay comparable.

**Controls:** arrows/WASD, Space shoot, R replay, E explain, Enter skip, Esc pause,
F fullscreen. Xbox: stick/D-pad, A shoot, Y replay, B skip, X explain, Start pause; menus
navigable with D-pad + A/B.

## Structure: hub, grammar worlds and units (ROADMAP H1–H3a, H2, W)

**Hub (home screen), StarCraft-style.** Each game is a place in space:
- the **Atirador** (your ship) opens the trail; **Carga** lives inside it as side stations (like side games beside a
  learning path): optional, never blocking, with their own stars; Jogar suggests one now and then (CS);
- **Estação** = game 2, shown as "Em breve" until it exists; more places later;
- a big **Jogar** button starts the recommended session in one tap;
- small icons for **Painel** and **Configurações**.
Landscape: places drawn in space in the existing vector style, 3D-ish; portrait: a list. Animations
are off in `Gráficos: Leves` and with reduced motion. Sketch: https://claude.ai/artifact/Ur2qnXwbvyLZQj6DTsPDTK

**Grammar worlds (W, owner 2026-12-01; replaced the free-planet map idea).**
- The Atirador opens on a **world picker**: one world per kind of grammar, each running A1 → A2 → B1 inside with
  level badges on its units. Português: *Palavras pequenas* (demonstratives, contractions, por / para), *Verbos*
  (V ✅: present tense of regular and 12 irregular verbs, then ser or estar; eight units A1–A2), *De quem é?* (PO ✅: possessives, then pronouns after a preposition; eight units A1–A2), *Coisas* (N, growing: nouns you can't picture, meaning and gender; ten units A1–A2); English: *Little words*, *Whose is it?*, *Verbs*. Future worlds show as "em breve".
- A world opens its unit screen (H2: one unit at a time, steps going down, Carga stations beside their grammar
  unit). Stars stay as progress; the world of the recommended step is marked.
- **Every unit is playable from the start.** Jogar starts due reviews first, else the unit you were working on,
  else the next unit in learning order, across worlds.
- Steps work as today: one short session (8–12 questions, 2–4 minutes) of one game, 0–3 stars by
  first-try accuracy (≥ 70 / 85 / 95 %), XP. A boss (Chefe) gives stars and XP but opens nothing.
- Data-driven: planets, steps, levels and hub places live in content files.

## Games (lineup A1–B1)

Each game is built around one way of using language.

| Game | Core action | Language focus | Status |
|---|---|---|---|
| **Atirador** (shooter) | shoot the right word in a gap | word forms: demonstratives, contractions, articles, por / para; then ser / estar, present endings, possessives (ROADMAP S) | ✅ playable |
| **Carga** (Atirador side game) | bubble stream: do what the order says to the ordered object: *Pegue* = fly into it, *Atire / Destrua* = shoot it (K1); from Praticar on, coloured bubbles and colour orders (*o carro vermelho*, K2); a grab target shot → write its name | everyday nouns with o / a, order verbs, colour agreement, first writing, spaced repetition | ✅ playable; side stations beside the Atirador trail (CS) |
| **Estação** | a visible crewmate shouts orders; move around a small station and carry them out | orders, place, pronouns: demonstratives and aqui / aí / ali / lá relative to the speaker, place prepositions, de / para / por, two-step orders, se, B1 polite requests | approved (C) |
| **Reflexo** (WarioWare) | 5-second microgames with one-word orders; "O comandante mandou…" | quick mixed review; candidate daily warm-up behind Jogar | promising (R) |
| **Testemunha** (memory party game) | watch a 10-second event, answer quick questions | perfeito vs imperfeito, estava + -ndo, tinha + particípio, quando / enquanto / antes / depois | promising (T) |
| **Alfândega** (Papers, Please) | space customs: check travellers' stories against their documents | A1 entry: negation, numbers, colour / gender / plural agreement against a cargo manifest; then ser vs estar, descriptions, comparatives, relative clauses, past tense | promising (AL) |

**Estação rules.** The crewmate is visible and moves, so este / esse / aquele and aqui / aí / ali / lá
depend on who is speaking, not on fixed distances (fixes E7). Wrong actions visibly do the wrong thing
(the crate goes where you were *told*, not where you meant). Pressure is gentle and optional: orders
queue rather than stack. First a prototype (one room, one crewmate, 4–5 crates, *essa / aquela* +
*pra cá / pra lá*) to answer one question: is following shouted orders fun for 3 minutes? Later layers:
the player gives the orders with word tiles (the crewmate does literally what was said), then speaking,
then couch two-player. Estação replaces the old Navigation and Cargo-run ideas and absorbs Engineering /
Tactical; the Carga vocabulary units are a different thing and stay.
Ideas from the 2026-11-30 minigame list that are Estação rungs or variants, not games of their own:
*Emergência* (orders under a gentle timer: *"Precisamos de água na sala dois!"*), *Resgate* (radio
directions to a stranded crewmate: *"Estou atrás da montanha"*), *Transmissão* (audio-only dispatch; the
speaker is off-screen, so these rungs practise place and description, not este / esse / aquele) and
*Expedição* (find *"uma planta vermelha entre duas pedras"*). Watch for keyword-spotting: an order must not
be solvable from one noun and a number; the grammar (não, agreement, the preposition) has to decide it.

**Alfândega rules (adds the "Contrabando" idea, 2026-11-30).** The grammar *is* the verdict: a traveller's
statement is checked against a manifest or log, and catching the contradiction means understanding the
sentence. A1 rungs come first: negation (*"Não tenho cristais"*, manifest: 3), numbers and colour / gender /
plural agreement (*"Tenho dois cristais azuis"*, hold: 2 red). Later rungs: ser vs estar, comparatives, then
tense (*"Eu estava em Marte"* vs a log that says *está*). One statement and one document at a time (fits a
landscape phone and one decision per moment); choices: Liberar / Inspecionar / Barrar. Statement + document
pairs are content data, so cases come from tables, not hand-written scenes. B1 tier: several witnesses
whose past-tense stories must agree (the "Investigação" idea), shared with Testemunha's grammar.

**Layers across games** (not separate games): listening (radio orders, audio-only rounds) and producing
(building or typing your own sentence; the Escrever screen is the seed). These replace Comms.

**Comando (parked idea, way down the line, 2026-11-30).** Turn-based tactics on a small grid of space
sectors (Advance Wars-like in genre only: our own units, art and names). You command each unit in Portuguese
with word tiles (*[Vá para] [aquela] [estação]*, *[Ataque] [a nave] [atrás do asteroide]*), and the unit does
exactly what you said, not what you meant. Grammar: imperatives, demonstratives and aqui / aí / ali / lá
measured from your HQ or the speaking officer, place prepositions, two-step orders, then *se* standing orders
(B1). Second layer: spoken enemy radio intercepts are intel (*"Vamos atacar a base do norte"* tells you where
to defend; past tense reveals hidden units), so understanding Portuguese is the strategic edge. Faster input
first: tap the target, pick which of 3 phrasings describes it; tiles later. Malformed orders count as language
errors; a well-formed order that is bad tactics only loses the battle. Maps about 6×8, 3 units a side, 6–8
turns, about 3 minutes. Pairs with Estação: there you *follow* orders, here you *give* them (it grows out of
Estação's word-tile layer). First prototype question: is giving orders with tiles on one tiny map fun for
3 minutes, and does it feel like strategy, not a quiz?

**Mercado (parked idea, 2026-11-30; absorbs "Restaurante Espacial").** A small trading post on a station:
goo-alien customers ask for things (*"Quero três cristais azuis"*, *"Dois sanduíches sem queijo e um
suco"*) and you put the right items, in the right number, on the counter. Grammar: numbers, colour / gender /
plural agreement, *com / sem*, *quero / queria / pode me dar*, *quanto custa*, then *mais / menos … que*
and changing your mind (*"Na verdade, só um"*). Haggling is picking the right reply from 2–3, not free
speech. Wrong item or count = language error; a slow counter is not. Everyday transfer is the point: the
same words work in a Brazilian padaria. Overlaps Carga (ordered objects) and could reuse its object
table. First prototype question: is filling one customer's order at a time fun for 3 minutes?

**Deferred:** Desarme (bomb manual: conditions and subjunctive, two phones, no server), Diplomacia
(negotiation: subjunctive and conditional), Ritmo (verb endings on the beat), a typing mode for the shooter,
Infiltração (answer guards' questions in your cover story: needs free conversation, so an AI API, which hard
constraint 2 rules out for now), Colônia (colony building as a meta layer: high cost and new save data, and the
hub already gives the station-as-world feel).

## Combat (Shooter+, ROADMAP B, after Estação)

Combat adds excitement but must never compete with reading:
- **Combat breaks** come *between* questions: a short wave with no Portuguese, as reward and breather.
- **Boss fights** alternate: the boss's shield drops only on a correct answer, then you get to hit it.
- Never dodge bullets while a sentence is on screen. Combat intensity is adjustable (down to off).

## Progression and unlocks

- **Player:** XP and rank (Cadete → Comandante), from first-try correct answers; mastered words give less.
- **Language:** no locks; every topic is open. Stars show progress per step; mastery and review come from
  the learning data; Jogar steers toward what is due or next.
- **Hangar:** ships, trails, colours (cosmetic) and a few that change *how* you play (e.g. tractor
  beam for cargo runs). Never pay-to-win, no real money, no waiting timers, nothing that answers for you.

## Co-op (later)

Couch co-op on one screen with two controllers (Estação two-player, shared boss fights or taking turns) needs no server.
Online co-op would need a backend, which the project avoids; not planned.

## Shared technical assets already present

Vector drawings for ship, asteroid, station, box, container, satellite, ring, portal,
nebula, planet, anomaly, orb, pod; particle explosions/sparkles; starfield with warp;
synthesized SFX and music; pt-BR TTS; keyboard + gamepad input.
