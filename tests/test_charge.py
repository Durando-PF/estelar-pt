"""Weapon charging (CH, only ?dev, pt): content and answer checker; when it opens; Help / skip / unknown give no credit;
the gold shot; its own memory; keyboard, controller, touch; pause; phone keyboard; nothing without ?dev or in en."""
import json
import sys

from helpers import Checker, DESKTOP, FAKE_PAD, PAGE, context, new_context, pad_tap, seed, wait_until

DEV = PAGE + "?dev"
KEY = "estelar_pt_v1_dev"
E = "window.__estelar"
# play a step until a charge opens (or the run ends); plays at 8x; returns {qi, en} or null
PLAY = """async (step) => { const E = window.__estelar, s = ms => new Promise(r => setTimeout(r, ms));
  if (step) E.startRun('step', step); E.simSpeed = 8;
  try { for (let i = 0; i < 6000 && E.G.state === 'play' && !E.G.charge; i++) { const G = E.G;
    if (G.phase === 'active' && G.q.type === 'comp') E.answer(G.objs.find(o => o.isT), 'shot', 0);
    else if (G.phase === 'resolved') { G.pt = 9; document.getElementById('cont').click(); }
    await s(8); } } finally { E.simSpeed = 1; }
  return E.G.charge ? {qi: E.sess.qi, id: E.G.charge.it.id, base: E.G.charge.it.base || E.G.charge.it.id, pt: E.G.charge.it.pt, en: E.G.charge.it.en} : null; }"""
SEND = "t => { document.getElementById('ch-in').value = t; document.getElementById('ch-ok').click(); }"
VIS = "id => { const e = document.getElementById(id); return !!e && e.offsetParent !== null; }"
NEXT = "document.getElementById('ch-next').click()"


def start(ctx, url=DEV, storage=None, pad=False):
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/fonts.g*", lambda r: r.abort())
    if pad:
        page.add_init_script(FAKE_PAD)
    seed(page, storage)
    page.goto(url)
    page.wait_for_function("window.__estelar !== undefined")
    return page, errors


def others(page):
    """everything the charge must never touch: accuracy, XP, other memories"""
    return page.evaluate("""() => { const S = window.__estelar.save, f = {}; for (const k in S.forms) if (!k.startsWith('say:')) f[k] = S.forms[k];
      const s = window.__estelar.sess; return JSON.stringify([f, S.answered, S.correct, S.player, S.trail, S.conf, s.answered, s.correct, s.hist]); }""")


