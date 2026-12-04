"""Estelar codebase inspector (dev tool, never loaded by the game). Python standard library only.

    python tools/inspector.py              the report: ERRORS (block a push) and WARNINGS (worth a look), a few seconds
    python tools/inspector.py -v           every item, not only the first few of each check, plus the INFO details
    python tools/inspector.py --json       the findings as JSON (for tools)
    python tools/inspector.py --no-node    skip the content checks that need Node (they are skipped anyway without Node)

Exit code 1 when there is an ERROR. tests/test_inspect.py runs it, so `python tests/run_all.py` fails on an ERROR only;
warnings never fail a test. Run it before a push (the suite does) and read the warnings after a big slice of work.

What it checks (each finding names its check in [brackets]):
  Redundancy   [unused] top-level names (js/game/*.js share one scope; the IIFE files have their own) nobody uses;
               [test-only] names exported in window.__estelar that no test reads; [settings] DEF_SETTINGS keys nothing
               reads; [dup-code] repeated lines / blocks; [css-unused] CSS classes / ids no HTML or JS names;
               [art-unused] art files nothing names; [voice-orphan] recordings the voice index doesn't list
  Issues       [dup-def] one top-level name defined twice (a silent overwrite); [dup-key] an object literal with the same
               key twice (the first is lost); [missing-file] a file named in code / CSS / HTML that doesn't exist;
               [voice-missing] a voice index entry without its mp3; [parse] a script whose brackets don't balance; [step-ids] step ids unique per course, and ids that
               disappeared from content/trail*.js's git history (renamed? saved stars point at them); [item-ids] the
               same for Verbos / English sentence ids; [side] a Carga station's host exists, one station per unit
  Practices    [strict] 'use strict' in every script; [console] console.log / debugger in game code; [eval] eval /
               new Function / document.write; [innerhtml] interpolated values in innerHTML not passed through esc();
               [listener] listeners / intervals added inside functions without a matching remove;
               [size] very long functions and files; [todo] TODO / FIXME; [docs] CLAUDE.md's file map vs the files

Already covered by the Playwright tests, so not repeated here: every unit in exactly one world, forms / nouns / step
types valid (test_content.py), every spoken line recorded (test_voice.py), every picture named loads (test_art.py).

Allowlist: ALLOW below (names used only from places this tool can't see). Keep it short; say why for each."""
import sys

import json
import os
import pathlib
import re
import shutil
import subprocess
import time
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent

# names the checks can't see being used (say why)
ALLOW = {
}

# thresholds for [size]
FUNC_LINES, FUNC_CHARS = 60, 5000     # a function longer than this (the code style packs a lot on a line: chars count too)
FILE_KB = 50                          # a script file bigger than this (KB)
SHOW = 6                              # items shown per check without -v

SHARED_NAMES = set()  # top-level names of js/game/*.js (filled by check_names)
findings = []  # dicts: level ('error' | 'warn' | 'info'), check, where, msg


def add(level, check, where, msg):
    findings.append({"level": level, "check": check, "where": where, "msg": msg})


def rel(p):
    return pathlib.Path(p).resolve().relative_to(ROOT).as_posix()


def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------- JS tokenizer (enough for this code base)
KEYWORDS_BEFORE_REGEX = {"return", "typeof", "instanceof", "in", "of", "new", "delete", "void", "throw", "case", "do",
                         "else", "yield", "await"}
PUNCT3 = ["===", "!==", "**=", "...", "<<=", ">>=", ">>>", "&&=", "||=", "??="]
PUNCT2 = ["=>", "==", "!=", "<=", ">=", "&&", "||", "??", "?.", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=",
          "^=", "**", "<<", ">>"]
ID_START = re.compile(r"[A-Za-z_$À-￿]")
ID_CHARS = re.compile(r"[A-Za-z0-9_$À-￿]*")
NUM = re.compile(r"(0[xX][0-9a-fA-F_]+|0[bB][01_]+|(\d[\d_]*\.?\d*|\.\d+)([eE][+-]?\d+)?)n?")


class Tok:
    __slots__ = ("t", "v", "line", "depth", "i", "close")

    def __init__(self, t, v, line, depth):
        self.t, self.v, self.line, self.depth, self.close = t, v, line, depth, None

    def __repr__(self):
        return f"{self.t}:{self.v}@{self.line}"


