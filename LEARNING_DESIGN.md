# LEARNING_DESIGN.md — Portuguese learning objectives and educational design

## Learner

**Audience:** anyone learning Brazilian Portuguese, A1–B1 first (B2 later), usually alongside Duolingo
or classes. The game gives fun, repeatable grammar practice; it doesn't teach lessons or cover a full
curriculum. Explanations are in English for now.

**First test case:** the owner, a native English speaker at A1–A2 with ADHD. Known difficulties:
demonstratives + contractions, prepositions, spatial expressions, verb conjugation,
sentence construction, listening, past-tense distinctions, connectors and sequencing,
and recalling learned structures independently. The ADHD focus rules (GAME_DESIGN) apply to everyone.

Target language: practical, everyday **Brazilian** Portuguese. Prefer spoken-standard
forms (*Se afaste*, *pra* in listening once introduced) and note formal alternatives.

**BP choices for every game:** *você* and *a gente* first; *dele / dela* for "his / her"; spoken object
pronouns in listening (*pega ele*, *me dá*), with the textbook form explained; *ir* + infinitive as the main
future; *pra* in speech.

## Principles

1. **Meaning before form.** Actions in the game carry the meaning (shoot it, fly into it,
   fly through it), so the grammar is felt, not just recognised.
2. **One new thing at a time.** Introduce forms in small batches. Nothing is locked (every topic is
   open), so pacing comes from the recommendation behind Jogar, the level badges and spaced review.
3. **Recognition → comprehension → recall.** Move from choosing a labelled option, to
   following an order, to listening without text, to building and typing the sentence.
4. **Errors teach.** Each mistake shows the right answer, a one-line reason, an English
   explanation on demand, and the structure returns soon in a *different* sentence.
5. **Spaced review.** Weak structures appear more often; mastered ones still return.
6. **Count only real language errors** (see "Error types").

## A1–B1 coverage map

**Worlds (W, owner 2026-12-01):** the Atirador groups its units by kind of grammar, each world A1 → A2 → B1 inside:
*Palavras pequenas* (u1–u8: esse / este / aquele + contractions, no / na / do / da, por / para / pelo, mixed),
*Verbos* (V: present tense, common irregulars, ser vs estar), *De quem é?* (PO: possessives, pronouns), *Coisas* (N: nouns you can't picture: meaning
and gender). Data:
`WORLDS` in `content/trail.js`.

Each topic with its main game and status. Levels are approximate. ✅ = playable today.

| Level | Topic | Main game | Status |
|---|---|---|---|
| A1 | demonstratives + contractions | Atirador | ✅ |
| A1 | articles, em / de contractions | Atirador | ✅ |
| A1 | everyday nouns + gender | Carga | ✅ |
| A1 | adjective agreement | Carga (colours: *o carro vermelho / a casa vermelha*, K2) / Atirador | partial |
| A1–A2 | ser / estar: the forms (A1, Verbos 4), which one (A2, Verbos 7: who / what someone is vs how / where they are now) | Atirador (Verbos world, V), later Alfândega | ✅ Atirador (V); Alfândega later |
| A1 | present tense, regular -ar / -er / -ir (eu, você / ele / ela, nós, vocês / eles / elas; *a gente*) | Atirador (Verbos 1–3, V) | ✅ (V) |
| A1–A2 | possessives (*meu, seu, nosso, dele / dela*), pronouns after a preposition (*para mim, comigo*) | Atirador (De quem é? world, PO) | ✅ |
| A1 | *tem* = there is | Estação | planned |
| A1 | question words | Alfândega | promising |
| A1 | informal commands | Estação, Reflexo | planned |
| A1 | numbers, prices (*quanto custa*), telling time, days and dates | Mercado, Alfândega (arrival times) | idea |
| A1–A2 | common irregular present (*ser, estar, ter, ir · fazer, poder, querer, dizer · vir, ver, dar, saber*) | Atirador (Verbos 4–6, V), Estação | ✅ Atirador (V); Estação planned |
| A1 | present progressive (*estou fazendo*) | Estação (what the crewmate is doing), Testemunha | idea |
| A1 | negation, double negation (*não tem nada*, *não vi ninguém*) | Alfândega | idea |
| A2 | place prepositions, aqui / aí / ali / lá | Estação | planned |
| A2 | por / para | Atirador / Estação | partial |
| A2 | verbs with fixed prepositions (*gostar de*, *precisar de*) | Estação | planned |
| A2 | object pronouns (spoken: *pega ele*, *me dá*) | Estação | planned |
| A2 | pretérito perfeito | Testemunha | promising |
| A2 | perfeito vs imperfeito, estava + -ndo | Testemunha | promising |
| A2 | *ir* + infinitive | Estação | planned |
| A2 | comparatives | Alfândega | promising |
| A2 | basic connectors | Testemunha | promising |
| A2 | *já / ainda / ainda não / nunca / sempre / às vezes* | Estação (*"Já levou? Ainda não."*), Testemunha | idea |
| A2 | quantifiers (*todo / tudo / algum / nenhum / muito / pouco*) | Mercado, Alfândega | idea |
| A2 | *com / sem*, *mais / menos … que* in requests | Mercado | idea |
| A2 | time expressions (*faz dois anos*, *desde*, *durante*, *há*) | Testemunha, Alfândega | idea |
| A2 | *ficar* (stay / become / be located / *fica bem*) | Estação, Alfândega | idea |
| A2 | diminutives (*-inho / -zinho*), spoken intensifiers | Mercado, listening layer | idea |
| B1 | polite requests (conditional + present subjunctive) | Estação | planned |
| B1 | tinha + particípio | Testemunha | promising |
| B1 | relative pronouns | Alfândega | promising |
| B1 | reported speech | Testemunha / Alfândega | promising |
| B1 | impersonal *se*, reflexives | Estação | planned |
| B1 | future subjunctive (*quando a porta abrir…*, *se der…*) | Estação (timed orders, rung 6) | idea |
| B1 | present subjunctive beyond requests (*espero que*, *é importante que*) | Estação, later Diplomacia | idea |
| B1 | personal infinitive (*pra eu fazer*, *antes de vocês saírem*) | Estação | idea |

