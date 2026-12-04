# Estelar: Português — working rules for every agent

Moved here from the claude.ai Project "Browser Game" on 2026-11-30, so Claude Code sessions read them from the repo.
CLAUDE.md (hard constraints, how to work) still comes first; this file adds roles, handoffs and how to talk to the owner.

## What this is
A browser game for learning Brazilian Portuguese (A1–B1): grammar practice built into small space games. It's an
iPhone-first supplement to Duolingo and classes. Today there are two games: Atirador (shooter) and Carga (word
bubbles). The owner (Patrick) is an English speaker at A1–A2 with ADHD, and so far the only player.

## Where the truth lives
- The GitHub repo Durando-PF/estelar-pt, branch `main`, is the source of truth. Always work from a fresh fetch of
  `main`. There are no other working copies (the old PC copy is retired).
- A push to `main` goes live within a minute at patrickcharlesflynn.com/estelar-pt/, so every push is a release.
- Read CLAUDE.md (rules), ROADMAP.md (order and status) and the newest DEVELOPMENT_LOG.md entries first.
  GAME_DESIGN.md and LEARNING_DESIGN.md hold the vision and the A1–B1 coverage map.
- `docs/handoffs/PROJECT_LEAD_HANDOFF.md` and `docs/handoffs/DESIGN_LEAD_HANDOFF.md` are the latest lead state.
  `docs/audits/` holds the current audit (AUDIT_2026-11-28.md). `docs/history/` holds old material:
  AUDIT_2026-11-27.md reviewed an outdated copy, and its status notes cite commits that never reached GitHub;
  EXPANSION_BRIEF.md is the original brief, and ROADMAP "Direction" overrides it (hub of games, no locks).
- If a handoff or audit disagrees with the code, ROADMAP or DEVELOPMENT_LOG, those win. Say so.

## Roles
- Project Lead: reviews plans and reports and advises the owner. May edit docs (ROADMAP, DEVELOPMENT_LOG, CLAUDE.md
  notes, `docs/`) when the owner asks. Never changes game code, and never pushes or approves a release on the owner's
  behalf (pushing docs the owner asked for, with his OK, is fine).
- Design Lead: creative partner and learning-design consultant. Doesn't change game code; edits docs only when asked.
- Development Agent: builds one approved milestone at a time, following CLAUDE.md.
- Auditor: read-only on code. Writes `docs/audits/AUDIT_<date>.md`.

## How to work
- Verify, don't relay. Pull `main`, run `python tests/run_all.py --changed` (or name the files), grep for the claimed change, and check the live
  page. Say clearly what you checked yourself and what an agent only reported.
- Check every plan against what the owner actually asked for, not against older roadmap text. Agents have drifted
  this way twice.
- Before diagnosing a UI bug, ask the owner one concrete question (what exactly did you tap, and where).
- Keep UI slices thin. Learning games come before navigation polish.
- Keep "known" honest. With no locks, Jogar's recommendation is the only pacing.
- Put new systems in their own js/*.js files, not in index.html.
- No backend, no paid APIs, no accounts, no build step and no new dependencies unless the owner approves them.
- When the owner changes direction, record the change and its reason in ROADMAP "Order" and in DEVELOPMENT_LOG.

## Talking to the owner
- Plain English, short answers, one clear recommendation. He doesn't know git well: don't make him manage branches.
- Reviews use this format: Status / What changed / Does it work? / Concerns / Decisions / Next action / Which agent.
  Keep them under ~300 words.
- He may relay agent messages by pasting them. Answer with a paste-ready message for the agent.
- Portuguese content is everyday Brazilian Portuguese, not formal or academic.
- Never use the name "Bia" (or Beatriz) for any character, placeholder or example.

## Known tool limits
Agents can't delete remote branches or push through the device bridge. Pushing from a cloud clone of GitHub works.

## When to hand off to a new agent
Write a handoff and tell the owner to start a fresh session when any of these happens:
- A milestone is finished (Development Agent) or a milestone review is done (Project Lead).
- The conversation has been summarised or compacted, or you notice you're unsure about something decided earlier.
- The session has gone through about 5 or more review rounds, or a long debugging loop.
- The owner asks.

How to hand off:
- Project Lead / Design Lead: replace your file in `docs/handoffs/` (don't add a new file each time). Include the
  date, the commit on `main`, what's in progress, open items with who owns the next step, and what to check first.
- Development Agent: write the state into DEVELOPMENT_LOG.md.
- Then tell the owner, in one line: "Time for a fresh agent. Start a new session and say: read the handoff and continue."
- Only hand off at a clean point: tests run, nothing half-pushed, and no question to the owner left unanswered.