def tokenize(src):
    """Tokens: id, num, str (quoted), tmpl (a template literal's text part), re, p (punctuation).
    depth = bracket depth ( ( [ { and ${ ) the token sits at; an opener / closer has the outer depth."""
    toks, i, n, line, depth = [], 0, len(src), 1, 0
    stack = []  # for each open bracket: its token index; a '${' entry means "back to the template when it closes"

    def prev_sig():
        return toks[-1] if toks else None

    def regex_ok():
        p = prev_sig()
        if p is None:
            return True
        if p.t == "p":
            return p.v not in (")", "]")
        if p.t == "id":
            return p.v in KEYWORDS_BEFORE_REGEX
        return False

    def template(i, line):
        """scan template text from i (just after ` or a closing }); returns (i, line, ended)"""
        start = i
        while i < n:
            c = src[i]
            if c == "\\":
                i += 2
                continue
            if c == "`":
                toks.append(Tok("tmpl", src[start:i], line, depth))
                return i + 1, line + src.count("\n", start, i), True
            if c == "$" and i + 1 < n and src[i + 1] == "{":
                toks.append(Tok("tmpl", src[start:i], line, depth))
                return i + 2, line + src.count("\n", start, i), False
            i += 1
        return i, line, True

    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r\f\v﻿":
            i += 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            line += src.count("\n", i, j)
            i = j
            continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif src[j] == "\n":
                    break
                j += 1
            toks.append(Tok("str", src[i + 1:j], line, depth))
            i = j + 1
            continue
        if c == "`":
            t0 = line
            i, line, ended = template(i + 1, line)
            toks[-1].line = t0
            if not ended:
                toks.append(Tok("p", "${", line, depth))
                stack.append(("${", len(toks) - 1))
                depth += 1
            continue
        if ID_START.match(c):
            m = ID_CHARS.match(src, i + 1)
            toks.append(Tok("id", src[i:m.end()], line, depth))
            i = m.end()
            continue
        if c.isdigit() or (c == "." and i + 1 < n and src[i + 1].isdigit()):
            m = NUM.match(src, i)
            toks.append(Tok("num", m.group(0), line, depth))
            i = m.end()
            continue
        if c == "/" and regex_ok():
            j, cls = i + 1, False
            while j < n and src[j] != "\n":
                ch = src[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    cls = True
                elif ch == "]":
                    cls = False
                elif ch == "/" and not cls:
                    break
                j += 1
            j += 1
            while j < n and src[j].isalpha():
                j += 1
            toks.append(Tok("re", src[i:j], line, depth))
            i = j
            continue
        if c in "([{":
            toks.append(Tok("p", c, line, depth))
            stack.append((c, len(toks) - 1))
            depth += 1
            i += 1
            continue
        if c in ")]}":
            depth = max(0, depth - 1)
            kind, oi = stack.pop() if stack else (None, None)
            if kind == "${":
                toks.append(Tok("p", "}", line, depth))
                toks[oi].close = len(toks) - 1
                t0 = line
                i, line, ended = template(i + 1, line)
                toks[-1].line = t0
                if not ended:
                    toks.append(Tok("p", "${", line, depth))
                    stack.append(("${", len(toks) - 1))
                    depth += 1
                continue
            toks.append(Tok("p", c, line, depth))
            if oi is not None:
                toks[oi].close = len(toks) - 1
            i += 1
            continue
        for p in PUNCT3 + PUNCT2:
            if src.startswith(p, i):
                toks.append(Tok("p", p, line, depth))
                i += len(p)
                break
        else:
            toks.append(Tok("p", c, line, depth))
            i += 1
    for k, t in enumerate(toks):
        t.i = k
    return toks


CONT_PREV_OK = {")", "]", "}"}  # punctuation after which a newline may end a statement
CONT_NEXT = {".", "?.", "?", ":", ",", "+", "-", "*", "/", "%", "&&", "||", "??", ")", "]", "}", "=", "==", "===",
             "!=", "!==", "<", ">", "<=", ">=", "|", "&", "^", "=>", "(", "[", "**", "instanceof", "in", "of"}


def stmt_end(toks, k, D):
    """index of the token that ends the expression starting at k, at depth D: a ',' or ';' at depth D, a closer that
    leaves depth D, or a newline that ends the statement (automatic semicolon)"""
    n = len(toks)
    while k < n:
        t = toks[k]
        if t.depth < D or (t.depth == D and t.t == "p" and t.v in (",", ";")):
            return k
        if t.depth == D and k > 0:
            p = toks[k - 1]
            if t.line > p.line and (p.t != "p" or p.v in CONT_PREV_OK) and t.v not in CONT_NEXT and t.t != "tmpl":
                return k
        if t.t == "p" and t.close is not None and t.v in "([{":
            k = t.close + 1
            continue
        k += 1
    return n


def declarations(toks, D):
    """top-level declarations at depth D: list of (name, token index, kind, span (start, end) of its own body)"""
    out, k, n = [], 0, len(toks)
    while k < n:
        t = toks[k]
        if t.depth != D or t.t != "id" or (k and toks[k - 1].t == "p" and toks[k - 1].v in (".", "?.")):
            k += 1
            continue
        if t.v in ("function", "class") and k + 1 < n:
            j = k + 1
            if toks[j].v == "*":
                j += 1
            if toks[j].t == "id":
                end = j
                while end < n and not (toks[end].v == "{" and toks[end].depth == D):
                    end += 1
                close = toks[end].close if end < n and toks[end].close else end
                out.append((toks[j].v, j, t.v, (k, close)))
                k = close + 1
                continue
        if t.v in ("const", "let", "var"):
            k += 1
            while k < n:
                a = toks[k]
                names = []
                if a.t == "id":
                    names.append(a.i)
                    k += 1
                elif a.v in ("{", "[") and a.close:
                    for b in toks[k + 1:a.close]:
                        nx = toks[b.i + 1]
                        if b.t == "id" and nx.v in (",", "}", "]", "=") and toks[b.i - 1].v != "=":
                            names.append(b.i)
                    k = a.close + 1
                else:
                    break
                start = k
                if k < n and toks[k].v == "=":
                    k = stmt_end(toks, k + 1, D)
                for ni in names:
                    out.append((toks[ni].v, ni, t.v, (start, k)))
                if k < n and toks[k].v == "," and toks[k].depth == D:
                    k += 1
                    continue
                break
            continue
        k += 1
    return out


def in_function(toks):
    """for each token: True when it sits inside a function body (a { after `=>` or after a function's parameters)"""
    out, stack = [False] * len(toks), []  # stack of booleans: is this open bracket a function body?
    for k, t in enumerate(toks):
        if t.t == "p" and t.v in (")", "]", "}") and stack and t.close is None:
            pass
        out[k] = any(stack)
        if t.t == "p" and t.v in ("(", "[", "{", "${"):
            fb = False
            if t.v == "{" and k:
                p = toks[k - 1]
                if p.v == "=>":
                    fb = True
                elif p.v == ")":
                    for o in range(k - 2, -1, -1):
                        if toks[o].v == "(" and toks[o].close == k - 1:
                            q = toks[o - 1] if o else None
                            q2 = toks[o - 2] if o > 1 else None
                            fb = q is not None and (q.v == "function" or (q2 is not None and q2.v == "function") or
                                                    (q.t == "id" and q.v not in ("if", "for", "while", "switch", "catch", "with")))
                            break
            stack.append(fb)
        elif t.t == "p" and t.v in (")", "]", "}") and stack:
            stack.pop()
    return out


def is_key(toks, k):
    """an identifier used as an object key ({a: …}) or after a dot is not a reference to a variable"""
    p = toks[k - 1] if k else None
    if p is not None and p.t == "p" and p.v in (".", "?."):
        return True
    nx = toks[k + 1] if k + 1 < len(toks) else None
    return nx is not None and nx.v == ":" and p is not None and p.v in ("{", ",")


# ---------------------------------------------------------------- the files
def script_files():
    """the scripts index.html loads, in order (relative paths)"""
    html = read(ROOT / "index.html")
    return re.findall(r'<script[^>]*\bsrc="([^"]+)"', html)


GAME_DIR = "js/game/"


def load_js():
    files = {}
    for f in script_files():
        if f.startswith("voice/"):
            continue  # generated lists
        p = ROOT / f
        if not p.exists():
            add("error", "missing-file", "index.html", f"<script src=\"{f}\"> does not exist")
            continue
        src = read(p)
        toks = tokenize(src)
        if toks and (toks[-1].depth != 0 or any(t.t == "p" and t.v in ("(", "[", "{", "${") and t.close is None for t in toks)):
            add("error", "parse", f, "brackets don't balance as this tool reads them: a syntax error, or a construct the "
                "tokenizer misreads (then fix tools/inspector.py); the other checks on this file may be wrong")
        files[f] = {"src": src, "toks": toks, "lines": src.split("\n")}
    return files


def decl_depth(toks):
    for t in toks[:40]:
        if t.t == "str" and t.v == "use strict":
            return t.depth
    for t in toks:
        if t.t == "id" and t.v in ("const", "let", "function", "var"):
            return t.depth
    return 0


# ---------------------------------------------------------------- checks
def check_names(files, test_text, html):
    shared = defaultdict(list)  # name -> [(file, tok index, kind, span)]
    for f, d in files.items():
        D = decl_depth(d["toks"])
        d["D"] = D
        d["decls"] = declarations(d["toks"], D)
        own = defaultdict(list)
        for name, ti, kind, span in d["decls"]:
            own[name].append(d["toks"][ti].line)
            if f.startswith(GAME_DIR):
                shared[name].append((f, ti, kind, span))
        if not f.startswith(GAME_DIR):
            for name, lines in own.items():
                if len(lines) > 1:
                    add("error", "dup-def", f"{f}:{lines[1]}", f"`{name}` is declared again (first at line {lines[0]})")
    SHARED_NAMES.update(shared)
    for name, defs in shared.items():
        if len(defs) > 1:
            first = defs[0]
            for f, ti, kind, span in defs[1:]:
                add("error", "dup-def", f"{f}:{files[f]['toks'][ti].line}",
                    f"`{name}` is also defined in {first[0]}:{files[first[0]]['toks'][first[1]].line}: the later one wins silently")

    # where the window.__estelar export sits (screens.js): references inside it only serve the tests
    export = None
    for f, d in files.items():
        T = d["toks"]
        for k in range(len(T) - 4):
            if T[k].v == "window" and T[k + 2].v == "__estelar" and T[k + 3].v == "=" and T[k + 4].v == "{":
                export = (f, k + 4, T[k + 4].close)

    # references by name: all files (shared scope), each IIFE file on its own
    refs = defaultdict(list)  # name -> [(file, tok index)]
    for f, d in files.items():
        T = d["toks"]
        for k, t in enumerate(T):
            if t.t == "id" and not is_key(T, k):
                refs[t.v].append((f, k))
    html_words = set(re.findall(r"[A-Za-z_$][\w$]*", html))

    def report_unused(name, f, ti, span, used, exported):
        line = files[f]["toks"][ti].line
        if name in ALLOW:
            return
        if not used and not exported and name not in html_words:
            if re.search(r"\b" + re.escape(name) + r"\b", test_text):
                add("info", "test-only", f"{f}:{line}", f"`{name}` is used only by tests (they call it by name)")
            else:
                add("warn", "unused", f"{f}:{line}", f"`{name}` is never used")
        elif not used and exported:
            if re.search(r"\b" + re.escape(name) + r"\b", test_text):
                add("info", "test-only", f"{f}:{line}", f"`{name}` is used only by tests (window.__estelar)")
            else:
                add("warn", "unused", f"{f}:{line}", f"`{name}` is only exported in window.__estelar and no test reads it")

    for name, defs in shared.items():
        f, ti, kind, span = defs[0]
        own = {(df, k) for df, dti, _, (a, b) in defs for k in range(a, b + 1)} | {(df, dti) for df, dti, _, _ in defs}
        used = exported = False
        for rf, rk in refs.get(name, []):
            if (rf, rk) in own:
                continue
            if export and rf == export[0] and export[1] < rk < export[2]:
                exported = True
            else:
                used = True
        report_unused(name, f, ti, span, used, exported)
    for f, d in files.items():
        if f.startswith(GAME_DIR):
            continue
        T = d["toks"]
        for name, ti, kind, (a, b) in d["decls"]:
            used = any(rf == f and rk != ti and not (a <= rk <= b) for rf, rk in refs.get(name, []))
            if not used and name not in ALLOW:
                add("warn", "unused", f"{f}:{T[ti].line}", f"`{name}` is never used in this file")


def check_settings(files):
    """DEF_SETTINGS keys that nothing reads (other than the defaults themselves)"""
    for f, d in files.items():
        T = d["toks"]
        for k, t in enumerate(T):
            if t.v == "DEF_SETTINGS" and k + 2 < len(T) and T[k + 1].v == "=" and T[k + 2].v == "{":
                o = T[k + 2]
                keys = [(T[j].v, T[j].line) for j in range(o.i + 1, o.close) if T[j].depth == o.depth + 1 and is_key(T, j)]
                for key, line in keys:
                    used = False
                    for g, e in files.items():
                        for j, u in enumerate(e["toks"]):
                            if (g == f and o.i < j < o.close):
                                continue
                            if (u.t == "id" and u.v == key and j and e["toks"][j - 1].v in (".", "?.")) or (u.t == "str" and u.v == key):
                                used = True
                                break
                        if used:
                            break
                    if not used:
                        add("warn", "settings", f"{f}:{line}", f"setting `{key}` is saved but nothing reads it")


def check_dup_keys(files):
    for f, d in files.items():
        T = d["toks"]
        for t in T:
            if t.v != "{" or t.close is None:
                continue
            seen = {}
            for j in range(t.i + 1, t.close):
                u = T[j]
                if u.depth != t.depth + 1 or u.t not in ("id", "str", "num"):
                    continue
                if T[j + 1].v == ":" and T[j - 1].v in ("{", ","):
                    if u.v in seen:
                        add("error", "dup-key", f"{f}:{u.line}", f"key `{u.v}` appears twice in one object (first at line {seen[u.v]}); the first value is lost")
                    else:
                        seen[u.v] = u.line


def check_dup_code(files, css_text):
    """repeated long lines and repeated 3-line blocks in the game code (not content data)"""
    norm = lambda s: re.sub(r"\s+", "", s)
    seen_line, seen_win = {}, {}
    for f, d in files.items():
        if f.startswith("content/"):
            continue
        L = [norm(x) for x in d["lines"]]
        for i, x in enumerate(L):
            if len(x) >= 90 and not x.startswith(("//", "/*", "*")):
                if x in seen_line and seen_line[x][0] != (f, i):
                    g, j = seen_line[x][0]
                    add("warn", "dup-code", f"{f}:{i + 1}", f"same line as {g}:{j + 1}: {d['lines'][i].strip()[:70]}…")
                else:
                    seen_line.setdefault(x, [(f, i)])
        for i in range(len(L) - 2):
            w = L[i:i + 3]
            if all(len(x) >= 25 for x in w) and not any(len(x) >= 90 for x in w):
                key = "\n".join(w)
                if key in seen_win:
                    g, j = seen_win[key]
                    if (g, j) != (f, i) and not (g == f and abs(j - i) < 3):
                        add("warn", "dup-code", f"{f}:{i + 1}", f"same 3 lines as {g}:{j + 1}")
                else:
                    seen_win[key] = (f, i)
    # CSS: identical declaration blocks under different selectors
    blocks = defaultdict(list)
    for m in re.finditer(r"([^{}]+)\{([^{}]+)\}", re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)):
        body = ";".join(sorted(x.strip() for x in m.group(2).split(";") if x.strip()))
        if len(body) >= 120:
            blocks[body].append(m.group(1).strip())
    for body, sels in blocks.items():
        if len(sels) > 1:
            add("warn", "dup-code", "css/game.css", f"same declarations under {len(sels)} rules: {' | '.join(s[:40] for s in sels[:3])} (merge the selectors?)")


