"""Every line the game can say aloud, read from the running game (shared by tools/make_voice.py and test_voice.py).

Lines come from the real generators (genComp / genInstr / genObj) run over every form until no new line shows up,
plus the comp questions' two halves (spoken with a pause between), the cargo word after writing, and the Testar line.
Keys are normalized the same way as `voiceKey` in js/game/audio.js; file names use the same FNV-1a hash (`vHash`)."""
import struct
import unicodedata

# minRuns: per generator and form, keep sampling until this many calls in a row add nothing new
LINES_JS = r"""(minRuns) => {
  const out = new Set();
  const add = s => { s = voiceKey(String(s || '')); if (/\p{L}/u.test(s)) out.add(s); };  // punctuation alone is not spoken
  const spoken = q => { if (!q) return; add(q.full || cap(q.parts[0] + q.ans + q.parts[1]));  // genGap sets full; else as makeQuestion
    if (q.type === 'comp') { add(q.parts[0]); add(q.parts[1]); }
    if (q.type === 'obj') add(objName(q.f)); };
  const pool = Object.keys(FORMS), gens = [];
  const gaps = typeof GAPS !== 'undefined' && GAPS;  // engine 'gaps' (English Shooter): makeQuestion uses genGap only
  for (const f of pool) { if (isObj(f)) continue;
    if (FORMS[f] && FORMS[f].kind === 'verb') { gens.push(() => genVerb(f)); continue; }  // Verbos (V): genVerb, as makeQuestion
    if (FORMS[f] && FORMS[f].kind === 'noun') { gens.push(() => genNoun(f)); continue; }  // Coisas (N): genNoun, as makeQuestion
    if (FORMS[f] && FORMS[f].kind === 'poss') { gens.push(() => genPoss(f)); continue; }  // De quem é? (PO): genPoss, as makeQuestion
    if (gaps) {  // as makeQuestion: genGap, and also genScene for topics with a scene table (L5: dem / poss orders)
      const T = CONTENT.TOPICS && FORMS[f] && CONTENT.TOPICS[FORMS[f].topic];
      gens.push(() => genGap(f));
      if (T && T.scene && typeof genScene === 'function') gens.push(() => genScene(f));
      continue; }
    gens.push(() => genComp(f)); if (canInstr(f, pool)) gens.push(() => genInstr(f, pool)); }
  for (const f of Object.keys(OBJ)) { gens.push(() => genObj(f, 'grab', null)); gens.push(() => genObj(f, 'shoot', null));  // K1: both verbs
    for (const c of Object.keys(OBJC.COLORS || {})) for (const a of ['grab', 'shoot']) gens.push(() => genObj(f, a, c)); }  // K2: colour orders
  for (const g of gens) {
    let quiet = 0, n = 0;
    while ((n < minRuns || quiet < minRuns) && n < 60000) {
      const before = out.size; let q = null;
      try { q = g(); } catch (e) { break; }
      spoken(q); n++; quiet = out.size === before ? quiet + 1 : 0;
    }
  }
  add(TEST_LINE);
  return [...out].sort();
}"""


def norm(s):
    """Same as voiceKey in audio.js: drop the pause marks, NFC, one space, trimmed."""
    return " ".join(unicodedata.normalize("NFC", s.replace("…", "")).split())


def vhash(s):
    """Same as vHash in audio.js: FNV-1a 32-bit over UTF-16 code units, 8 hex digits."""
    b = s.encode("utf-16-le")
    h = 0x811C9DC5
    for u in struct.unpack(f"<{len(b) // 2}H", b):
        h = ((h ^ u) * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def spoken_lines(page, min_runs=400):
    """Lines of the direction the page is open in (index.html = pt; index.html?lang=en = en)."""
    return page.evaluate(LINES_JS, min_runs)
