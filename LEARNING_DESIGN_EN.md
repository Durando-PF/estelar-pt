# LEARNING_DESIGN_EN.md — English for Portuguese speakers (direction `en`)

The mirror of LEARNING_DESIGN.md for **Estelar: English**. Plan and slices: `docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md`
(ROADMAP L). The principles, error types, memory and mastery rules of LEARNING_DESIGN.md apply unchanged;
this file holds only what differs.

## Learner

**Audience:** Brazilian Portuguese speakers learning English, A1–B1 first, usually alongside an app or classes.
Practice, not a course.

**The game speaks English; help speaks Portuguese.** Menus, orders, step names and spoken lines are in English
(immersion). Translations, "Por quê?" explanations, tips and the voice-setup help are in **Brazilian Portuguese**.

**Target language:** practical, everyday **US English** (spelling *color*, *center*; US vocabulary *apartment*,
*cell phone*; en-US voice). Contractions in normal sentences (*I'm*, *don't*, *it's*) as people speak; the full
form is never marked wrong. Flag UK-only words in a comment if one is ever used.

**Checking:** every English sentence is natural to a native speaker (the owner checks); every Portuguese
translation and explanation is checked by the owner's Brazilian friend before release (L6).

## Content rules (en pack)

1. Every sentence has a natural Brazilian Portuguese translation (`pt`) — what a Brazilian would really say,
   not a word-for-word copy.
2. Every gap item has a short explanation (`why`) in Portuguese: the rule in one line, plus why each wrong option
   is wrong when that's the common mistake.
3. One gap per sentence; one right answer. If two answers are natural (*on / at the weekend* — US vs UK), drop
   the sentence or mark the other as a `variant` (right for the run, no memory change, like este ↔ esse).
4. Wrong options are the mistakes Portuguese speakers really make, not random words.
5. Everyday topics and the game's space world, the same as the pt pack. No idioms before B1.
6. Item ids are saved in progress: never rename or reuse one.

## Gap item format (`engine:'gaps'`)

```js
{id:'place-in-country', s:'I live {_} Brazil.', a:'in', opts:['at','on'],
 pt:'Eu moro no Brasil.', why:'Países e cidades: in. (at = um ponto exato; on = em cima de uma superfície.)'}
```

Items live in `content/shooter-en.js`, grouped by topic (`art`, `place`, `time`). The learner and memory track
topic + answer word (`place:in`, `art:-`; `-` = no article, shown as —), so stars, review and the dashboard work as
in direction pt. At the start of a sentence the word after the gap is written in lower case (`'{_} life is hard.'`).
A topic has its words, a Portuguese gloss per word ("E as outras?") and a tip. Later: `var` (variant answers).
Pods are the answer plus the item's own `opts` only, so every option listed must be wrong in that sentence.

**Scenes** (a topic's optional `scene`): the same words as orders to act on. `zones` — two rows, near (this / these)
and far (that / those); `owners` — objects with crew name tags ("Fly to her ship."). Names are clearly male or
female for a Brazilian (Ana, Maria / Pedro, Lucas); pairs own *their* things.

## A1–B1 coverage map

**Worlds (W, 2026-12-01):** *Little words* (en-u1–u4: articles, in / on / at, this / that), *Whose is it?* (en-u5:
his / her / its / their), *Verbs* (en-u6: do / does). Data: `WORLDS` in `content/trail-en.js`.

Chosen for the mistakes Portuguese speakers make most (transfer errors). ✅ = playable.

| Level | Unit | Topic | Typical mistake it fixes | Main game |
|---|---|---|---|---|
| A1 | Carga 1–6 | everyday objects, the body, animals, people and jobs; writing the word (spelling) ✅ | vocabulary, spelling | Carga |
| A1 | 1 | a / an / no article ✅ | *The life is hard*, *I am engineer* | Atirador (gaps) |
| A1 | 2 | in / on / at — places ✅ | *in the bus*, *at Brazil* | Atirador (gaps) |
| A1 | 3 | in / on / at — time ✅ | *in Monday*, *on the morning* | Atirador (gaps) |
| A1 | 4 | this / that / these / those ✅ | *this ones*; near vs far | Atirador (zones) |
| A1 | 5 | his / her / its / their ✅ | *My sister and his car* (*seu / sua* agrees with the thing) | Atirador (instructions) |
| A1 | 6 | do / does / don't / doesn't ✅ (did later) | *You like?*, *She don't* | Atirador (gaps) |
| A1 | 7 | be vs have | *I have 20 years*, *I have hunger* | Atirador (gaps) |
| A2 | 8 | it / there — no hidden subject | *Is raining*, *Have a problem here* | Atirador (gaps) |
| A2 | 9 | countable or not | *informations*, *advices*, *a furniture* | Atirador / Carga |
| A2 | 10 | false friends | *actually*, *pretend*, *push*, *library*, *parents* | Atirador (gaps) |
| B1 | 11 | past simple vs present perfect | *I have seen him yesterday* | Atirador (gaps) |
| later | | Estação orders in English | following spoken orders | Estação |

**Release set (L6):** Carga 1–3 and units 1–5. Carga writes the English word alone (*car*, not *a car*): *a / an* is
taught where it matters, in unit 1. Units 6–11 are content-only additions afterwards.

## Notes per topic

- **a / an** is chosen by **sound**, not letter: *an hour*, *a university*, *an MBA*. Include a few of these.
- **Articles:** Portuguese uses the article where English drops it (general ideas, *o Brasil*, professions);
  English needs *a* before a job (*She's a doctor*).
- **in / on / at:** places — *in* a country / city / room / car, *on* a bus / plane / the street (US), *at*
  an address / home / work / school; time — *in* months / years / the morning, *on* days / dates, *at* clock
  times / night. US *on the weekend*.
- **this / that / these / those:** reuse the ship's zones. English has two distances: *this / these* = near
  (aqui), *that / those* = away (aí or lá); both far zones accept *that* in English. Explain that *aquele* has no
  separate word.
- **his / her:** follows the owner, not the thing — the opposite of *seu / sua*. Instruction scenes: "Shoot
  **her** ship" with a pilot beside each ship.
- **do / does:** questions and negatives need the helper; third person *-s* moves to *does* (*Does she like…*).
- **Pronunciation** is not graded; listening (Ouvir) uses the recorded en-US voice.

## Error types

As LEARNING_DESIGN.md: only misunderstanding **English** lowers memory; aim, action and timeouts are logged
apart. Hard constraint 8 reads "the language being learned" in direction en.