def check_practices(files):
    for f, d in files.items():
        T, src = d["toks"], d["src"]
        if not any(t.t == "str" and t.v == "use strict" for t in T[:60]):
            add("error", "strict", f"{f}:1", "no 'use strict'")
        for k, t in enumerate(T):
            p = T[k - 1] if k else None
            if t.t != "id":
                continue
            if t.v == "console" and T[k + 1].v == "." and T[k + 2].v in ("log", "debug") and f != "js/perf.js":
                add("error", "console", f"{f}:{t.line}", f"console.{T[k + 2].v} left in game code")
            if t.v == "debugger":
                add("error", "console", f"{f}:{t.line}", "debugger statement")
            if t.v == "eval" and T[k + 1].v == "(" and not (p and p.v == "."):
                add("error", "eval", f"{f}:{t.line}", "eval()")
            if t.v == "Function" and p and p.v == "new":
                add("error", "eval", f"{f}:{t.line}", "new Function()")
            if t.v == "write" and p and p.v == "." and k > 1 and T[k - 2].v == "document":
                add("warn", "eval", f"{f}:{t.line}", "document.write")
        # [todo]
        for i, line in enumerate(d["lines"]):
            for m in re.finditer(r"\b(TODO|FIXME|XXX|HACK)\b", line):
                add("info", "todo", f"{f}:{i + 1}", line.strip()[:100])
        # [size] files
        kb = len(src.encode("utf-8")) / 1024
        if kb > FILE_KB and not f.startswith("content/"):
            add("warn", "size", f, f"{kb:.0f} KB: the biggest script; split a section into its own file next time it grows")
        D = d.get("D", 0)
        # [size] functions: function declarations and arrow / function expressions with a block body
        for k, t in enumerate(T):
            name, body = None, None
            if t.v == "function" and t.t == "id":
                j = k + 1
                name = T[j].v if T[j].t == "id" else None
                while j < len(T) and T[j].v != "(":
                    j += 1
                if j < len(T) and T[j].close is not None and T[j].close + 1 < len(T) and T[T[j].close + 1].v == "{":
                    body = T[T[j].close + 1]
            elif t.v == "=>" and k + 1 < len(T) and T[k + 1].v == "{":
                body = T[k + 1]
                j = k - 1
                if T[j].v == ")" :
                    # find the opener of the parameter list
                    for o in range(j - 1, -1, -1):
                        if T[o].v == "(" and T[o].close == j:
                            j = o
                            break
                j -= 1
                if j >= 1 and T[j].v == "=" and T[j - 1].t == "id":
                    name = T[j - 1].v
                elif j >= 1 and T[j].v == ":" and T[j - 1].t in ("id", "str"):
                    name = T[j - 1].v
            if body is None or body.close is None or body.depth < D:
                continue  # D: the IIFE that wraps a whole file is not a function to split
            a, b = body.line, T[body.close].line
            chars = sum(len(x) for x in d["lines"][a - 1:b])
            if (b - a + 1) > FUNC_LINES or chars > FUNC_CHARS:
                add("warn", "size", f"{f}:{a}", f"function `{name or '(anonymous)'}`: {b - a + 1} lines, {chars // 1000} k chars")
        # [listener]: listeners / intervals added inside a function (so possibly many times) without a remove
        top_names = {x[0] for x in d.get("decls", [])} | (SHARED_NAMES if f.startswith(GAME_DIR) else set())
        infn = in_function(T)
        removed = set(re.findall(r"removeEventListener\(\s*'([\w-]+)'", src))
        for k, t in enumerate(T):
            if t.v == "addEventListener" and T[k + 1].v == "(" and infn[k] and t.depth > D:
                ev = T[k + 2].v if T[k + 2].t == "str" else "?"
                target = T[k - 2].v if k >= 2 and T[k - 1].v == "." else "window"
                once = "once" in "".join(x.v for x in T[k:(T[k + 1].close or k)])
                persistent = target in ("window", "document", "body", ")") or target in top_names
                if ev not in removed and not once and persistent and f != "js/perf.js":
                    add("warn", "listener", f"{f}:{t.line}", f"'{ev}' listener on `{target}` added inside a function and never removed: check it can't be added twice")
            if t.v == "setInterval" and "clearInterval" not in src:
                add("warn", "listener", f"{f}:{t.line}", "setInterval with no clearInterval in this file")


