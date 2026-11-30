/* Fresh files (2026-11-30): GitHub Pages lets browsers reuse a file for 10 minutes, so right after a push a phone could
   run the old game, or a mix of old and new files. After the page loads, this asks the server whether index.html or any
   of its own scripts / styles changed (conditional requests: tiny "not modified" answers when nothing did) and, if one
   did, reloads once; the reload then gets the new copies. Nothing to bump by hand.
   Never during a run (the next start picks the new files up), never from disk, at most once a minute (no loops).
   Browsers that ignore fetch cache modes simply never see a change: no harm. Load it last. → window.EstelarFresh */
(function () {
  'use strict';
  const KEY = 'estelar_fresh';
  const tag = r => r.ok ? (r.headers.get('etag') || r.headers.get('last-modified') || '') : '';
  const F = window.EstelarFresh = {
    reload: () => location.reload(),
    busy: () => document.hidden || !!(window.__estelar && window.__estelar.G && window.__estelar.G.state === 'play'),
    urls, check,
  };
  function urls() {
    const same = u => { try { const x = new URL(u, location.href); x.hash = ''; return x.origin === location.origin ? x.href : null; } catch (e) { return null; } };
    const list = [same(location.href), ...[...document.querySelectorAll('script[src],link[rel=stylesheet][href]')].map(e => same(e.src || e.href))];
    return [...new Set(list.filter(Boolean))];
  }
  async function check() {
    if (!/^https?:$/.test(location.protocol)) return 'disk';
    let last = 0; try { last = +sessionStorage.getItem(KEY) || 0; } catch (e) {}
    if (Date.now() - last < 60000) return 'recent';
    const changed = await Promise.all(urls().map(async u => {
      try {
        const had = tag(await fetch(u, { cache: 'force-cache' }));  // the copy this page most likely ran
        const now = tag(await fetch(u, { cache: 'no-cache' }));     // asks the server; refreshes the cache
        return !!had && !!now && had !== now;
      } catch (e) { return false; }
    }));
    if (!changed.some(Boolean)) return 'same';
    if (F.busy()) return 'later';
    try { sessionStorage.setItem(KEY, String(Date.now())); } catch (e) {}
    F.reload();
    return 'reload';
  }
  if (document.readyState === 'complete') setTimeout(check, 300);
  else addEventListener('load', () => setTimeout(check, 300));
})();
