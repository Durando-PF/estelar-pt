# K — Carga orders that mean something: verbs and colours (plan)

Status: **approved 2026-12-01** ("Yes, build K1 then K2"); K1, K2 and K3 done 2026-12-01 (see DEVELOPMENT_LOG). Mockup: https://claude.ai/artifact/JYBASLxDDiA9x2W3MPBX3N (frames rendered from the real game).


Owner request (2026-12-01): Carga should make you do what the order says ("shoot this, grab that"), not just collect.
Owner chose **verbs and colours**; positions ("the one to the left of…") stay with Estação (C3, place prepositions).
This reverses two earlier decisions on purpose: "Carga plays exactly as before" (CS) and "orders belong to Estação"
(Atirador words-only note) — for verbs and colours only.

## Today
Every order is a grab: *Pegue / Busque / Recupere a casa!* = fly into it. Shooting the ordered bubble destroys it
(−25, then write its name); shooting any other bubble is free (clearing the way). Only the noun is learned; the verb
never changes what you do.

## K1 — verbs that matter
- Two verb groups in the content (`ORDERS` in `content/objects-pt.js`, each row gets `act`):
  - **grab** (fly into it): *Pegue {X}!*, *Busque {X}!*, *Recupere {X}!*, *Colete {X}!*
  - **shoot** (ATIRAR at it): *Destrua {X}!*, *Atire n{X}!* (no / na: the article contracts), *Exploda {X}!*
  English course: *Grab / Get / Collect the {X}!* and *Shoot / Destroy / Blast the {X}!*.
- Which steps: **Aprender** stays grab only (first contact with the nouns). From **Praticar** on, about half the orders
  are shoot orders. The first shoot order of a player shows a one-time line: "Novo: *Atire / Destrua* = use ATIRAR".
- Rules (language vs gameplay, hard constraint 8):
  - grab order: fly into the target = right. Shoot the target = **verb mistake** (it's destroyed; you write its name
    as today). Shooting other bubbles stays free.
  - shoot order: shoot the target = right. Fly into the target = **verb mistake** (it bounces off). Shoot a wrong
    bubble = **noun mistake** (unless a target was right behind it: aim, not counted). Flying into other bubbles:
    a bump, not counted.
  - A verb mistake is recorded on the **verb** (its own memory item, e.g. `cmd:shoot`), never on the noun: knowing
    *a mochila* stays measured right. It does count as a miss for the run's stars (it is misreading Portuguese).
  - Feedback names what happened: "✖ Você pegou a mochila. *Atire* = shoot it." / Por quê? explains the verb.
- Also: the first-run touch hint in Carga says "Arraste para mover · ATIRAR para atirar" (today it can say "toque
  numa palavra para atirar", which is Atirador only).

## K2 — colours with gender agreement
- Bubbles get one of four colours, clearly filled (not only the ring): **vermelho / vermelha**, **amarelo / amarela**,
  **roxo / roxa** (they agree with the noun) and **azul** (the same for both: also worth learning). Chosen to differ in
  lightness too (not red vs green).
- From **Praticar** on, about one order in three names a colour: *Pegue o carro vermelho!* / *Atire na chave
  amarela!*, always with the same noun in another colour on screen, so the colour word matters.
- Wrong colour, right noun = **colour mistake** (its own item, e.g. `cor:vermelho`); the noun's memory is untouched.
- Por quê? explains the agreement: *o carro vermelho* / *a casa vermelha*; *azul* doesn't change.
- English course: *the red car* (no agreement), same rules.
- The write step stays the noun with its article (no colour) — writing agreement could come later.

## What doesn't change
Steering, ATIRAR, the stream, bubbles blocking the path, writing, stars, Revisão of the nouns. No save-format change:
the new items live in `S.forms` like any other (the map already takes any key). Old progress untouched.

## Slices
1. **K1** verbs (content rows, `genObj` picks the act, `answer` / `objShot` rules, verb memory items, feedback and
   Por quê?, touch hint), tests, both courses, iPhone check, push.
2. **K2** colours (bubble colours and drawing, colour orders with a same-noun decoy, colour items, Por quê?), tests,
   push.
3. **K3** docs (GAME_DESIGN, LEARNING_DESIGN, ROADMAP), full suite, push.