def checker(c, page):
    r = page.evaluate("""() => { const E = window.__estelar, D = E.CHD, bad = [], V = Object.fromEntries(E.VERBDATA.ITEMS.map(x => [x.id, x]));
      const ids = new Set(); const full = it => it.s.replace('{_}', E.conj(it.v, it.p));
      for (const it of D.ITEMS) { if (ids.has(it.id)) bad.push('dup ' + it.id); ids.add(it.id);
        const src = V[it.base || it.id]; if (!src) { bad.push('no verb sentence ' + it.id); continue; }
        if (!it.base && (full(src) !== it.pt || src.en !== it.en || src.v !== it.v || src.p !== it.p)) bad.push('differs from the shooter: ' + it.id);
        if (/\\bn[oó]s\\b/i.test(it.pt)) bad.push('nós ' + it.id);
        const t = (a, r) => { const g = E.chargeCheck(it, a).r; if (g !== r) bad.push(it.id + ' "' + a + '" ' + g + ' not ' + r); };
        const plain = it.pt.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
        t(it.pt, 'ok'); t(it.pt.toUpperCase(), 'ok'); t(plain.toLowerCase().replace(/[.?]/g, ''), 'ok'); t('Oi, ' + it.pt + ' Obrigado!', 'ok');
        if (it.pt.startsWith('Eu ')) t(it.pt.slice(3), 'ok');
        for (const p of it.ok) for (const a of window.EstelarCharge.expand(p)) t(a, 'ok');
        for (const [p] of it.bad || []) for (const a of window.EstelarCharge.expand(p)) t(a, 'mistake');
        const right = E.conj(it.v, it.p), w = E.VERBDATA.ORDER.map(p => E.conj(it.v, p)).find(x => x !== right);
        t(it.pt.replace(right, w), 'mistake');
        t(it.pt.replace(right, 'xyz'), 'unknown'); t('banana', 'unknown'); t(it.en, 'unknown'); t(it.pt + ' azul', 'unknown'); }
      const g = id => D.ITEMS.find(x => x.id === id), one = (id, a, r) => { const z = E.chargeCheck(g(id), a).r; if (z !== r) bad.push(id + ' ' + a + ': ' + z); };
      one('v1-precisar-eu-1', 'quero um café', 'unknown'); one('v1-precisar-eu-1', 'Preciso dum café, por favor', 'ok'); one('v1-precisar-eu-1', 'eu precisar de um café', 'mistake');
      one('v1-acordar-eu-1', 'acordo às 6 da manhã', 'ok'); one('v1-acordar-eu-1', 'acordo às 6h da manhã', 'ok'); one('v1-morar-eu-1', 'moro em um apartamento pequeno', 'ok');
      one('v1-acordar-eles-1', 'elas acordam cedo pro trabalho', 'ok'); one('v1-ajudar-ele-1', 'você ajuda eu?', 'unknown'); one('v1-cozinhar-ele-1', 'cozinha muito bem', 'unknown');
      one('v1-morar-ele-1', 'tu mora perto daqui?', 'unknown'); one('v1-estudar-eles-1', 'elas estudam inglês de noite', 'ok');
      return {bad, n: D.ITEMS.length, base: D.ITEMS.filter(x => !x.base).length}; }""")
    c.ok(not r["bad"], f"checker: {r['bad'][:8]}")
    c.ok(r["n"] == 26 and r["base"] == 20, f"expected 20 + 6 sentences: {r}")


