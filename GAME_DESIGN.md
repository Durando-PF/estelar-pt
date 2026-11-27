# GAME_DESIGN.md — game vision and mechanics

## Vision

A persistent space adventure where understanding Brazilian Portuguese *is* the
gameplay. The player rises from rookie pilot to commander. Every mode shares one
profile, one ship hangar, one set of controls, one audio/speech system and one
learning record.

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

**Structure:** the trail is the home screen (see below, implemented in A). *Prática livre*: campaign
(levels 1–8 unlock by readiness), level select, custom structure selection, "weak points" practice, progress dashboard, settings
(text / audio / both, voice, speech rate, game speed, timer, instruction mix, sfx/music,
graphics quality), pause, end-of-round summary.

**Touch (phones, tablets, landscape):** drag anywhere to steer (the ship follows the finger),
hold ATIRAR to shoot, tap the highlighted message to continue, Pular to skip after a miss,
⏸ pause, 🔊 repeat, ⛶ full screen. In portrait, menus re-flow; play asks you to turn the phone.

**Controls:** arrows/WASD, Space shoot, R replay, E explain, Enter skip, Esc pause,
F fullscreen. Xbox: stick/D-pad, A shoot, Y replay, B skip, X explain, Start pause; menus
navigable with D-pad + A/B.

## Structure: the trail

Like Duolingo's path, but every step is a minigame session.

- **Units** follow the grammar order (today: the 8 shooter levels). Each unit is a short winding
  path of ~5 **steps**: Aprender (easy, hints) → Praticar → Ouvir (spoken only) → Revisar (weakest
  words, including earlier units) → Chefe (boss: harder, no hints).
- **A step** is one short session (8–12 questions, 2–4 minutes) of one minigame. Finishing gives
  0–3 stars by first-try accuracy (≥ 70 / 85 / 95 %), XP and sometimes an unlock.
- **Opening the way:** the next step opens when a step is finished; the next unit opens when its
  boss is passed. Every finished step stays replayable. Free practice (level select, custom
  structures, weak points, dashboard) is always one tap away.
- **Mixing:** once several minigames exist, a unit mixes them, so variety comes inside a unit,
  not just between units.
- Data-driven: the trail lives in a content file, so units and steps are added without code changes.

## Minigames

| # | Minigame | Core action | Language focus | Status |
|---|---|---|---|---|
| 0 | Carga (shooter variant) | a stream of bubbles: fly into the ordered object; shoot junk; destroy it → write its name | 68 everyday nouns with o / a (gender), first writing; spaced repetition | ✅ playable |
| 1 | Shooter | shoot / fly into the right target | demonstratives, contractions, articles, por / para | ✅ playable |
| 2 | Navigation | fly where you are told (top-down, visible speaker) | aqui / aí / ali / lá / cá, daqui / daí / dali, perto de, dentro de, atrás de, entre, esquerda / direita | planned (C) |
| 3 | Comms | listen, build the sentence from tiles (later: type) | listening, sentence building, recall | planned (D) |
| 4 | Cargo run | pick up and deliver | de / para / em / por, com / sem, action verbs, agreement | planned (E) |
| 5 | Battle replay | order events / pick the matching sentence | perfeito vs imperfeito, estava + gerúndio, tinha + particípio, quando / enquanto / antes / depois | planned (F) |
| – | Engineering, Tactical | manage systems / multi-step orders | precisar de, ter que, poder; primeiro, depois, se, porque… | later |

Navigation must show **where the speaker is**: aqui / aí / ali / lá depend on the speaker and
listener, not on fixed distances.

## Combat (Shooter+)

Combat adds excitement but must never compete with reading:
- **Combat breaks** come *between* questions: a short wave with no Portuguese, as reward and breather.
- **Boss fights** alternate: the boss's shield drops only on a correct answer, then you get to hit it.
- Never dodge bullets while a sentence is on screen. Combat intensity is adjustable (down to off).

## Progression and unlocks

- **Player:** XP and rank (Cadete → Comandante), from first-try correct answers; mastered words give less.
- **Language:** units open by passing bosses; mastery and review come from the learning data.
- **Hangar:** ships, trails, colours (cosmetic) and a few that change *how* you play (e.g. tractor
  beam for cargo runs). Never pay-to-win, no real money, no waiting timers, nothing that answers for you.

## Co-op (later)

Couch co-op on one screen with two controllers (shared boss fights or taking turns) needs no server.
Online co-op would need a backend, which the project avoids; not planned.

## Shared technical assets already present

Vector drawings for ship, asteroid, station, box, container, satellite, ring, portal,
nebula, planet, anomaly, orb, pod; particle explosions/sparkles; starfield with warp;
synthesized SFX and music; pt-BR TTS; keyboard + gamepad input.