def check_innerhtml(files):
    """innerHTML / insertAdjacentHTML / outerHTML with interpolated values not passed through esc() (or a *HTML builder)"""
    safe_call = re.compile(r"^(esc|[\w$]*(HTML|Html|html)|starsTxt|fmt\w*|Math\.\w+|String|Number|\w+\.toFixed|\w+\.length)\b")
    for f, d in files.items():
        T = d["toks"]
        for k, t in enumerate(T):
            if t.v not in ("innerHTML", "outerHTML", "insertAdjacentHTML") or k + 1 >= len(T):
                continue
            if t.v == "insertAdjacentHTML":
                if T[k + 1].v != "(":
                    continue
                a, b = k + 2, T[k + 1].close
            else:
                if T[k + 1].v not in ("=", "+="):
                    continue
                a = k + 2
                b = stmt_end(T, a, T[k + 1].depth)
            raw = []
            j = a
            while j < b:
                u = T[j]
                if u.v == "${" and u.close:
                    expr = "".join(x.v if x.t != "str" else "'" + x.v + "'" for x in T[j + 1:u.close])
                    lit = re.fullmatch(r"[^?]*\?\s*'[^']*'\s*:\s*'[^']*'", expr) or ".repeat(" in expr
                    if not lit and not safe_call.match(expr) and not re.fullmatch(r"[\d.+\-*/() ]+|'[^']*'", expr) and not re.search(r"\besc\(", expr):
                        raw.append(expr)
                    j = u.close + 1
                    continue
                j += 1
            for expr in raw:
                add("info", "innerhtml", f"{f}:{t.line}", f"{t.v} interpolates `{expr[:60]}` without esc()")


