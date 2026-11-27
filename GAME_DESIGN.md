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
  2 options early, 3 later. The hint fades: `(em + essa)` → `(? + essa)` → word family.
- *Instrução:* a spoken/written order. Targets sit in three depth rows labelled
  LÁ / AÍ / AQUI (demonstratives), or are coloured objects (articles, `pelo`, `para`).
  Actions: *Atire / Destrua* = shoot; *Pegue* = fly into it; *Pegue a energia de…* =
  collect the orb tethered to it; *Passe pelo…* = fly through; *Vá para…* = fly to.

**Feedback loop:** correct → points (speed bonus × combo), full sentence read aloud.
Wrong → −25, target marked, short explanation, must hit the marked target (or skip);
the structure returns 2–4 questions later in a different sentence.

**Structure:** Campaign (levels 1–8 unlock by readiness), level select, custom
structure selection, "weak points" practice, progress dashboard, settings
(text / audio / both, voice, speech rate, game speed, timer, instruction mix, sfx/music,
graphics quality), pause, end-of-round summary.

**Touch (phones, tablets, landscape):** drag anywhere to steer (the ship follows the finger),
hold ATIRAR to shoot, tap the highlighted message to continue, Pular to skip after a miss,
⏸ pause, 🔊 repeat, ⛶ full screen. In portrait, menus re-flow; play asks you to turn the phone.

**Controls:** arrows/WASD, Space shoot, R replay, E explain, Enter skip, Esc pause,
F fullscreen. Xbox: stick/D-pad, A shoot, Y replay, B skip, X explain, Start pause; menus
navigable with D-pad + A/B.

## Planned modes (summary — details in the expansion brief)

| # | Mode | Core verb | Language focus |
|---|---|---|---|
| 1 | Arcade Shooter | shoot the right target | demonstratives, contractions, prepositions |
| 2 | Navigation Academy | fly where you are told (top-down, free movement) | aqui/aí/ali/lá/cá, daqui/daí/dali, spatial prepositions, esquerda/direita |
| 3 | Rescue & Cargo | carry people/cargo between places | em/de/para/por, com/sem, action verbs, agreement |
| 4 | Engineering | manage 3–4 ship systems in emergencies | precisar de, ter que, poder, conseguir, querer, negation, object pronouns |
| 5 | Battle Reconstruction | order/interpret short animated events | perfeito vs imperfeito, estava + gerúndio, tinha + particípio, quando/enquanto/antes/depois |
| 6 | Tactical Operations | execute multi-step orders in order | primeiro, depois, antes de, então, enquanto, quando, porque, por isso, mas, se |
| 7 | Communications | listen, rebuild, type | listening-only, sentence construction, typed recall |

Mode 2 must show **where the speaker is** (a commander's station/ship on the map), because
aqui/aí/ali/lá depend on the speaker and listener, not on fixed distances.

## Persistent universe (later)

Galaxy map → sectors → missions. Completed sectors stay replayable for practice.
Sector unlocks require *language* progression, not just mission completion.

## Progression and economy (later)

- **Player progression:** XP, credits, ranks (Cadete → Comandante).
- **Language progression:** separate; unlocked by demonstrated, retained comprehension.
- **Hangar:** ships, engines, weapons, shields, cargo, scanners, cosmetics. Upgrades add
  variety (e.g. a tractor beam enables new cargo missions) and never answer for you.
- No real money, no pay-to-win, no grinding walls, no timers to wait out.

## Shared technical assets already present

Vector drawings for ship, asteroid, station, box, container, satellite, ring, portal,
nebula, planet, anomaly, orb, pod; particle explosions/sparkles; starfield with warp;
synthesized SFX and music; pt-BR TTS; keyboard + gamepad input.
