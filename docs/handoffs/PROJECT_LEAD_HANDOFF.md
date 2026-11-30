> **Moved from the claude.ai Project on 2026-11-30.** Written at `e8976fe`; `main` has moved on since (at the move:
> `dd3128b`, voice-end freeze fixed, next is C1). Read the newest DEVELOPMENT_LOG.md entries before trusting §2–§3.
> Project docs now live in `docs/` (see `docs/PROJECT_INSTRUCTIONS.md`).

# Project Lead handoff — Estelar: Português (2026-11-29, afternoon)

For the next Project Lead. Your role prompt and the project instructions still apply; this note gives the state,
the history behind it, and what has worked with this owner. The repo is the source of truth: re-check before acting.

## 1. Where the truth lives

- **Repo:** GitHub `Durando-PF/estelar-pt`, branch `main`. Pushes go live within a minute at
  https://patrickcharlesflynn.com/estelar-pt/ (GitHub Pages serves `main` only: there is no preview site, so
  "test before pushing" means tests, and the owner's iPhone check comes right after the push).
- **Read first:** CLAUDE.md, ROADMAP.md ("Order", H, C), the newest DEVELOPMENT_LOG.md entries.
- **Project docs:** `docs/handoffs/DESIGN_LEAD_HANDOFF.md` (design lead's state; Fran's feedback; game lineup),
  `docs/audits/AUDIT_2026-11-28.md` (current audit). `docs/history/AUDIT_2026-11-27.md` and
  `docs/history/EXPANSION_BRIEF.md` are history.
- **No other working copies.** Fetch `main` fresh.

## 2. Current state (main at `e8976fe`; I ran the full suite there: ALL PASS, 10 suites incl. new test_listen.py)

Recent commits, all verified by me (pulled, read the diff, ran the tests):
- `a761e9f` **H3a ✅ choose your game.** Hub home screen (`content/hub.js`, `js/hub.js`): Atirador, Carga, Estação
  "Em breve"; each opens a map filtered to its game; ◂ Início / Esc / B; step cards and run labels name the game; runs
  return to their game's map. Extras the agent added (recommended keeping; owner hasn't objected): a map's Jogar and
  the summary's "Próximo" stay inside that game. Hub is hidden and its CSS animations stop during play (checked).
- `037cb4a` **Fix:** Enter after a written answer in Carga was sometimes lost (20 ms focus race; I found it as a flaky
  `test_objects.py`, 3/9 failures). Verified 5/5 + full suite after the fix.
- `e8976fe` **Ouvir robustness + E12** (from Fran's iPhone feedback, via the Design Lead; I corrected the job message):
  voice that never starts (`onstart` within ~2 s) → text appears with "Sem som? O texto apareceu."; speech primed in the
  tap that starts a run; touch hint "Toque 🔊 para ouvir de novo"; first-Ouvir-run line; "Mostrar texto" (button / T /
  LB) counts as a hint. **E12 (owner decision 2026-11-29):** este↔esse swaps count as right for the run, logged
  `variant`, no memory change; aquele still scored. Save: only an optional `meta.ouvirTold` flag (no version bump,
  same pattern as `touchHinted`). Agent's calls: auto-shown text also counts as a hint (I agree: keeps "known" honest);
  Atirador's first-run line says "Ouça e atire…" / "Ouça e faça…".

## 3. Open items

| Item | Next step owner | Notes |
|---|---|---|
| iPhone check of the Ouvir fix | Owner | Carga → Unidade 0 → Ouvir: silent switch on (Mostrar texto works, hint says 🔊), sound on (voice, text hidden), first-run line once. Note: a muted phone probably still fires `onstart`, so auto-show only covers blocked speech; the button is the safety net. |
| iPhone check of the hub | Owner | Home Screen icon, portrait and landscape. Not done yet as far as I know. |
| **C1 Estação prototype** | Project Lead → Dev Agent | Next milestone. Draft the assignment from ROADMAP C and LEARNING_DESIGN's Estação ladder, rung 1 only (*essa / aquela* + *pra cá / pra lá*; one room, one crewmate, 4–5 crates; "fun for 3 minutes?"). Touch, keyboard, controller; language vs gameplay errors separate; owner + one other player (Fran) play-test → go / no-go in the log. New code in its own `js/*.js` file. Coordinate the fun/feel questions with the Design Lead. Note E12 now: Estação contrasts este/esse vs aquele, consistent with the new scoring. |
| iPhone stalls (~0.32 s, rare, at order / answer moments) | Owner | Suspect voice start. Test: Só texto, Zerar probe, 2 min, Copiar. The Ouvir job changed speech start (priming, no cancel before speak); worth re-measuring. Fix is its own small job. |
| Stale branch `maintenance/audit-fixes` | Owner | GitHub → Branches → bin icon. Still there. |
| Revisão on a map mixes both games | Later (H2) | Known limitation of H3a. |
| Audit F5 (touch everywhere) | Settled in practice | Close as "keep" when docs are next touched. |
| Audit N7, N9 | Fold into milestones | New systems in their own files (H3a did this). |
| Fran's demonstratives point | Design Lead / S | Shooter units lean on a low-value contrast; reconsider order when content work starts. |

## 4. The owner

- Patrick: English speaker, A1–A2, ADHD, iPhone, the only player apart from Fran (native Brazilian tester).
- Plain English, short answers, one recommendation. Review format: Status / What changed / Does it work? / Concerns /
  Decisions / Next action / Which agent, under ~300 words. Ends with a paste-ready message for the agent.
- He relays messages from the Development Agent **and the Design Lead**; review both. The Design Lead's job messages
  can need technical fixes (this session: "don't push until the owner tries it" was impossible with Pages; the este/esse
  change was not "one line" and needed exact scoring rules).

## 5. What worked / what went wrong

- **Verify, don't relay.** This session the agent's "ALL PASS" hid a flaky test that was a real bug. Re-run suspicious
  tests several times and compare with the previous commit (`git worktree add /tmp/old <sha>`); Checker failures only
  print at the end, so a crash hides them (now fixed in test_objects only).
- Check plans and reports against the owner's actual request (agents drifted twice before).
- Ask one concrete question before diagnosing UI bugs.
- Development Agents now hand off after each job; each new job needs a self-contained message.
- Tool limits: agents can't delete remote branches or push via the device bridge; `gh api` for Pages status is blocked
  by the proxy, and WebFetch only sees page text (can't confirm script tags on the live page).

## 6. Suggested first moves

1. Fetch `main`, run the suite, read the newest DEVELOPMENT_LOG entries.
2. Ask the owner for his iPhone results (Ouvir + hub). Fix anything as its own small job.
3. Draft the C1 assignment (see §3), check it with the Design Lead's §8 questions, send to a fresh Development Agent.
4. Suggest a short independent audit after C1, not before.
