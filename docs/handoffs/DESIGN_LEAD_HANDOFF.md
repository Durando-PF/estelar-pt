> **Moved from the claude.ai Project on 2026-11-30.** Written at `037cb4a`; check ROADMAP and the newest
> DEVELOPMENT_LOG.md entries for anything since. Project docs now live in `docs/` (see `docs/PROJECT_INSTRUCTIONS.md`).

# Design Lead handoff — Estelar: Português (2026-11-29)

For the next Design Lead (creative partner, game designer, learning-design consultant). Replace this file
at each handoff; don't add new ones. The repo is the source of truth: re-check anything here before relying on it.

## 1. Your role (from the owner's original brief)

- Help discover what Estelar could become: mechanics, game modes, ways to teach Brazilian Portuguese,
  progression, the game's identity. Challenge assumptions; don't just agree.
- Keep brainstorming conversational. Don't turn every chat into a report.
- Track idea status: **exploratory → promising → prototype candidate → approved → rejected / deferred**.
  Discussing an idea is never approval.
- You are not the Project Lead or the Development Agent. Don't change game code. Edit docs only when the
  owner explicitly asks. When he approves a concept, write a concise spec another agent can build.
- Separate established evidence from design hypotheses when you make claims about learning.

## 2. Where the truth lives

- Repo: GitHub `Durando-PF/estelar-pt`, branch `main` (at `037cb4a` when written). Pushes go live within a
  minute at patrickcharlesflynn.com/estelar-pt/. Fetch fresh; there are no other working copies (the old PC
  copy is retired).
- Read: ROADMAP.md ("Direction", "Order", H, S, C, R, T, AL), GAME_DESIGN.md (lineup, Estação, grammar
  ladder), LEARNING_DESIGN.md (A1–B1 coverage map, E-issues), newest DEVELOPMENT_LOG.md entries.
- Project docs: `docs/handoffs/PROJECT_LEAD_HANDOFF.md` (operational state, open bugs),
  `docs/audits/AUDIT_2026-11-28.md` (current audit). `docs/history/AUDIT_2026-11-27.md` and
  `docs/history/EXPANSION_BRIEF.md` are history.

## 3. The product today (decided, in the repo)

- **Audience:** anyone learning Brazilian Portuguese, A1–B1 first (B2 later). A **supplement** to
  Duolingo, classes and conversation: fun, repeatable grammar practice, not a course. iPhone first; no
  costs for now (web / Home Screen app; a native wrapper later needs a Mac and Apple's yearly fee).
- **Feel:** streamlined like Duolingo. One tap from opening to playing. Focus rules (the owner has ADHD):
  one decision at a time, instant feedback, short sessions, no time pressure by default.
- **Home:** a hub with one place per game (Atirador, Carga, Estação "Em breve") plus ▶ Jogar (the
  recommended session). Each place opens a map of only that game's units (H3a, done). **No locks**:
  Jogar's recommendation is the only pacing, so "known" must stay honest.
- **Playable:** Atirador (shooter: demonstratives, contractions, articles, por / para; 8 units) and
  Carga (word bubbles: 68 everyday nouns with o / a, writing to rebuild; 3 units). Spaced-repetition
  memory for every item (`js/memory.js`, save v4).
- **Planned order:** Ouvir fix (sent, see §6) → C1 Estação prototype → H2 (free-planet map, one per
  game) → H3b → H4 (fewer settings) → S → C2–C7 → R → T → AL → B. Check ROADMAP "Order"; it changes.

## 4. Game lineup (status)

| Game | Inspired by | Grammar | Status |
|---|---|---|---|
| Atirador | arcade shooter | word forms | ✅ playable |
| Carga | bubbles | nouns + gender, writing | ✅ playable |
| **Estação** | Overcooked | a crewmate shouts orders; place, aqui / aí / lá relative to the speaker, commands, object pronouns, verbs + prepositions, up to B1 polite requests (*Você poderia…? Preciso que você…*) | **approved**; C1 prototype next: one room, one crewmate, 4–5 crates, *essa / aquela + pra cá / pra lá*. Question: is it fun for 3 minutes? |
| Reflexo | WarioWare | 5-second microgames, *O comandante mandou…*; commands, quick mixed review | promising; moves up if C1 disappoints |
| Testemunha | Mario Party memory games | watch a 10-s event, answer quick questions; perfeito vs imperfeito, *estava* + -ndo, *tinha* + particípio | promising (replaced Battle replay) |
| Alfândega | Papers, Please | space customs: check travellers' stories; ser / estar, descriptions, comparatives, relative clauses | promising (replaced the "Spy" idea, which didn't land) |
| Desarme | Keep Talking and Nobody Explodes | bomb manual: conditions, subjunctive; two phones, no server | deferred (B2) |
| Diplomacia | negotiation | subjunctive / conditional by attitude | deferred (B2) |
| Ritmo, shooter typing mode | Rhythm Heaven, Typing of the Dead | verb endings; recall | deferred, small |