def check_css(html, js_all, css_text):
    css = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    sels = set()
    for m in re.finditer(r"([^{};]+)\{", css):
        s = m.group(1)
        if s.strip().startswith("@"):
            continue
        s = re.sub(r"\[[^\]]*\]|\"[^\"]*\"|'[^']*'", "", s)  # attribute selectors
        for kind, name in re.findall(r"([.#])(-?[A-Za-z_][\w-]*)", s):
            sels.add((kind, name))
    text = html + "\n" + js_all
    words = set(re.findall(r"[\w-]+", text))
    prefixes = set(re.findall(r"""['"` ]([a-z][\w]*-)['"`]\s*\+|['"` ]([a-z][\w]*-)\$\{""", text))
    prefixes = {a or b for a, b in prefixes}
    for kind, name in sorted(sels):
        if name in words or any(name.startswith(p) for p in prefixes):
            continue
        line = css_text[:css_text.find(kind + name)].count("\n") + 1
        add("warn", "css-unused", f"css/game.css:{line}", f"{kind}{name}: no HTML or script names it")


ASSET_RE = re.compile(r"(?<![\w/.-])(?:\.\./)?((?:art|voice|icons|css|js|content|fonts)/[\w./-]+?\.(?:webp|png|jpe?g|svg|gif|mp3|ogg|wav|js|css|json|webmanifest))\b")


