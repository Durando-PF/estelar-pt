# CH: weapon charging in the Atirador (plan)

Status: **approved 2026-12-03, built with `?dev` only; the owner played it and liked it; online only with `?dev`.**
Sentences: `docs/CARREGAR_FRASES.md`. Mockup: `docs/plans/CH_WEAPON_CHARGE_MOCKUP.html`.

**The player can** say a short everyday Portuguese sentence after reading only the English.

## What the player sees
1. **Shoot** *Eu ___ de um café* as today. The game reads the whole sentence aloud.
2. Two or more questions later, the tiles are gone and the ship waits: **"I need a coffee."** Type it or dictate it.
3. Right: the weapon charges. The next right shot is a big gold blast. Then play goes on.

## Rules
| Topic | Plan |
|---|---|
| **Where** | Verbos 1, steps Praticar and Revisar, Portuguese course only. No Aprender, Ouvir or Chefe. |
| **When** | In the pause after questions 4, 6 and 8 of 10. Only a sentence shot at least two questions ago, each once a round. None ready: no charge. In 150 simulated rounds of each step (new save), at least 98% had 2 or 3 charges (about 1 in 5 of all tasks). The owner decides about more, up to half, after playing. |
| **Charge** | Right first try, no Help: **gold shot** on the next right answer, +50 points. A wrong tile doesn't use it up. Anything else: a normal shot. The gold shot never shows or removes tiles. No change to stars or XP. Points can affect the score list. |
| **Help** | First press: first letters (*E… p… d… u… c…*). Second: word tiles. After a sentence is right on two different days, Help gives letters only (controller keeps tiles). |
| **Skip** | Always there. No penalty. |
| **Answer check** | **Right:** shown and read aloud. **Known mistake:** one short reason, the right sentence shown and read, then hidden for one retry. **Not understood:** "I don't know that answer" and one retry. It is never called wrong. After the retry, play always goes on. |
| **Accepted** | Dropped *eu*, missing accents, capitals, punctuation, *num / em um*, *por favor*, *obrigado*. Full list in the sentence file. Other ways of saying it (*Quero um café*) are "not understood". |
| **Touch** | Text box at the top, above the phone keyboard. Big buttons. Upright first; sideways uses one slim row. |
| **Keyboard** | Type, Enter sends, Tab reaches the buttons, Esc pauses. |
| **Controller** | Word tiles at once: D-pad moves, A picks, X removes, Y sends, B skips. Tiles give the words away, so it is a normal shot. Typing is always possible. |
| **🎤 Dictation** | Puts the cursor in the box and shows one tip: *Tap the 🎤 on your keyboard* (phone), *Win + H* (Windows), *your dictation shortcut* (Mac). First time: *set it to Portuguese (Brazil)*. It can't start dictation itself. Nothing is sent until the player presses Send. The device handles the voice, under its own privacy settings; some send audio to a company. |

## Saving
- Each sentence has its own memory, `say:<sentence>`, in `S.forms`. It never changes the shooting memory, accuracy, stars or Revisão.
- Only a right first try without Help counts up, once per real day. A known mistake brings it back sooner. Help, skip, retries and "not understood" change nothing.
- A day after a right answer, a **changed** sentence can come up (*I need help*). There are 6.
- **No save-format change:** new memory items in an existing table, as in K1, N and PO. So no version bump. Tests prove an old save opens and a new save survives export and import.
- Old game code ignores these items. Attempts go in the log as `qt:'charge'`.

## Only with `?dev` until the owner has played it
Without `?dev`, the game is exactly as now. `?dev` uses its own test save, so real progress is safe. Course `en`: unchanged.

## Build steps (after the yes)
1. Sentence data and checker, with about 100 test answers (right, known mistake, unknown).
2. Charge screen, Help, dictation tip, touch, keyboard, controller, sideways.
3. Timing, gold shot, memory, changed sentences.
4. New `test_charge.py`, full suite, inspector. Play it at desktop and iPhone sizes. Commit on the branch. **No push.**

## Tests
Never during a question · only after that sentence was shot · at most 3 a round · always a way on · gold shot used once, never helps find the word · three answer results · Help, skip and unknown give no credit · `vb:` memory untouched · old save opens · export / import · keyboard covers nothing · all inputs · nothing without `?dev` · `en` unchanged.

## What tests can't show
Real iPhone keyboard, real dictation, whether dictation "fixes" mistakes, natural Portuguese (the friend), and whether it sticks a day later (owner: one changed sentence without Help, next real day).
Trying it on the iPhone before release needs the PC and phone on the same Wi-Fi.

## Learning guide's 10 checks
1 yes · 2 yes, only for the gold shot, never to continue · 3 yes for credit; tiles give none · 4 yes, with a list; unknown is never wrong · 5 yes · 6 **waiting for the friend** · 7 no: *a gente* is a separate job, so no "we" sentences · 8 yes, 6 changed sentences · 9 yes · 10 list written, check not done.

## Changed from the first suggestions
20 sentences + 6 changed ones, all Verbos 1: with Verbos 2 added, one round in three had no charge.