def desktop(c, ctx):
    page, errors = start(ctx)
    checker(c, page)
    ch = page.evaluate(PLAY, "v1-praticar")
    c.ok(ch and ch["qi"] in (4, 6, 8), f"no charge in Praticar: {ch}")
    if not ch:
        return
    c.ok(page.evaluate(f"{E}.sess.chSeen.some(x => x.id === {json.dumps(ch['base'])} && {E}.sess.qi - x.qi >= 2)"), "charged a sentence not shot two questions ago")
    c.ok(page.evaluate(f"{E}.G.phase === 'leave' && document.activeElement.id === 'ch-in'"), "not between questions, or the box has no focus")
    c.ok(page.evaluate(f"{E}.G.objs.length === 0"), "old word tiles stay behind a charge")
    c.ok(not page.evaluate(VIS, "panel"), "the old answer panel shows during a charge")
    page.keyboard.type("wasd fr")  # letters are typed, nothing else happens
    c.ok(page.evaluate(f"document.getElementById('ch-in').value === 'wasd fr' && {E}.G.state === 'play'"), "typing leaked to the game")
    # pause hides it, resume brings it back with the text
    page.keyboard.press("Escape")
    c.ok(page.evaluate(f"{E}.G.state === 'paused'") and not page.evaluate(VIS, "charge"), "Esc does not pause / the charge covers the pause screen")
    page.keyboard.press("Escape")
    c.ok(page.evaluate(VIS, "charge") and page.evaluate("document.getElementById('ch-in').value") == "wasd fr", "resume lost the charge")
    page.evaluate("document.getElementById('ch-in').focus()")
    # right, first try -> gold, memory, nothing else changes
    was = others(page)
    page.fill("#ch-in", ch["pt"])
    page.keyboard.press("Enter")
    c.ok(page.evaluate(f"{E}.sess.gold === true"), "right first try did not charge the weapon")
    rec = page.evaluate(f"{E}.save.forms['say:' + {json.dumps(ch['id'])}]")
    c.ok(rec and rec["days"] == 1 and rec["m"]["streak"] == 1, f"memory not recorded: {rec}")
    c.ok(others(page) == was, "a charge changed accuracy, XP or another memory")
    page.keyboard.press("Enter")
    c.ok(page.evaluate(f"!{E}.G.charge && {E}.sess.qi === {ch['qi'] + 1}") and page.evaluate(VIS, "panel"), "the next question did not come")
    # a wrong tile keeps the gold; the retry doesn't use it; the next first-try right answer does, once
    c.ok(wait_until(page, f"{E}.G.phase === 'active'"), "next question not active")
    tiles = page.evaluate(f"{E}.G.objs.filter(o => o.kind === 'pod').length")
    c.ok(tiles >= 3, "the gold shot removed word tiles")
    page.evaluate(f"{E}.answer({E}.G.objs.find(o => !o.isT), 'shot', 0)")
    page.evaluate(f"{E}.answer({E}.G.objs.find(o => o.isT), 'shot', 0)")
    c.ok(page.evaluate(f"{E}.sess.gold === true"), "a wrong tile used up the gold shot")
    ch2 = page.evaluate(PLAY, None)
    c.ok(page.evaluate(f"{E}.sess.gold === false"), "the gold shot was not used by the next right answer")
    # second charge: known mistake -> sentence shown, hidden for the retry; right then = normal shot, no credit
    if ch2:
        c.ok(ch2["base"] != ch["base"], "the same sentence charged twice in a run")
        wrong = page.evaluate("""() => { const E = window.__estelar, it = E.G.charge.it, r = E.conj(it.v, it.p); return it.pt.replace(r, E.VERBDATA.ORDER.map(p => E.conj(it.v, p)).find(x => x !== r)); }""")
        was = others(page)
        page.evaluate(SEND, wrong)
        c.ok(ch2["pt"] in page.inner_text("#ch-msg") and not page.evaluate(VIS, "ch-in"), "a mistake does not show the right sentence")
        page.evaluate(NEXT)
        c.ok(ch2["pt"] not in page.inner_text("#charge") and page.input_value("#ch-in") == "", "the sentence stays visible for the retry")
        page.evaluate(SEND, ch2["pt"])
        r2 = page.evaluate(f"{E}.save.forms['say:' + {json.dumps(ch2['id'])}]")
        c.ok(not page.evaluate(f"!!{E}.sess.gold") and r2["days"] == 0 and r2["cor"] == 0 and r2["att"] == 1, f"a retry gave credit: {r2}")
        c.ok(others(page) == was, "a charge mistake changed something else")
        page.evaluate(NEXT)
    log = page.evaluate(f"{E}.save.log.filter(e => e.qt === 'charge').map(e => e.r)")
    c.ok(log[0] == "ok" and (not ch2 or log[1:3] == ["language", "ok"]), f"log: {log}")
    # to the end: at most 3, always ends
    n = 2 if ch2 else 1
    while True:
        x = page.evaluate(PLAY, None)
        if not x:
            break
        n += 1
        page.evaluate("document.getElementById('ch-skip').click()")
    c.ok(n <= 3 and page.evaluate(f"{E}.G.state === 'summary'"), f"{n} charges, state {page.evaluate(E + '.G.state')}")
    # unknown twice, Help, tiles, skip: no credit, no memory, always goes on
    for how in ("unknown", "help", "tiles", "skip"):
        ch = page.evaluate(PLAY, "v1-revisar" if how == "skip" else "v1-praticar")
        c.ok(bool(ch), f"{how}: no charge")
        if not ch:
            continue
        k = "say:" + ch["id"]
        mem = page.evaluate(f"JSON.stringify({E}.save.forms[{json.dumps(k)}] || 0)")
        if how == "unknown":
            page.evaluate(SEND, "banana azul")
            t = page.inner_text("#charge")
            c.ok("I don't know that answer" in t and ch["pt"] not in t, f"unknown text: {t}")
            page.evaluate(SEND, "banana azul")
            c.ok(ch["pt"] in page.inner_text("#charge"), "the second unknown does not show the sentence")
            page.evaluate(NEXT)
        elif how == "help":
            page.evaluate("document.getElementById('ch-help').click()")
            c.ok("…" in page.inner_text("#ch-msg") and not page.evaluate("document.querySelector('#ch-tiles .tile')"), "Help 1 is not first letters")
            page.evaluate(SEND, ch["pt"])
            page.evaluate(NEXT)
        elif how == "tiles":
            page.evaluate("document.getElementById('ch-help').click();document.getElementById('ch-help').click()")
            page.evaluate("""() => { for (const w of window.EstelarCharge.words(window.__estelar.G.charge.it.pt.toLowerCase()))
              [...document.querySelectorAll('#ch-tiles [data-w]')].find(b => b.dataset.w.toLowerCase() === w).click(); document.getElementById('ch-ok').click(); }""")
            c.ok(ch["pt"] in page.inner_text("#ch-msg"), "tiles can't build the answer")
            page.evaluate(NEXT)
        else:
            page.evaluate("document.getElementById('ch-skip').click()")
        c.ok(page.evaluate(f"!{E}.G.charge && {E}.G.state === 'play' && !{E}.sess.gold"), f"{how}: stuck or charged")
        c.ok(page.evaluate(f"JSON.stringify({E}.save.forms[{json.dumps(k)}] || 0)") == mem, f"{how}: changed the memory")
    # quitting mid-charge leaves nothing behind
    page.evaluate(PLAY, "v1-praticar")
    page.evaluate(f"{E}.quitRun()")
    c.ok(page.evaluate(f"!{E}.G.charge") and not page.evaluate(VIS, "charge"), "quit left the charge screen open")
    # a step without charging
    c.ok(page.evaluate(PLAY, "v1-chefe") is None, "Chefe charged")
    c.ok(not errors, f"page errors: {errors[:3]}")
    page.close()