def check_files(texts):
    """files named in code / CSS / HTML that don't exist; art nothing names; voice index vs mp3 files"""
    named = set()
    for f, src in texts.items():
        for i, line in enumerate(src.split("\n")):
            for m in ASSET_RE.finditer(line):
                p = m.group(1)
                named.add(p)
                if "${" in p:
                    continue
                if not (ROOT / p).exists():
                    add("error", "missing-file", f"{f}:{i + 1}", f"{p} does not exist")
    alltext = "\n".join(texts.values())
    tprefix = set(re.findall(r"([\w-]+[_-])\$\{", alltext))  # art/map/mascot_${…}.webp names every mascot_*
    tfolder = set(re.findall(r"(art/[\w/-]+/)\$\{", alltext))  # art/ship/crew/${…}.webp names everything in that folder
    for p in sorted((ROOT / "art").rglob("*")):
        if p.is_file():
            stem = p.stem
            if stem not in alltext and rel(p) not in named and not any(stem.startswith(x) for x in tprefix) and not any(rel(p).startswith(x) for x in tfolder):
                add("warn", "art-unused", rel(p), f"nothing names it ({p.stat().st_size // 1024} KB)")
    # voice
    for folder in ("voice", "voice/en"):
        idx = ROOT / folder / "index.js"
        if not idx.exists():
            continue
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", read(idx), re.S)
        try:
            data = json.loads(m.group(1))
        except Exception:
            add("error", "voice-missing", rel(idx), "can't read the voice index")
            continue
        lst = data.get("lines") or data.get("have") or next((v for v in data.values() if isinstance(v, list)), [])
        listed = set(lst)
        files = {p.stem for p in (ROOT / folder).glob("*.mp3")}
        for h in sorted(listed - files):
            add("error", "voice-missing", f"{folder}/{h}.mp3", "listed in index.js, file missing (the device voice will say it)")
        orphans = sorted(files - listed)
        if orphans:
            kb = sum((ROOT / folder / (h + ".mp3")).stat().st_size for h in orphans) // 1024
            add("warn", "voice-orphan", folder, f"{len(orphans)} recordings no longer listed in index.js ({kb} KB; first: {', '.join(orphans[:3])}). tools/make_voice.py can prune them" if orphans else "")


def check_docs():
    doc = read(ROOT / "CLAUDE.md")
    ticks = set(re.findall(r"`([^`\s]+)`", doc))
    for t in sorted(ticks):
        if re.fullmatch(r"(?:js|content|css|tools|tests|docs|art|voice|icons)/[\w./-]+\.\w+", t) and "<" not in t and "*" not in t:
            if not (ROOT / t).exists():
                add("warn", "docs", "CLAUDE.md", f"names `{t}`, which doesn't exist")
    want = [*ROOT.glob("js/*.js"), *ROOT.glob("js/game/*.js"), *ROOT.glob("content/*.js"), *ROOT.glob("tools/*.py"),
            *ROOT.glob("tests/test_*.py"), ROOT / "tests/smoke_test.py"]
    for p in sorted(want):
        r = rel(p)
        if r not in doc and p.name not in doc:
            add("warn", "docs", "CLAUDE.md", f"doesn't mention {r}")
    # a test file in run_all's TIMES / QUICK lists that doesn't exist
    ra = read(ROOT / "tests/run_all.py")
    for name in set(re.findall(r'"((?:test_\w+|smoke_test)\.py)"', ra)):
        if not (ROOT / "tests" / name).exists():
            add("warn", "docs", "tests/run_all.py", f"lists {name}, which doesn't exist")