"Planned" = in an approved milestone; "promising" = its game is not yet confirmed (ROADMAP R / T / AL);
"idea" = gap found 2026-11-30, not yet in any milestone (its game may itself be parked, e.g. Mercado).

## Verbos ladder (Atirador world 2, ROADMAP V ✅ 2026-12-02; plan `docs/plans/V_VERBOS_PLAN.md`)

Present tense only, A1–A2 (past tenses and *ir* + infinitive come later). Every question is a gap sentence whose
**subject decides the form**; the tiles are the same verb in the other persons (Verbos 7: ser vs estar).

| Unit | Badge | What the player decides | Memory items (forms) |
|---|---|---|---|
| Verbos 1 · -ar | A1 | the ending for the person: *falo / fala / falamos / falam* | `vb:ar:<person>` (4) |
| Verbos 2 · -er / -ir | A1 | the same with -er / -ir (*nós comemos* / *nós abrimos*) | `vb:er:…`, `vb:ir:…` (8) |
| Verbos 3 · Quem faz? | A1 | the person from any subject: names, nouns, *a gente*, *a Ana e eu*, *você e o Pedro* | the 12 regular forms |
| Verbos 4 · ser, estar, ter, ir | A1 | the irregular form | `vb:<verb>:<person>` (16; the verb *ir*: `vb:verbo-ir:…`) |
| Verbos 5 · fazer, poder, querer, dizer | A1 | the irregular form | 16 |
| Verbos 6 · vir, ver, dar, saber | A2 | the irregular form (*vem / vêm*, *vê / veem*) | 15 (*nós vimos* not asked) |
| Verbos 7 · Ser ou estar? | A2 | which verb: who / what someone is or is like (ser) vs how / where they are now (estar) | `se:quem`, `se:jeito`, `se:humor`, `se:lugar` |
| Verbos 8 · Tudo junto | A2 | everything mixed | all |

- **Persons:** eu · você / ele / ela · nós · vocês / eles / elas. *Tu* and *vós* are not taught (never a tile).
  *A gente* (from Verbos 3) takes the *ele* form and is recorded on it; *a gente falamos* is a wrong tile.
- **Why these memory items:** for a regular verb the skill is the ending rule, so one item per conjugation and person;
  each irregular form is its own fact, so one item per verb and person; ser vs estar is a choice of verb, so one item
  per use. A wrong tile is a language error on the question's item.
- **Exactly one right tile** (content-tested): an explicit subject before the gap, tiles = the same verb's other
  persons, computed from the verb table; only Verbos 7 offers the other verb, always with a clear cue (*hoje*, *agora*,
  *uma pessoa…*, *de Recife*, *na cozinha*). Real forms only, no non-words.