def memory(c, ctx):
    page, errors = start(ctx)
    r = page.evaluate("""() => { const E = window.__estelar, D = window.__D = Date; E.startRun('step', 'v1-praticar');
      const s = E.sess; s.qi = 4; s.chSeen = [{id: 'v1-precisar-eu-1', qi: 1}, {id: 'v1-gostar-eu-1', qi: 3}];
      const now = E.chargePool().map(x => x.it.id);
      E.save.forms['say:v1-precisar-eu-1'] = {att: 1, cor: 1, box: 0, hist: [], rtSum: 0, rtN: 0, days: 1, day: '2000-01-01', firstDay: '2000-01-01'};
      const later = E.chargePool().map(x => x.it.id);
      E.save.forms['say:v1-precisar-eu-1'].firstDay = '2999-01-01'; const today = E.chargePool().map(x => x.it.id);
      delete E.save.forms['say:v1-precisar-eu-1']; E.save.forms['say:v1-chegar-ele-1'] = {att: 1, cor: 1, box: 0, hist: [], rtSum: 0, rtN: 0, days: 1, m: {ivl: 1, due: 1, streak: 2, lapses: 0, last: 1, relearn: 0}};
      E.quitRun();
      const due = JSON.stringify([E.dueForms('shooter'), E.reviewPool('shooter')]);
      return {now, later, today, inDue: due.includes('say:'), x: delete E.save.forms['say:v1-chegar-ele-1']}; }""")
    c.ok(r["now"] == ["v1-precisar-eu-1"], f"asked a sentence shot one question ago: {r['now']}")
    c.ok(r["later"] == ["say-precisar-1"], f"changed sentence on a later day: {r['later']}")
    c.ok(r["today"] == ["v1-precisar-eu-1"], f"changed sentence on the same day: {r['today']}")
    c.ok(not r["inDue"], "charge memory leaked into Revisão")
    # once per real day
    ch = page.evaluate(PLAY, "v1-praticar")
    if ch:
        page.evaluate(SEND, ch["pt"])
        k = json.dumps("say:" + ch["id"])
        page.evaluate(f"(() => {{ const G = {E}.G; G.charge.wait = false; G.charge.tries = 0; G.charge.recorded = false; }})()")
        page.evaluate(SEND, ch["pt"])
        x = page.evaluate(f"{E}.save.forms[{k}]")
        c.ok(x["days"] == 1 and x["m"]["streak"] == 1, f"counted twice in one day: {x}")
        # after two days, Help stays at letters
        page.evaluate(f"(() => {{ const G = {E}.G; {E}.save.forms[{k}].days = 2; G.charge.wait = false; }})()")
        page.evaluate("document.getElementById('ch-help').click();document.getElementById('ch-help').click()")
        c.ok(not page.evaluate("document.querySelector('#ch-tiles .tile')"), "Help still gives tiles after two days")
    # export / import and reload keep it
    page.evaluate(f"{E}.quitRun()")
    c.ok(page.evaluate("""() => { const E = window.__estelar, t = JSON.stringify(E.save), n = JSON.parse(t); return Object.keys(n.forms).some(k => k.startsWith('say:')); }"""), "nothing saved")
    before = page.evaluate(f"JSON.stringify(Object.entries({E}.save.forms).filter(([k]) => k.startsWith('say:')))")
    page.evaluate(f"{E}.SV && localStorage.setItem('{KEY}', JSON.stringify({E}.save))")
    page.reload()
    page.wait_for_function("window.__estelar !== undefined")
    c.ok(page.evaluate(f"JSON.stringify(Object.entries({E}.save.forms).filter(([k]) => k.startsWith('say:')))") == before, "reload lost charge memory")
    c.ok(page.evaluate(f"{E}.save.v") == 4, "save version changed")
    txt = page.evaluate(f"localStorage.getItem('{KEY}')")
    page.evaluate(f"for (const k in {E}.save.forms) if (k.startsWith('say:')) delete {E}.save.forms[k]")
    c.ok(page.evaluate("t => window.__estelar.importText(t)", txt), "import screen did not open")
    page.evaluate("document.getElementById('im-go').click()")
    page.wait_for_timeout(400)
    page.wait_for_function("window.__estelar !== undefined")
    imp = page.evaluate(f"(localStorage.getItem('{KEY}') || '').includes('say:')")
    c.ok(imp, "import lost charge memory")
    c.ok(not errors, f"page errors: {errors[:3]}")
    page.close()


