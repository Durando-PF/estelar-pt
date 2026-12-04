"""Baseline smoke test for Estelar: Português.

Loads index.html in headless Chromium and checks that:
  1. the page loads with no JavaScript errors and the main menu shows;
  2. a run can start for every level (1-8);
  3. thousands of generated questions are well formed: the answer has the
     right number of correct targets, completion options are unique, and the
     English explanation renders without throwing.

It does not change the game. Run from the repo root:
    pip install playwright && python -m playwright install chromium
    python tests/smoke_test.py   (or tests/run_all.py --full for everything)
Exit code 0 = pass.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()
PER_FORM = 40  # questions generated per word form

CHECK_JS = """
(perForm) => {
  const E = window.__estelar, problems = [];
  let total = 0;
  for (let lvl = 1; lvl <= 8; lvl++) {
    E.startRun('level', lvl);
    const pool = E.sess.poolFn();
    for (const f of pool) {
      for (let i = 0; i < perForm; i++) {
        let q;
        try { q = E.makeQuestion(f, pool, null); }
        catch (e) { problems.push(`L${lvl} ${f}: makeQuestion threw ${e}`); break; }
        total++;
        const where = `L${lvl} ${f} [${q.key}]`;
        if (!q.full || q.full.includes('undefined') || q.full.includes('{'))
          problems.push(`${where}: bad sentence "${q.full}"`);
        if (!q.en || q.en.includes('undefined') || q.en.includes('{'))
          problems.push(`${where}: bad English "${q.en}"`);
        const targets = q.scene.objs.filter(o => o.isT && o.kind !== 'orb');
        if (targets.length !== q.scene.need)
          problems.push(`${where}: ${targets.length} targets, needs ${q.scene.need}`);
        if (q.type === 'comp') {
          const words = q.scene.objs.map(o => o.word);
          if (new Set(words).size !== words.length) problems.push(`${where}: duplicate options ${words}`);
          if (words.filter(w => w === q.ans).length !== 1) problems.push(`${where}: answer not offered once`);
        }
        try { E.friendly(q); } catch (e) { problems.push(`${where}: explanation threw ${e}`); }
      }
    }
  }
  return { total, problems: problems.slice(0, 50), nProblems: problems.length };
}
"""


def main() -> int:
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        # Keep the test offline: block web fonts and anything else remote.
        page.route("http*://**", lambda r: r.abort())
        page.on("pageerror", lambda e: errors.append(f"page error: {e}"))
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" and "ERR_FAILED" not in m.text else None)
        page.goto(PAGE)
        page.wait_for_function("window.__estelar !== undefined")
        # a brand-new browser gets the course picker (L6); choosing Portuguese opens the hub
        if page.is_visible("#s-lang"):
            page.click("#s-lang [data-dir=pt]")
        if not page.is_visible("#s-hub"):
            errors.append("hub (home screen) is not visible after load")
        result = page.evaluate(CHECK_JS, PER_FORM)
        browser.close()

    print(f"Generated and checked {result['total']} questions.")
    for e in errors:
        print("ERROR", e)
    for pr in result["problems"]:
        print("PROBLEM", pr)
    if result["nProblems"] > len(result["problems"]):
        print(f"... and {result['nProblems'] - len(result['problems'])} more problems")
    ok = not errors and result["nProblems"] == 0
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