- **Native check:** every sentence with its tiles and ⚑ questions is in `docs/V_VERBOS_FRASES.md` (generated by
  `tools/make_verbos_frases.py`) for a Brazilian speaker to review.

## De quem é? ladder (Atirador world 4, ROADMAP PO ✅ 2026-12-02; plan `docs/plans/PO_DE_QUEM_PLAN.md`)

| Unit | Badge | What the player decides | Memory items |
|---|---|---|---|
| 1 Meu · 2 Seu · 3 Nosso | A1 | the form that matches the **thing** (meu / minha / meus / minhas) | `po:<owner>:m / f / mp / fp` (12) |
| 4 Dele, dela | A1 | the form that matches the **owner**; it comes after the thing | `po:dele / dela / deles / delas` |
| 5 Seu ou dele? | A2 | yours before the thing (*seu*), his / hers after it (*dele*) | `pd:seu / sua / dele / dela` |
| 6 Meu, seu, nosso ou dele? | A2 | which owner, from a question and its answer | `pq:eu / voce / nos / voces / ele` |
| 7 Comigo, para mim | A2 | the pronoun after a preposition | `pr:mim / comigo / nos / conosco / ele` |
| 8 Tudo junto | A2 | everything mixed | all |

- **Exactly one right tile:** each sentence has a kind that decides its wrong tiles. *Seu* is never a wrong tile when the
  owner is he / she (formal Portuguese accepts it), and gaps before a thing have no article (*meu carro* = *o meu carro*).
- **Native check:** `docs/PO_DE_QUEM_FRASES.md`.

## Ways of communicating (gaps found 2026-11-30)

The games so far have the player recognise forms, follow orders, write nouns, judge statements
(Alfândega) and, later, give orders (Comando). Not yet covered:

| Gap | What it is | Where it could go |
|---|---|---|
| **Asking questions** | the player only answers or obeys, never asks | Alfândega: pick which question to ask the traveller (*De onde você vem?* / *O que tem na nave?*); the right one brings the useful answer |
| **Social replies** | thanking, apologising, reacting (*Que pena!*, *Nossa!*, *Imagina*), *você* vs *o senhor* | Mercado customers: pick the fitting reply from 2–3 |
| **Casual fast speech** | *tá, tô, cê, pra, num, né* at natural speed | listening layer: an audio-only rung per game with reduced forms, text shown after |
| **Speaking** | saying the sentence aloud | Estação's speaking layer; iPhone Safari's built-in speech recognition needs no server, but recognition of learner accents is unreliable: prototype before committing, and never count a recognition failure as a language error |

## Estação grammar ladder (one rung per slice, ROADMAP C)

1. *essa / aquela* + *pra cá / pra lá* (prototype C1)
2. full demonstratives relative to the speaker; aqui / aí / ali / lá / cá, daqui / daí / dali
3. place prepositions: em cima de, embaixo de, dentro de, fora de, atrás de, na frente de, ao lado de,
   entre, perto de / longe de
4. origin / destination / route: de, para, por, pelo / pela, com / sem
5. two-step orders: primeiro… depois…, antes de, quando
6. se + present, negation, precisar de, ter que
7. B1 polite requests: *Você poderia…?*, *Preciso que você leve…* (conditional + first present subjunctive)

The crewmate is visible and moves, so demonstratives and place adverbs are judged from the speaker's
position, never from fixed distances. Estação contrasts *este / esse* (near a speaker) with *aquele*
(away from both), and *aqui / aí* with *ali / lá*, and no game scores *este* vs *esse* on its own (E12).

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
- **One rule for "known" (M3, audit N2): spaced-repetition memory is the single source of truth for "known"
  and "due".** A form or word is *known* when it survived at least one real, on-time review a day or more after
  it left learning (`MEM.known`: interval > 1 day). This one rule drives Jogar's "skip known units", the
  "Dominado ✓" toast, the Painel's *Dominadas* list, the boss step's extra weak forms, Treinar pontos fracos and
  the smaller XP for known items. *Due* = memory says it is time for a review (Revisão de hoje).
- **Variety in a round (2026-12-01):** weights pick the items, but in one run an item never comes twice in a row,
  at most 2–3 times in 8 (`roundCap`; a retest counts), and a step's words all come once when the pool fits in the
  run. A missed word still comes back more often, but never crowds the round.