def off(c, ctx):
    for url, what in ((PAGE, "without ?dev"), (DEV + "&lang=en", "in en")):
        page, errors = start(ctx, url)
        c.ok(page.evaluate(f"{E}.CH_ON === false"), f"charging is on {what}")
        if url == PAGE:
            c.ok(page.evaluate(PLAY, "v1-praticar") is None and page.evaluate(f"{E}.G.state === 'summary' && !document.getElementById('charge')"), "a charge without ?dev")
            c.ok(not page.evaluate(f"Object.keys({E}.save.forms).some(k => k.startsWith('say:')) || !!{E}.sess.chSeen"), "charge data without ?dev")
        c.ok(not errors, f"{what}: {errors[:3]}")
        page.close()


def controller(c, ctx):
    page, errors = start(ctx, pad=True)
    c.ok(bool(page.evaluate(PLAY, "v1-praticar")), "pad: no charge")
    c.ok(not page.evaluate(f"{E}.G.charge.tiles"), "a connected controller alone turns typing into tiles")
    pad_tap(page, 0)
    c.ok(page.evaluate(f"{E}.G.charge.tiles") and page.evaluate("document.activeElement.classList.contains('tile')"), "controller: no tiles")
    pad_tap(page, 0)
    c.ok(page.evaluate("document.getElementById('ch-in').value !== ''"), "A does not pick")
    a = page.evaluate("document.activeElement.dataset.w")
    pad_tap(page, 15)
    c.ok(page.evaluate("document.activeElement.dataset.w") != a, "D-pad does not move")
    pad_tap(page, 2)
    c.ok(page.evaluate("document.getElementById('ch-in').value === ''"), "X does not remove")
    page.evaluate("document.getElementById('ch-in').value = window.__estelar.G.charge.it.pt")
    pad_tap(page, 3)
    c.ok(page.evaluate(f"{E}.G.charge.wait && !{E}.sess.gold"), "Y does not send, or tiles charged the weapon")
    pad_tap(page, 0)
    c.ok(page.evaluate(f"!{E}.G.charge"), "A does not go on")
    if page.evaluate(PLAY, None):
        pad_tap(page, 1)
        c.ok(page.evaluate(f"!{E}.G.charge"), "B does not skip")
    c.ok(not errors, f"pad: {errors[:3]}")
    page.close()


