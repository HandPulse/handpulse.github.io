# Bloc «Porteria: conjunta i per porter» al PDF: amb dos porters, cada porteria prou ampla i sense números encavalcats
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
FOTO = sys.argv[2] if len(sys.argv) > 2 else ""
ROSTER = [{"d": 12, "n": "Porter Dotze", "gk": True}, {"d": 79, "n": "Porter Setanta", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9)]
acts = []; i = 0
for k in range(84):
    i += 1; gk = 12 if k % 3 else 79
    acts.append({"i": i, "t": 20 * i, "p": 1 + (i > 42), "e": "R", "d": 6 + k % 5, "a": "G" if k % 3 == 0 else "A", "k": None, "z": ["9C", "6C", "9E", "6D", "EE"][k % 5], "g": 1 + k % 9, "s": None, "gk": gk, "rgk": 16})
for k in range(30):
    i += 1; acts.append({"i": i, "t": 20 * i, "p": 1 + (k > 14), "e": "N", "d": [3, 5, 7, 9][k % 4], "a": "G" if k % 2 else "A", "k": None, "z": "9C", "g": 1 + k % 9, "s": None, "gk": 12, "rgk": 16})
M = {"id": "P01", "rival": "CH Prova", "date": "2026-11-29", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 12, "rgk": 16, "rivals": [{"d": 16, "n": "Porter Rival", "gk": True}], "acts": acts, "seq": i, "squad": [12, 79, 3, 5, 7, 9], "upd": 1}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {"P01": {"rival": "CH Prova", "n": i, "upd": 1, "sc": [15, 28], "date": "2026-11-29", "done": True}}, "guideV": 1}
MES = """() => { const c = document.querySelector('#print .gkgoals'); if (!c) return null; let n = 0, ex = [];
  [...c.querySelectorAll('.gcell')].forEach(cell => { const T = [], w = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT); let nd;
    while ((nd = w.nextNode())) { if (!nd.textContent.trim() || nd.parentElement.closest('h4')) continue; const rg = document.createRange(); rg.selectNodeContents(nd); const r = rg.getBoundingClientRect(); if (r.width > 0) T.push({ r: r, s: nd.textContent.trim() }); }
    for (let a = 0; a < T.length; a++) for (let b = a + 1; b < T.length; b++) { const x = T[a].r, y = T[b].r;
      const iw = Math.min(x.right, y.right) - Math.max(x.left, y.left), ih = Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top);   // es nota quan es trepitgen més de 3 px en totes dues direccions
      if (iw > 3 && ih > 3) { n++; if (ex.length < 2) ex.push(T[a].s + ' / ' + T[b].s); } } });
  return { porteries: c.querySelectorAll('.gcell').length, amplades: [...c.querySelectorAll('.gcell')].map(x => Math.round(x.getBoundingClientRect().width)), encavalcats: n, ex: ex }; }"""
async def main():
    async with async_playwright() as p:
        mal = 0
        for nom, ample in (("carta", 748), ("A4", 726)):
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": ample, "height": 1000})
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(M)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(600)
            await pg.evaluate("() => { window.print = () => {}; const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
            await pg.evaluate("() => { const s = [...document.querySelectorAll('#rep select')].find(x => [...x.options].some(o => o.value === 'P01')); s.value = 'P01'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(500)
            await pg.evaluate("() => document.querySelector(\"#rep [data-act='print'], #rep [data-act='pdf'], [data-act='rprint']\").click()"); await pg.wait_for_timeout(1200)
            await pg.emulate_media(media="print"); await pg.wait_for_timeout(300)
            r = await pg.evaluate(MES)
            if FOTO and nom == "carta":
                el = await pg.query_selector("#print .gkgoals")
                if el: await el.screenshot(path=FOTO)
            ok = bool(r) and r["porteries"] == 3 and min(r["amplades"]) >= 150 and r["encavalcats"] == 0 and not errs; mal += 0 if ok else 1
            print("%s %-6s %s · errors: %s" % ("✓" if ok else "✗", nom, r, errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