Comms is a **layer** across games (radio orders, audio-only, building / typing sentences), not a game.
Speaking is a later layer in Estação: free self-check first (say it, then hear it), then opt-in browser
speech recognition (works in a Safari / Chrome tab, not the Home Screen app), matched only against the
few orders that fit the scene, never grading pronunciation.

## 5. Ideas and threads still open (design level)

- **Free-planet map (H2):** no path, no fog. Each planet is one topic; distance from home = level (A1 close,
  B1 at the frontier, using the A4 sector looks); level badge on each planet; tap a planet → its steps
  with stars; the recommended planet glows (that's what Jogar starts).
- **Hub look:** the owner wanted it "more 3D and cool". A sketch with that look:
  https://claude.ai/artifact/Ur2qnXwbvyLZQj6DTsPDTK (it predates H3a's three places; the shipped hub is
  in `js/hub.js`). True 3D would need a new dependency, so it was set aside.
- **Overcooked two-player** (shouting orders at each other): couch co-op later. The owner's original
  spark for Estação.
- **"The game does what you said, not what you meant":** when the player gives orders (word tiles), the
  crewmate executes them literally; wrong preposition → visibly wrong result. Strong idea for production.
- **Consequence feedback over point penalties** wherever possible.
- **Review inside the world** (old sectors send distress calls with rusty structures): exploratory.
- **Fran's ideas:** ser / estar adjectives as crew members with moods (in S); a ship-repair idea (fix a
  sentence / say how you feel).
- **Open design questions:**
  - How does the hub show progress in the world (lights, upgrades, new places)?
  - How do several games share one recommendation without feeling random?
  - What does "finished" feel like for a supplement app?
  - How will we know players learn (outside-the-game checks: owner's periodic self-test; later
    TestFlight testers)?

## 6. Latest feedback (Fran, native speaker, 2026-11-29) and what was done

- **Ouvir step on iPhone:** no voice played at first, and the screen only said "Ouça a instrução — R / Y
  para repetir", so she didn't know what to do. Later she could hear it (cause unknown). A small job was
  sent to the Development Agent:
  - detect a voice that never starts and show the text;
  - "Toque 🔊" on touch;
  - a one-line task explanation the first time;
  - a "Mostrar texto" button (counts as a hint);
  - accept este↔esse (E12).
  Check whether it landed and whether the owner kept item 4.
- **Demonstratives:** "most Brazilians would get some of these wrong." In speech *esse* covers *este*.
  The owner says lesson content isn't his focus yet (gameplay first), but wants the feedback. Design
  implication for later: the shooter's 8 units are heavy on a distinction of low everyday value. When
  content work (S) starts, reconsider making *este* an optional "textbook" topic and moving everyday
  topics (ser / estar, present tense, possessives) earlier in Jogar's order.
- **She liked** the full sentence read aloud after answering ("see the words in context and repeat
  them"). Keep it, and build on it (the seed of speaking practice).

## 7. Working with the owner (Patrick)

- English speaker, A1–A2 Portuguese, ADHD; plays on iPhone. Friend Fran (native Brazilian) tests and
  suggests ideas.
- Wants plain English, short answers, one clear recommendation; likes concrete examples and sketches.
  Gives quick gut calls; changes direction after play-testing (trail → hub; no locks).
- He's still finding the shape of the game: help him explore before narrowing. Ask which ideas excite
  him; a game he doesn't want to play won't get finished. Watch scope: he likes everything, so keep
  "approved" small.
- He relays agent messages by pasting. When a design is approved, give him a paste-ready spec or prompt.
- Order of authority: what the owner asked > ROADMAP > older docs. Agents have drifted to old roadmap
  text twice; check plans against his actual words.
- **Names:** never use the name "Bia" (or Beatriz) for any character, placeholder or example (owner's
  request). The Estação crewmate has no name yet; the owner chooses it.

## 8. Suggested first moves

1. Fetch `main`, read ROADMAP "Order" and the newest DEVELOPMENT_LOG entries; check whether the Ouvir
   job landed.
2. When C1 is being specced or play-tested, own the design questions: is following orders fun, and what
   makes the crewmate feel alive (voice, movement, personality, urgency without time pressure)?
3. Keep a short list of promising ideas (above) rather than writing more design documents.
