# ROADMAP.md — milestones, dependencies, priorities

Status: ✅ done · 🔜 next · ⏳ later. Each milestone ends with tests passing,
the shooter play-tested, DEVELOPMENT_LOG.md updated and a Git commit.

## M0 — Baseline and documentation ✅
- Git repo with the working game committed untouched (tag `v1.0-baseline`).
- CLAUDE.md, GAME_DESIGN.md, LEARNING_DESIGN.md, ROADMAP.md, DEVELOPMENT_LOG.md.
- `tests/smoke_test.py` passing.

## M1 — Foundation, no gameplay changes ✅
Goal: make the game safe to extend. The shooter must look and play the same.
- **Save v2 + migration.** v1 saves migrate losslessly; unknown/newer versions are
  backed up (not wiped). Profile gets room for modes, player progression, settings.
- **Attempt log.** Each answer records: form, item/frame id, mode, modality
  (text / audio / both), error type (language / action / aim / timeout / skip),
  decision time, timestamp. Bounded size.
- **Error separation.** Stray-fire and fly-over hits become `aim` (don't touch mastery);
  timeouts become `timeout`. *This is the one small, deliberate behaviour change.*
- **Content out of code.** Move grammar tables to `content/shooter-pt.js`, loaded by a
  plain `<script>` tag (still no build, still opens from disk).
- **Tests:** smoke test still passes; new save-migration test; content validation test
  (every noun used exists, every frame produces ≥ 1 valid question).
Acceptance: an existing v1 save loads with identical dashboard numbers; a stray shot no
longer lowers a form's box; all tests pass; game opens from `index.html` by double-click.

## M1.5 — Mobile ✅
- Stage fits any phone; landscape play with drag-to-steer + ATIRAR button, ⏸ 🔊 ⛶ buttons,
  tap to continue, Pular button after a miss. Portrait: menus re-flow; play shows "Gire o celular".
- Add to Home Screen (manifest, icons, iOS meta) for full screen; Android full screen + landscape lock.
- `tests/test_mobile.py` (iPhone + Android sizes). Keyboard and controller unchanged.

## M2 — Learning engine v2 🔜 (depends on M1)
- Decision time separate from flying time (E5).
- Shared `learner.js`: retention by day, distinct-context tracking, spaced intervals,
  mastery formula from LEARNING_DESIGN.md.
- Unlocks need success on ≥ 2 different days (no cramming bypass).
- Dashboard: reading vs listening accuracy, "needs review" list, error-type breakdown.
- Content fixes E8, E9.
Acceptance: simulated learner tests show cramming can't unlock a level in one day;
dashboard shows listening vs reading.

## M3 — Shell: profile, mode select, player progression ⏳ (depends on M1)
- Main menu → mode select (Shooter is the only mode). XP, credits, rank shown.
- Credits earned only from first-attempt language success (no farming easy content:
  diminishing rewards on mastered items).
Acceptance: shooter reachable as before in ≤ 2 clicks/buttons; rank persists.

## M4 — Navigation Academy (Mode 2) vertical slice ⏳ (depends on M1, M3)
- Top-down free flight sharing input/audio/speech/rendering.
- Visible speaker; 10–15 instructions: Venha aqui, Fique aí, Vá até ali, Vá para lá,
  Volte para cá, Saia daí; perto de / longe de; dentro de / fora de.
- Extract shared modules only as this mode needs them.
Acceptance: playable 2-minute mission with keyboard and controller; attempts feed the shared learner.

## Later ⏳
- M5 Rescue & Cargo · M6 Hangar & economy · M7 Communications (listening-only, typed answers) ·
  M8 Engineering · M9 Battle Reconstruction · M10 Tactical Operations · M11 Galaxy map.
- Order after M4 to be re-prioritised from play-testing.

## Priorities
1. Never lose progress. 2. Never mis-measure learning. 3. Keep the shooter fun.
4. New modes as thin vertical slices, one at a time.
