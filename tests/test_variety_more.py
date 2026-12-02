"""Variety in a round, part 2 (N, docs/plans/N_NOUNS_PLAN.md section 5): the same rules as test_variety.py (no item
twice in a row, at most roundCap times, every pool word once when the pool fits) for the bigger pools N brings:
a 21-word Carga station (Carga 8 · À mesa), the Coisas world's steps (Aprender, Praticar, Revisar, Chefe), with a
fresh save and with words missed most of the time, and one pool holding every Carga word (~230)."""
import sys

from helpers import Checker, game_page
from test_variety import SIM, check


def main():
    c = Checker("variety_more")
    with game_page() as (page, errors):
        for step in ("c8-aprender-1", "c8-praticar", "n1-aprender-1", "n1-praticar", "n1-revisar", "n1-chefe", "p1-aprender-1", "p1-praticar", "p4-chefe", "p6-aprender-2", "p8-praticar", "p8-chefe"):
            for miss in ([], ["v:água", "v:suco", "sb:dia", "sb:semana", "po:meu:f", "po:dela"]):
                check(c, page.evaluate(SIM, [step, miss, 0.7, 100]), f"{step} {'missed words' if miss else 'fresh save'}: 100 rounds")
        rs = page.evaluate(SIM.replace("const pool = sess.poolFn();", "const pool = Object.keys(E.OBJ);"), ["c8-praticar", ["v:água"], 0.7, 60])
        check(c, rs, f"a pool of {len(rs[0]['pool'])} Carga words: 60 rounds")
        c.ok(len(rs[0]["pool"]) > 200, "the large pool should hold every Carga word")
        c.ok(not errors, f"JS errors: {errors}")
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
