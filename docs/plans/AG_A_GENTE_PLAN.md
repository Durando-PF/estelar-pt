# Plan: *a gente* instead of *nós*

Status: **built 2026-12-03, not pushed** (owner's yes to build). Changes from this plan: DEVELOPMENT_LOG.
Owner, 2026-12-03: too many lessons use *nós*. Sentences to check: `docs/A_GENTE_FRASES.md`.

**The player can** say "we" the everyday way: *a gente fala*, not *nós falamos*.

## What changes
| Where | Now | After |
|---|---|---|
| **Verbos 1–8** | 65 answers use the *nós* form, 5 use *a gente* | 73 *a gente*, 0 *nós* (65 replaced, 3 new with *vir*, 5 already there) |
| **Wrong tile** | any other person | the *nós* form (*falamos*) is always one of the wrong tiles when the subject is *a gente* |
| **Por quê?** | explains *a gente* | same, plus one line: *nós falamos* is correct too, but this sentence says *a gente* |
| **Verbos 3 title** | *Quem faz? · a gente, a Ana e eu* | *Quem faz? · a gente e nomes* |
| **Other lessons** | 4 Coisas sentences and 2 Atirador sentences say "we" with a *nós* verb outside the gap | reworded with *a gente*, same answers, same ids |
| **De quem é? 7** | 16 "us" answers: 8 *nós*, 8 *conosco* | **part 2:** *para a gente*, *com a gente* |

**Stays:** *nosso* (our) · *Vamos!* meaning "let's" · the English course.

## Part 2: De quem é? 7
The gap comes after the small word: *Eles vão jantar com ___* → **a gente**. Wrong tiles: *conosco, nos, nosso*.
*nós* is **not** a wrong tile here: *para nós* is also right, and one question must have one right answer.
Done after part 1, so the friend can check each part alone. The test word list that bans *a gente* there changes too.

## Saved progress
- *A gente* gets its own memory: `vb:ar:gente`, `vb:ser:gente` and so on. Knowing *falamos* doesn't mean you know *a gente fala*, so it starts as new.
- The 5 existing *a gente* sentences move to that memory. *Ele / ela / você* memory keeps what it has.
- Old `vb:…:nos` memory **stays in the save, unused**. Nothing is deleted. Stars, XP, rank and finished lessons don't change.
- "Known" and "due today" counts drop a little, because *nós* items no longer count. Part 2 does the same with `pr:gente` and `pr:comgente`.
- No save-format change, so no version bump. A test opens an old save and checks that stars and old memory are the same.
- New sentences get new ids. Old ids are never used again.

## Build steps (after the yes)
1. `content/verbs-pt.js`: the 68 sentences (`p:'ele', ag:1`). Form key gets `:gente` (`vFormOf`), except *ser / estar* questions, which keep `se:…`.
2. `content/trail.js`: lesson word lists use `:gente` instead of `:nos`. Verbos 6 gains `vb:vir:gente`. Step ids don't change.
3. Hints, Por quê?, dashboard names.
4. The 6 other sentences.
5. Tests, `make_verbos_frases.py`, recordings (about 70 new lines, Azure, free plan), docs.
6. Part 2 the same way.
7. Commit on the branch. **No push without the owner's yes.**

## Risks
- Some sentences may sound odd. The friend checks `docs/A_GENTE_FRASES.md`; nobody else can say.
- *Nós* verb forms stay only as wrong tiles, so the game teaches you to recognise them, not to use them.
- The game no longer asks *A Ana e eu moramos*. Real Brazilians use it, but it needs the *nós* form.

## Tests
One right tile per question · no *nós* answer in Verbos · the *nós* tile shown with *a gente* · every lesson list has at least 3 sentences per item · old save untouched · Jogar, Revisar and Chefe still work · full suite · inspector.

## Left for later
Charging "we" sentences (after this) · *a gente está atrasado / atrasados* · *da gente* for "our".
