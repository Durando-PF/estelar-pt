# C1 — Estação prototype: plan (draft, 2026-11-30)

Status: **draft, waiting for the owner's OK.** Nothing is built yet. Written from ROADMAP C, GAME_DESIGN
"Estação rules", LEARNING_DESIGN "Estação grammar ladder" rung 1, and the Design Lead handoff.

## The one question

Is following shouted orders fun for 3 minutes? Everything here serves that test. If an idea doesn't help
answer it, it waits for C2+.

## What the player sees

- One room seen from above, filling the landscape stage. Two drop pads, one at each end of the room.
- One crewmate (placeholder name **Tripulante**; the owner picks the real name, never Bia / Beatriz). The
  crewmate stands on one pad and **walks to the other pad between some orders**.
- 4–5 crates (*caixas*) on the floor. You are a small robot that walks, picks up one crate, and puts it down.
- The crewmate shouts one order at a time, spoken (pt-BR voice) and shown in a speech bubble:
  - *Traz essa caixa pra cá!* — the crate near the crewmate → to the crewmate's pad
  - *Leva essa caixa pra lá!* — the crate near the crewmate → to the other pad
  - *Traz aquela caixa pra cá!* — the crate far from both of you → to the crewmate's pad
  - *Leva aquela caixa pra lá!* — the crate far from both of you → to the other pad
- One round ≈ 10 orders ≈ 3 minutes. No timer. Orders wait for you (they queue, they don't stack).

## Grammar rules (rung 1 only)

- **essa** = the crate near the speaker (the crewmate). **aquela** = the crate far from both the crewmate
  and you. Judged from where the crewmate stands *now*, never from fixed zones (fixes E7).
- **pra cá** = to where the crewmate is. **pra lá** = to the other pad. Because the crewmate moves, "cá" and
  "lá" swap sides during a round. That's the whole point of the rung.
- An order is only given when its words point to exactly one crate. Crates in the middle of the room (not
  clearly near or far) are never the target; they're distractors.
- No *esta* in Estação (E12: este / esse aren't scored against each other).

## What counts as a mistake

| What happened | Counted as | Effect |
|---|---|---|
| Delivered the wrong crate (e.g. *aquela* when it said *essa*) | `language` | crate lands where you put it; crewmate reacts (*Não, essa não! Aquela!*); you fix it |
| Delivered to the wrong pad (cá ↔ lá) | `language` | same: you see the result, then fix it |
| Picked up a crate and put it back down without delivering | nothing | free |
| Bumping into things, walking the long way, taking a long time | `aim` / nothing | never lowers anything |

Feedback by consequence, not point penalties. Mistakes are logged with the existing attempt log
(`m:'estacao'`). **No change to spaced-repetition memory in C1** (keeps "known" honest while this is
a test) and **no save-format change**; only an optional `meta` flag if needed, like `ouvirTold`.

## Help

After ~8 s with no progress the crewmate points at the right crate (counts as a hint). A "Mostrar texto"
style hint already exists in Ouvir; here the text is always shown in C1 (listening-only comes later).

## Controls (all three from day one)

- **Touch:** tap the floor to walk there; tap a crate to walk to it and pick it up; tap a pad to carry the crate
  there and drop it. No drag needed.
- **Keyboard:** arrows / WASD to walk, Space / Enter to pick up or drop, Esc to pause.
- **Controller:** stick to walk, A to pick up or drop, B / Start to pause.

## How it fits in

- Hub: the Estação place stops saying "em breve" and opens the round directly (tagged "Protótipo"). No map or
  units yet; that's H3b.
- End screen: orders done, mistakes, and one question for the play-test: **Foi divertido? 👍 / 👎**, logged.
- Graphics: simple flat shapes drawn on the canvas, like the rest of the game. Works with `Gráficos: Leves`.

## Files

- `js/estacao.js` (new): room, crewmate, crates, rules, update and drawing → `window.EstelarEstacao`.
- `content/estacao-pt.js` (new, pure data): order templates, crewmate reactions, English translations.
- `content/hub.js`: the Estação row becomes playable.
- `index.html`: small hooks only (start the round, call update / render while it runs, end screen).
- `tests/test_estacao.py` (new).

## Tests (`tests/test_estacao.py`) plus the full suite ALL PASS

- Hub → Estação starts a round; Esc / B leaves it; Atirador and Carga unchanged.
- Every generated order points to exactly one crate; *essa* / *aquela* follow the crewmate's position.
- When the crewmate moves, *cá* / *lá* swap.
- Wrong crate or pad = `language`; bumps and slowness never are; no memory change; save stays v4.
- One full order with keyboard, with controller, and with touch.
- Fits iPhone landscape; Leves mode and reduced motion work.

## Play-test and decision

1. Owner plays one round on iPhone, then Fran plays one.
2. Each answers: fun for 3 minutes? What was boring? Did *cá / lá* swapping make sense?
3. Go / no-go recorded in DEVELOPMENT_LOG. No-go → Reflexo (R) moves up, as ROADMAP says.

## Open questions for the owner

1. Crewmate name (placeholder "Tripulante" until you choose).
2. Round length: 10 orders OK, or shorter (6) for the first test?
3. OK to leave memory alone in C1 (results logged only)? Recommended: yes.