# ---------------------------------------------------------------- content checks (Node, optional)
NODE_JS = r"""
const vm=require('vm'),fs=require('fs');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
function load(files){const w={};w.window=w;const c=vm.createContext(w);for(const [name,src] of files){try{vm.runInContext(src,c,{filename:name})}catch(e){w.__err=(w.__err||[]).concat(name+': '+e.message)}}return w}
const sentence=o=>{for(const k in o)if(typeof o[k]==='string'&&o[k].includes('{_}'))return o[k];return ''};
function summary(w){
  const out={};const C=w.ESTELAR_CONTENT||{},EN=(w.ESTELAR_PACKS||{}).en||{};
  const tr=(T)=>T&&T.UNITS?T.UNITS.map(u=>({id:u.id,game:u.game||'shooter',side:u.side||null,steps:(u.steps||[]).map(s=>[s.id,s.type])})):null;
  out.pt=tr(C.trail);out.en=tr(EN.trail);
  const items=L=>L?L.map(o=>[o.id,sentence(o)||o.t||'']):null;
  out.verbs=items((C.verbs||{}).ITEMS);out.nouns=items((C.nouns||{}).ITEMS);out.poss=items((C.poss||{}).ITEMS);out.ensh=items((EN.shooter||{}).ITEMS);
  out.err=w.__err||[];
  return out;
}
const res={now:summary(load(input.now)),hist:[]};if(process.env.INSPECT_DEBUG)for(const h of input.hist){const files=input.now.map(([n,s])=>[n,h.files[n]!==undefined?h.files[n]:s]);const s=summary(load(files));console.error(h.rev,Object.keys(h.files).join(' '),(s.pt||[]).length,(s.en||[]).length,(s.verbs||[]).length,s.err.join('|').slice(0,150))}
for(const h of input.hist){const files=input.now.map(([n,s])=>[n,h.files[n]!==undefined?h.files[n]:s]);res.hist.push({rev:h.rev,s:summary(load(files))})}
process.stdout.write(JSON.stringify(res));
"""

CONTENT_FILES = ["content/shooter-pt.js", "content/verbs-pt.js", "content/nouns-pt.js", "content/possess-pt.js", "content/objects-pt.js", "content/trail.js", "content/hub.js",
                 "content/en.js", "content/shooter-en.js", "content/objects-en.js", "content/trail-en.js", "content/hub-en.js"]
HISTORY_FILES = ["content/trail.js", "content/trail-en.js", "content/verbs-pt.js", "content/nouns-pt.js", "content/possess-pt.js", "content/shooter-en.js"]


