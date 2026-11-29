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

Fixed 1280×720 stage scaled to the window. Player ship at the bottom moves freely
in the lower area and shoots upward.

**Question types**
- *Completar a frase:* a sentence with a gap; shoot the pod labelled with the right word.
  3 pods early, 4 when the form is well known. The hint fades: `(em + essa)` → `(? + essa)` → word family.
- *Instrução:* a spoken/written order. Targets sit in three depth rows labelled
  LÁ / AÍ / AQUI (demonstratives), or are coloured objects (articles, `pelo`, `para`).
  Actions: *Atire / Destrua* = shoot; *Pegue* = fly into it; *Pegue a energia de…* =
  collect the orb tethered to it; *Passe pelo…* = fly through; *Vá para…* = fly to.

**Feedback loop:** correct → points (speed bonus × combo), full sentence read aloud.
Wrong → −25, target marked, short explanation, must hit the marked target (or skip);
the structure returns 2–4 questions later in a different sentence.

**Structure (today):** the hub is the home screen (H3a): Atirador, Carga and Estação ("em breve") as places, plus
Jogar. Each place opens the A4 trail map showing only that game's units; every step card and run names its game.
The maps become per-game free-planet maps (ROADMAP H2). *Prática livre*: campaign
(levels 1–8 unlock by readiness), level select, custom structure selection, "weak points" practice, progress dashboard, settings
(text / audio / both, voice, speech rate, game speed, timer, instruction mix, sfx/music,
graphics quality), pause, end-of-round summary.

**Touch (phones, tablets, landscape):** drag anywhere to steer, also on the black bars beside the stage (relative
drag by default; Controle por toque → "Seguir o dedo" makes the ship fly to just above the finger),
hold ATIRAR to shoot, tap the highlighted message to continue, Pular to skip after a miss,
⏸ pause, 🔊 repeat, ⛶ full screen. In portrait, menus re-flow; play asks you to turn the phone.

**Controls:** arrows/WASD, Space shoot, R replay, E explain, Enter skip, Esc pause,
F fullscreen. Xbox: stick/D-pad, A shoot, Y replay, B skip, X explain, Start pause; menus
navigable with D-pad + A/B.

## Structure: hub and free-planet map (planned, ROADMAP H1–H4)

**Hub (home screen), StarCraft-style.** Each game is a place in space:
- your ship in its **Hangar** = the shooter games (Atirador + Carga); opens the planet map;
- **Estação** = game 2, shown as "Em breve" until it exists; more places later;
- a big **Jogar** button starts the recommended session in one tap;
- small icons for **Painel** and **Configurações**.
Landscape: places drawn in space in the existing vector style, 3D-ish; portrait: a list. Animations
are off in `Gráficos: Leves` and with reduced motion. Sketch: https://claude.ai/artifact/Ur2qnXwbvyLZQj6DTsPDTK

**Planet map: free planets, no path, no locks.**
- Each planet = one grammar topic, labelled with its name and a level badge (A1 / A2 / B1). Cargo
  vocabulary units are stations near the planets they go with.
- Distance from home = level: A1 close, A2 further, B1 at the frontier (sector looks mark the bands).
- Tapping a planet shows its steps (Aprender, Praticar, Ouvir, Revisar, Chefe…) with their stars;
  stars stay as progress.
- **Every topic is playable from the start.** The recommended planet glows, and that is what Jogar
  starts: due reviews first, else the planet you were working on, else the next topic in learning order.
- Steps work as today: one short session (8–12 questions, 2–4 minutes) of one game, 0–3 stars by
  first-try accuracy (≥ 70 / 85 / 95 %), XP. A boss (Chefe) gives stars and XP but opens nothing.
- Data-driven: planets, steps, levels and hub places live in content files.

## Games (lineup A1–B1)

Each game is built around one way of using language.

| Game | Core action | Language focus | Status |
|---|---|---|---|
| **Atirador** (shooter) | shoot / fly into the right target | word forms: demonstratives, contractions, articles, por / para; then ser / estar, present endings, possessives (ROADMAP S) | ✅ playable |
| **Carga** (shooter variant) | bubble stream: fly into the ordered object; destroy it → write its name | everyday nouns with o / a, first writing, spaced repetition | ✅ playable |
| **Estação** | a visible crewmate shouts orders; move around a small station and carry them out | orders, place, pronouns: demonstratives and aqui / aí / ali / lá relative to the speaker, place prepositions, de / para / por, two-step orders, se, B1 polite requests | approved (C) |
| **Reflexo** (WarioWare) | 5-second microgames with one-word orders; "O comandante mandou…" | quick mixed review; candidate daily warm-up behind Jogar | promising (R) |
| **Testemunha** (memory party game) | watch a 10-second event, answer quick questions | perfeito vs imperfeito, estava + -ndo, tinha + particípio, quando / enquanto / antes / depois | promising (T) |
| **Alfândega** (Papers, Please) | space customs: check travellers' stories against their documents | ser vs estar, descriptions, comparatives, relative clauses, past tense | promising (AL) |

**Estação rules.** The crewmate is visible and moves, so este / esse / aquele and aqui / aí / ali / lá
depend on who is speaking, not on fixed distances (fixes E7). Wrong actions visibly do the wrong thing
(the crate goes where you were *told*, not where you meant). Pressure is gentle and optional: orders
queue rather than stack. First a prototype (one room, one crewmate, 4–5 crates, *essa / aquela* +
*pra cá / pra lá*) to answer one question: is following shouted orders fun for 3 minutes? Later layers:
the player gives the orders with word tiles (the crewmate does literally what was said), then speaking,
then couch two-player. Estação replaces the old Navigation and Cargo-run ideas and absorbs Engineering /
Tactical; the Carga vocabulary units are a different thing and stay.

**Layers across games** (not separate games): listening (radio orders, audio-only rounds) and producing
(building or typing your own sentence; the Escrever screen is the seed). These replace Comms.

**Deferred:** Desarme (bomb manual: conditions and subjunctive, two phones, no server), Diplomacia
(negotiation: subjunctive and conditional), Ritmo (verb endings on the beat), a typing mode for the shooter.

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
