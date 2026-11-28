# LEARNING_DESIGN.md — Portuguese learning objectives and educational design

## Learner

Native English speaker, Brazilian Portuguese A1–A2, ADHD. Known difficulties:
demonstratives + contractions, prepositions, spatial expressions, verb conjugation,
sentence construction, listening, past-tense distinctions, connectors and sequencing,
and recalling learned structures independently.

Target language: practical, everyday **Brazilian** Portuguese. Prefer spoken-standard
forms (*Se afaste*, *pra* in listening once introduced) and note formal alternatives.

## Principles

1. **Meaning before form.** Actions in the game carry the meaning (shoot it, fly into it,
   fly through it), so the grammar is felt, not just recognised.
2. **One new thing at a time.** Introduce forms in small batches; unlock the next batch
   only after the current one is stable.
3. **Recognition → comprehension → recall.** Move from choosing a labelled option, to
   following an order, to listening without text, to building and typing the sentence.
4. **Errors teach.** Each mistake shows the right answer, a one-line reason, an English
   explanation on demand, and the structure returns soon in a *different* sentence.
5. **Spaced review.** Weak structures appear more often; mastered ones still return.
6. **Count only real language errors** (see "Error types").

## Current content (Mode 1)

43 word forms in 8 levels:

| Level | Forms |
|---|---|
| 1 | essa, nessa, dessa |
| 2 | esse, nesse, desse |
| 3 | isso, nisso, disso |
| 4 | esta/nesta/desta, este/neste/deste, isto/nisto/disto (3 batches) |
| 5 | aquela/naquela/daquela, aquele/naquele/daquele, aquilo/naquilo/daquilo |
| 6 | no, na, do, da · nos, nas, dos, das |
| 7 | pelo, pela, pelos, pelas · por, para, em, de |
| 8 | everything mixed |

Content tables in `content/shooter-pt.js`: `FRAMES` (verb + preposition frames with nouns and
"safe wrong" prepositions for distractors), `NEUTRAL` (isso/isto/aquilo sentences),
`PREPITEMS` (bare prepositions), `NOUNS` (gender, plural, English, picture kind),
`INSTR_DEM` / `INSTR_NEU` / `INSTR_ART` (instruction templates), `COLORS`.

## Current learner model (as implemented)

- Per form: attempts, correct, a box 0–5 (+1 right, −2 wrong), last 20 results, response time.
- Confusions: `expected>chosen` counts; confused words are offered first as distractors.
- Mastered = box ≥ 4, ≥ 8 attempts, last-8 accuracy ≥ 85 %.
- Ready (for unlock) = box ≥ 3 and ≥ 5 attempts. A level unlocks when all its forms are ready.
- Selection weight rises with low box, recent errors and confusions; mastered forms keep weight 0.35.

## Known educational issues (audit, Nov 2026)

| # | Issue | Impact | Fix (milestone) |
|---|---|---|---|
| E1 | Hitting a wrong object by stray fire or flying over it counts as a language error | inflates errors, punishes aim | ✅ M1: blocked shots and bumps are `aim` (see heuristic below) |
| E2 | Timeouts count as language errors | same | ✅ M1: logged as `timeout`, no mastery change |
| E3 | No timestamps → no retention across sessions; a level can unlock in one sitting | allows bypass by cramming | add last-seen dates, require success on ≥ 2 different days to master (Later: smart review); units open via boss steps (A) |
| E4 | Reading vs listening not recorded | dashboard can't show it; can't target listening | ✅ M1: logged per attempt; Ouvir steps (A) and Comms (D) measure listening; dashboard view in D |
| E5 | Response time includes flying time on "touch" orders | RT not a clean comprehension signal | record decision time (first move toward a target) separately (Later) |
| E6 | Sentence context not tracked | can't tell if a form is known only in one frame | log frame id per attempt; reward variety (Later) |
| E7 | Depth rows teach aqui/aí/lá as fixed distances; speaker position not shown | brief forbids implying fixed distances | keep in Mode 1 as a labelled simplification; Mode 2 teaches it properly with a visible speaker and listener |
| E8 | Note "nada de = nothing about" (Não sei nada disso) | misleading | ✅ maintenance 2026-11-28: note is now "saber de = to know about" |
| E9 | *Afaste-se* is formal written order | less everyday | ✅ maintenance 2026-11-28: frame D4 and the daquilo sentence use *Se afaste*; the note gives *Afaste-se* as the formal / written form |
| E10 | Only multiple-choice recognition and action; no recall | brief wants recall | Mode 7 + typed answers (later) |
| E11 | Hints drop by box only, never come back after a lapse except via box loss | fine; monitor | — |
| E12 | Este vs esse is scored: from level 4 a scene can hold both an AQUI (este) and an AÍ (esse) target, and choosing the other is a `language` error, although everyday BP often uses *esse* for both | may inflate este>esse confusions and drill a contrast natives often blur | explained, maintenance 2026-11-28: the est-/ess- "Por quê?" texts and the "why not" line say this is the textbook / written contrast the game checks and that speech often uses *esse* for both. **Scoring unchanged; owner decision pending** (keep scoring it, or stop counting este↔esse as `language`). Navigation (C) can contrast *este / esse* vs *aquele* with a visible speaker instead |
| E13 | "Believe in" glosses where the sentence means believing a claim (*Eu não acredito nisso / Eu acredito nisto / Eu não acredito naquilo que ele disse*) | unnatural English, wrong meaning | ✅ maintenance 2026-11-28: "I don't believe that", "I believe this", "I don't believe what he said"; note "acreditar em = to believe (a claim) / believe in" |

## Shared learning-item schema (target, from M1 on)

Every item, in any mode, should be describable as:

```
{ id, category, structure,        // e.g. 'demonstrative', 'nessa'
  level, prompt_pt, en, explanation_en,
  accept: [...] | condition,      // answers or a mission completion check
  mistakes: { wrong: why },       // common errors with explanations
  related: [...], prereq: [...],
  modes: ['shooter', 'nav', ...] }
```

Today's tables already hold most of these fields implicitly; M1 makes them explicit
without changing what the shooter shows.

## Error types (implemented in M1)

| Type | Counts against mastery? |
|---|---|
| `language` — deliberately chose/followed the wrong form | yes |
| `action` — right target, wrong action (shot instead of collected) | yes, as comprehension of the verb |
| `aim` — stray shot or collision not aimed at a candidate | no |
| `timeout` | no by default (logged) |
| `skip` | no (logged) |

**How a miss is classified** (`classifyMiss`, instruction questions only; a wrong pod in a
fill-the-gap question is always `language`):
- Shot in a "fly in / collect" order → `action`.
- Shot hit an object while the real target was directly behind it → `aim` (blocked).
- Touched an object while barely moving (it landed on the ship) → `aim`.
- Touched an object that wasn't the one the ship was heading toward over the last 0.35 s → `aim`.
- Otherwise → `language`.
An `aim` event shows "desvio", keeps the question open and costs nothing. Known limits:
a deliberate wrong shot with the target right behind it is forgiven; flying in a straight
line through a row counts the first object as the choice.

## Mastery (target)

Per structure, combine: first-attempt accuracy (recent window), attempts, response time,
recent and repeated errors, number of **distinct days** with success, and number of
**distinct contexts** (frames/modes). Mastered requires spaced success (≥ 2 days) and
≥ 2 contexts. Mastered items return at expanding intervals.