def git(*args, input=None):
    r = subprocess.run(["git", *args], cwd=ROOT, input=input, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace"))
    return r.stdout


def check_content(use_git=True):
    node = shutil.which("node")
    if not node:
        add("info", "node", "-", "Node not found: content history checks skipped ([step-ids], [item-ids], [side])")
        return
    now = [(f, read(ROOT / f)) for f in CONTENT_FILES if (ROOT / f).exists()]
    hist = []
    if use_git and shutil.which("git"):
        try:
            revs = {}
            for f in HISTORY_FILES:
                for rev in git("log", "--format=%h", "--", f).decode().split():
                    revs.setdefault(rev, set()).add(f)
            # one git process for every old file
            req = [(rev, f) for rev, fl in revs.items() for f in sorted(fl)]
            out = git("cat-file", "--batch", input="".join(f"{rev}:{f}\n" for rev, f in req).encode())
            pos, byrev = 0, defaultdict(dict)
            for rev, f in req:
                nl = out.index(b"\n", pos)
                head = out[pos:nl].decode().split()
                pos = nl + 1
                if len(head) < 3 or head[1] == "missing":
                    continue
                size = int(head[2])
                byrev[rev][f] = out[pos:pos + size].decode("utf-8", "replace")
                pos += size + 1
            hist = [{"rev": rev, "files": files} for rev, files in byrev.items()]
        except Exception as e:
            add("info", "step-ids", "-", f"git history not read ({str(e).strip()[:80]})")
    r = subprocess.run([node, "-e", NODE_JS], cwd=ROOT, input=json.dumps({"now": now, "hist": hist}).encode(),
                       capture_output=True, timeout=60)
    if r.returncode:
        add("error", "node", "-", "content didn't load in Node: " + r.stderr.decode("utf-8", "replace")[:200])
        return
    if os.environ.get("INSPECT_DEBUG"):
        print(r.stderr.decode("utf-8", "replace"), file=sys.stderr)
    res = json.loads(r.stdout)
    cur = res["now"]
    add("info", "history", "-", f"content checked against {len(res['hist'])} old versions from git")
    for e in cur["err"]:
        add("error", "node", "-", "content error: " + e[:160])
    for course, fname in (("pt", "content/trail.js"), ("en", "content/trail-en.js")):
        units = cur.get(course) or []
        seen, steps = {}, {}
        for u in units:
            for sid, typ in u["steps"]:
                if sid in steps:
                    add("error", "step-ids", fname, f"step id {sid} is used twice ({course})")
                steps[sid] = typ
        ids = {u["id"] for u in units}
        grammar = {u["id"] for u in units if u["game"] == "shooter"}
        hosts = defaultdict(list)
        for u in units:
            if u["side"]:
                hosts[u["side"]].append(u["id"])
                if u["side"] not in grammar:
                    add("error", "side", fname, f"Carga station {u['id']} sits beside {u['side']}, which is not a grammar unit")
        for h, us in hosts.items():
            if len(us) > 1:
                add("error", "side", fname, f"{h} has {len(us)} Carga stations ({', '.join(us)}); the rule is at most one")
        # history: ids that existed and are gone; ids that came back with another type
        gone, retyped = {}, {}
        for h in res["hist"]:
            for u in h["s"].get(course) or []:
                for sid, typ in u["steps"]:
                    if sid not in steps:
                        gone.setdefault(sid, h["rev"])
                    elif steps[sid] != typ:
                        retyped.setdefault(sid, (h["rev"], typ))
        for sid, (rev, typ) in sorted(retyped.items()):
            add("warn", "step-ids", fname, f"step id {sid} was a '{typ}' step in {rev}, now '{steps[sid]}': saved stars carry over to a different step")
        if gone:
            add("warn", "step-ids", fname, f"{len(gone)} step ids from the git history are gone ({course}): {', '.join(sorted(gone)[:8])}{' …' if len(gone) > 8 else ''}. Fine if those steps were removed on purpose; a renamed id orphans its saved stars")
    for key, fname in (("verbs", "content/verbs-pt.js"), ("nouns", "content/nouns-pt.js"), ("poss", "content/possess-pt.js"), ("ensh", "content/shooter-en.js")):
        items = cur.get(key) or []
        ids, texts = {}, {}
        for iid, text in items:
            if iid in ids:
                add("error", "item-ids", fname, f"sentence id {iid} is used twice")
            ids[iid] = text
            if text and text in texts:
                add("info", "item-ids", fname, f"the same sentence twice: ids {texts[text]} and {iid}: {text[:60]}")
            texts.setdefault(text, iid)
        reused = {}
        for h in res["hist"]:
            for iid, text in h["s"].get(key) or []:
                if iid in ids and text and ids[iid] and text != ids[iid]:
                    reused.setdefault(iid, (h["rev"], text))
        for iid, (rev, text) in sorted(reused.items(), key=lambda x: str(x[0])):
            add("info", "item-ids", fname, f"id {iid} had another sentence in {rev}: \"{text[:50]}\" → \"{ids[iid][:50]}\" (a fix is fine; a new sentence needs a new id)")


# ---------------------------------------------------------------- report
def main(argv):
    verbose = "-v" in argv or "--verbose" in argv
    as_json = "--json" in argv
    t0 = time.time()
    files = load_js()
    html = read(ROOT / "index.html")
    css_text = read(ROOT / "css/game.css")
    tests_text = "\n".join(read(p) for p in (ROOT / "tests").glob("*.py"))
    js_all = "\n".join(d["src"] for d in files.values())
    check_names(files, tests_text, html)
    check_settings(files)
    check_dup_keys(files)
    check_dup_code(files, css_text)
    check_practices(files)
    check_innerhtml(files)
    check_css(html, js_all, css_text)
    texts = {f: d["src"] for f, d in files.items()}
    texts["index.html"] = html
    texts["css/game.css"] = css_text
    texts["manifest.webmanifest"] = read(ROOT / "manifest.webmanifest")
    check_files(texts)
    check_docs()
    if "--no-node" not in argv:
        check_content(use_git="--no-git" not in argv)
    secs = time.time() - t0
    errors = [x for x in findings if x["level"] == "error"]
    warns = [x for x in findings if x["level"] == "warn"]
    infos = [x for x in findings if x["level"] == "info"]
    if as_json:
        print(json.dumps({"seconds": round(secs, 2), "findings": findings}, ensure_ascii=False, indent=1))
        return 1 if errors else 0
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print(f"Estelar inspector: {len(files)} scripts, {secs:.1f} s")

    def block(title, items, show_all):
        if not items:
            return
        print(f"\n{title} ({len(items)})")
        bycheck = defaultdict(list)
        for x in items:
            bycheck[x["check"]].append(x)
        for check, xs in bycheck.items():
            shown = xs if show_all else xs[:SHOW]
            for x in shown:
                print(f"  [{check}] {x['where']}: {x['msg']}")
            if len(xs) > len(shown):
                print(f"  [{check}] … and {len(xs) - len(shown)} more (-v shows all)")

    block("ERRORS: fix before pushing", errors, True)
    block("WARNINGS: worth a look", warns, verbose)
    if verbose:
        block("INFO", infos, True)
    elif infos:
        counts = defaultdict(int)
        for x in infos:
            counts[x["check"]] += 1
        print("\nINFO: " + ", ".join(f"{k} {v}" for k, v in counts.items()) + " (-v lists them)")
    print("\n" + ("ERRORS: " + str(len(errors)) if errors else "No errors") + f", {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
