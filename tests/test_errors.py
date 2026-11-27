"""Error separation: aim/collision misses don't count as Portuguese mistakes."""
import sys

from helpers import Checker, game_page

CASES = r"""
() => {
  const cm = window.__estelar.classifyMiss, out = {};
  const T = [{x: 500, y: 232, r: 30}];
  // shooting in a "fly into it" order = misread verb
  out.shotInTouch = cm({how: 'shot', act: 'touch', bulletX: 500, o: {x: 500, y: 492}, targets: T});
  // shot blocked: real target directly behind the object that was hit
  out.blocked = cm({how: 'shot', act: 'shoot', bulletX: 505, o: {x: 500, y: 492}, targets: T});
  // shot a wrong object with no target behind it = chose it
  out.wrongShot = cm({how: 'shot', act: 'shoot', bulletX: 900, o: {x: 900, y: 492}, targets: T});
  const cands = [{x: 300, y: 300, id: 0}, {x: 900, y: 300, id: 1}];
  // flew straight at object 1 and touched it = chose it
  out.chose = cm({how: 'touch', p0: {x: 800, y: 500}, p: {x: 880, y: 330}, candidates: cands, oid: 1});
  // was heading for object 0 but brushed object 1 = collision
  out.passing = cm({how: 'touch', p0: {x: 800, y: 500}, p: {x: 700, y: 420}, candidates: cands, oid: 1});
  // not moving; the object came to the player
  out.still = cm({how: 'touch', p0: {x: 900, y: 300}, p: {x: 902, y: 301}, candidates: cands, oid: 1});
  return out;
}
"""

EXPECT = {"shotInTouch": "action", "blocked": "aim", "wrongShot": "language",
          "chose": "language", "passing": "aim", "still": "aim"}

# Integration: in a fill-the-gap question, shoot a wrong pod -> language error, logged, mastery drops.
PLAY_WRONG = r"""
async () => {
  const E = window.__estelar;
  E.startRun('level', 1);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  for (let i = 0; i < 60 && E.G.phase !== 'active'; i++) await sleep(50);
  const q = E.G.q;
  if (q.type !== 'comp') return {skip: true};
  const wrongPod = E.G.objs.find(o => !o.isT);
  E.G.player.x = wrongPod.x; E.G.player.y = 640;
  const before = JSON.parse(JSON.stringify(E.save.forms[q.f] || {box: 0, att: 0}));
  window.dispatchEvent(new KeyboardEvent('keydown', {key: ' '}));
  for (let i = 0; i < 40 && E.G.phase === 'active'; i++) await sleep(25);
  window.dispatchEvent(new KeyboardEvent('keyup', {key: ' '}));
  const last = E.save.log[E.save.log.length - 1];
  return {phase: E.G.phase, last, before, after: E.save.forms[q.f], f: q.f};
}
"""

# Integration: in a "fly to it" order, a wrong station landing on a still player is a bump:
# logged as aim, question stays open, and the right answer afterwards still counts first-try.
PLAY_BUMP = r"""
async () => {
  const E = window.__estelar, sleep = ms => new Promise(r => setTimeout(r, ms));
  E.save.settings.mix = 1; E.save.custom = ['para']; E.startRun('custom');
  for (let i = 0; i < 80 && E.G.phase !== 'active'; i++) await sleep(25);
  const w = E.G.objs.find(o => !o.isT && o.touch);
  E.G.trail = []; E.G.player.x = w.x; E.G.player.y = w.y; await sleep(150);
  const afterBump = E.G.phase;
  const t = E.G.objs.find(o => o.isT); E.G.player.x = t.x; E.G.player.y = t.y; await sleep(150);
  return {afterBump, afterHit: E.G.phase, log: E.save.log.map(e => e.r), aim: E.save.events.aim, para: E.save.forms.para};
}
"""


def main():
    c = Checker("errors")
    with game_page() as (page, errors):
        got = page.evaluate(CASES)
        for k, v in EXPECT.items():
            c.ok(got.get(k) == v, f"classifyMiss {k}: expected {v}, got {got.get(k)}")
        page.evaluate("window.__estelar.save.settings.mix = 0")  # only fill-the-gap questions
        r = page.evaluate(PLAY_WRONG)
        if r.get("skip"):
            c.ok(False, "could not get a fill-the-gap question")
        else:
            c.ok(r["phase"] == "retry", f"wrong pod should start retry, phase={r['phase']}")
            c.ok(r["last"] and r["last"]["r"] == "language" and r["last"]["f"] == r["f"], f"log entry wrong: {r['last']}")
            c.ok(r["after"]["att"] == r["before"].get("att", 0) + 1, "language error was not recorded for mastery")
            # the miss panel stays short: one mistake/fix line, the English, at most one tip line
            lines = page.evaluate("[...document.querySelectorAll('#fb > div')].map(d => d.textContent)")
            c.ok(2 <= len(lines) <= 3 and "✘" in lines[0] and "✔" in lines[0], f"miss panel too busy: {lines}")
            c.ok(page.inner_text("#whyb").startswith("Por quê?") and "English" not in page.inner_text("#whyb"), "Por quê button label too long")
        c.ok(not errors, f"JS errors: {errors}")
    with game_page() as (page, errors):
        r = page.evaluate(PLAY_BUMP)
        c.ok(r["afterBump"] == "active", f"a bump should keep the question open, phase={r['afterBump']}")
        c.ok(r["log"] == ["aim", "ok"] and r["aim"] == 1, f"bump not logged as aim: {r['log']}")
        c.ok(r["para"]["att"] == 1 and r["para"]["cor"] == 1, "bump affected mastery or answer not first-try")
        c.ok(r["afterHit"] == "resolved", "right target did not resolve")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