def phones(c):
    for w, h in ((393, 852), (375, 667), (844, 390), (667, 375)):
        with context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, device_scale_factor=2, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)") as ctx:
            page, errors = start(ctx)
            at = f"{w}x{h}"
            ch = page.evaluate(PLAY, "v1-praticar")
            c.ok(bool(ch), f"{at}: no charge")
            if not ch:
                continue
            c.ok(page.evaluate("document.activeElement.id !== 'ch-in'"), f"{at}: phone keyboard would open by itself")
            kb = 0.60 if h > w else 0.52  # what a phone keyboard leaves
            b = page.evaluate("['ch-in','ch-ok','ch-mic','ch-en'].map(i => { const r = document.getElementById(i).getBoundingClientRect(); return [i, r.left, r.right, r.top, r.bottom]; })")
            for i, left, right, top, bot in b:
                c.ok(left >= 0 and right <= w and top >= 0 and bot <= h * kb, f"{at}: {i} off screen or under the keyboard: {left, right, top, bot}")
            for i in ("ch-ok", "ch-mic", "ch-help", "ch-skip", "ch-in"):
                c.ok(page.evaluate("i => document.getElementById(i).getBoundingClientRect().height", i) >= 28, f"{at}: {i} too small")
            page.fill("#ch-in", "meu texto")
            page.tap("#ch-mic")
            b = page.evaluate("(() => { const r = document.getElementById('ch-next').getBoundingClientRect(); return [r.top, r.bottom]; })()")
            c.ok(page.evaluate("document.querySelectorAll('.chsteps li').length") >= 2 and b[0] >= 0 and b[1] <= h, f"{at}: dictation steps missing or off screen {b}")
            page.tap("#ch-next")
            c.ok(page.input_value("#ch-in") == "meu texto", f"{at}: the dictation steps lost the typed text")
            page.tap("#ch-mic")
            c.ok(page.evaluate("!!document.getElementById('ch-lang')") and not page.evaluate("G.charge.wait"), f"{at}: the steps came back by themselves")
            c.ok("keyboard" in page.inner_text("#ch-msg") and page.evaluate("document.activeElement.id") == "ch-in", f"{at}: Ditar")
            # the phone keyboard shrinks the window: no pause, the stage stays
            s0 = page.evaluate("JSON.stringify(STG)")
            page.set_viewport_size({"width": w, "height": int(h * kb)})
            page.wait_for_timeout(150)
            c.ok(page.evaluate(f"{E}.G.state === 'play'") and page.evaluate("JSON.stringify(STG)") == s0, f"{at}: the phone keyboard moved or paused the game")
            page.set_viewport_size({"width": w, "height": h})
            page.fill("#ch-in", ch["pt"])
            page.tap("#ch-ok")
            c.ok(page.evaluate(f"{E}.sess.gold === true"), f"{at}: not charged")
            r = page.evaluate("(() => { const r = document.getElementById('ch-next').getBoundingClientRect(); return [r.left, r.right, r.top, r.bottom]; })()")
            c.ok(r[0] >= 0 and r[1] <= w and r[3] <= h, f"{at}: the result button is off screen {r}")
            page.tap("#ch-next")
            c.ok(page.evaluate(f"!{E}.G.charge"), f"{at}: can't go on")
            # a real turn while typing pauses; resume brings the charge back
            if (w, h) == (393, 852) and page.evaluate(PLAY, None):
                page.tap("#ch-in")
                page.set_viewport_size({"width": h, "height": w})
                c.ok(wait_until(page, f"{E}.G.state === 'paused'", 4000), "a real turn does not pause")
                page.evaluate(f"{E}.resumeGame()")
                c.ok(page.evaluate(VIS, "charge"), "the charge is lost after a turn")
            c.ok(not errors, f"{at}: {errors[:3]}")


def main():
    c = Checker("charge")
    ctx = new_context(**DESKTOP)
    desktop(c, ctx)
    memory(c, ctx)
    off(c, ctx)
    controller(c, ctx)
    ctx.close()
    phones(c)
    return c.done()


if __name__ == "__main__":
    sys.exit(main())