- **Hinted answers (M3, audit N1):** a right answer given while the answer is on screen doesn't count toward
  memory (no streak, no growth; stats and box still update): fill-the-gap at hint tier 0 (`em + essa`, or the
  gloss) and every question in an Aprender step. (Carga never shows the English word before the answer: the picture
  is the help, the meaning comes in the feedback; owner, 2026-12-01.) A wrong answer counts
  the same, hinted or not. Writing (Carga) is recall and always counts.
- The box (0–5) stays for: hint tiers, the campaign (Ready for unlock = box ≥ 3 and ≥ 5 attempts; a level
  unlocks when all its forms are ready; campaign level cards) and the base selection weight (how weak a form is),
  which memory's factor then scales (due → often, safely in memory → rarely). `isMastered` (box ≥ 4, ≥ 8
  attempts, last-8 ≥ 85 %) is kept only there, never as "known".
- Selection weight rises with low box, recent errors and confusions; box-mastered forms keep weight 0.35.

## Known educational issues (audit, Nov 2026)

| # | Issue | Impact | Fix (milestone) |
|---|---|---|---|
| E1 | Hitting a wrong object by stray fire or flying over it counts as a language error | inflates errors, punishes aim | ✅ M1: blocked shots and bumps are `aim` (see heuristic below) |
| E2 | Timeouts count as language errors | same | ✅ M1: logged as `timeout`, no mastery change |
| E3 | No timestamps → no retention across sessions; a level can unlock in one sitting | allows bypass by cramming | spaced repetition (A3) adds dates and intervals. Boss gating is removed in H1 (no locks), so cramming is no longer a bypass risk, only a measurement one. ✅ M3: "known" needs one real review a day or more later, and hinted right answers don't count, so one sitting can no longer make a unit known (and Jogar skip it) |
| E4 | Reading vs listening not recorded | dashboard can't show it; can't target listening | ✅ M1: logged per attempt; Ouvir steps (A) measure listening; the listening layer across games extends it; dashboard view still to do |
| E5 | Response time includes flying time on "touch" orders | RT not a clean comprehension signal | record decision time (first move toward a target) separately (Later) |
| E6 | Sentence context not tracked | can't tell if a form is known only in one frame | log frame id per attempt; reward variety (Later) |
| E7 | Depth rows teach aqui/aí/lá as fixed distances; speaker position not shown | brief forbids implying fixed distances | keep in the shooter as a labelled simplification; Estação (C) teaches it with a visible, moving speaker |
| E8 | Note "nada de = nothing about" (Não sei nada disso) | misleading | ✅ M2: note is now "saber de = to know about" |
| E9 | *Afaste-se* is formal written order | less everyday | ✅ M2: frame D4 and the daquilo sentence use *Se afaste*; the note gives *Afaste-se* as the formal / written form |
| E10 | Only multiple-choice recognition and action; no recall | brief wants recall | Escrever (A2) is the first recall; the producing layer (tiles, typing) and Estação orders given by the player extend it |
| E11 | Hints drop by box only, never come back after a lapse except via box loss | fine; monitor | — |
| E12 | Spoken BP often uses *esse / essa / isso* for things near the speaker too, but from level 4 the shooter can show both an AQUI (este) and an AÍ (esse) target and scored choosing the other as `language` | inflated este>esse confusions and drilled a contrast natives blur | ✅ **Owner decision 2026-11-29** (after native-speaker feedback): choosing an *ess-* form where the *est-* form is expected, or the other way round (same preposition, gender and noun), counts as right for the run (score, stars), is logged `variant` and changes no memory either way. *Este / esse* vs *aquele* is still scored as before. The est- / ess- "Por quê?" texts say both are fine. Estação still contrasts *este / esse* vs *aquele* |
| E13 | Glosses "I don't believe **in** that / in what he said" for *Não acredito nisso / naquilo que ele disse* (and "I believe in this" for *Eu acredito nisto*) | unnatural English | ✅ M2: "I don't believe that", "I believe this", "I don't believe what he said"; note *acreditar em = to believe (a claim) / believe in* |

## Shared learning-item schema (target, from M1 on)

Every item, in any mode, should be describable as:

```
{ id, category, structure,        // e.g. 'demonstrative', 'nessa'
  level, prompt_pt, en, explanation_en,
  accept: [...] | condition,      // answers or a mission completion check
  mistakes: { wrong: why },       // common errors with explanations
  related: [...], prereq: [...],
  modes: ['shooter', 'estacao', ...] }
```

Today's tables already hold most of these fields implicitly. Making them explicit is deferred until a
second game (Estação) needs the shared schema.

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
