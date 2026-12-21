# Partidet d'entrenament en iPad apaïsat: la porteria hi cap (cap botó retallat), el marcador es llegeix i no trepitja «Informe»
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
ROSTER = [{"d": d, "n": "J" + str(d), "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 99}
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"

MES = """() => { const q = document.querySelector('#que'), tall = [...document.querySelectorAll('#que button, #que [data-act]')].filter(x => x.offsetParent && x.scrollWidth > x.clientWidth + 1).length;
  const tn = [...document.querySelectorAll('.score .tn')].filter(x => x.offsetParent && (x.scrollWidth > x.clientWidth + 1 || x.getBoundingClientRect().width < 8)).length;
  const sc = document.querySelector('.score'), inf = document.querySelector('.tools [data-act=report]');
  const solap = sc && inf ? Math.round(sc.getBoundingClientRect().right - inf.getBoundingClientRect().left) : null;
  return { columna: q ? Math.round(q.getBoundingClientRect().width) : 0, tallats: tall, noms_tallats: tn, solapament: solap }; }"""
async def main():
    async with async_playwright() as p:
        mal = 0
        for nom, vp in (("iPad 6a gen", {"width": 1024, "height": 768}), ("iPad Air", {"width": 1180, "height": 820}), ("iPad Pro 11", {"width": 1194, "height": 834})):
            b = await p.chromium.launch(); ctx = await b.new_context(viewport=vp, device_scale_factor=2, is_mobile=True, has_touch=True)
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=close]'); if (c) c.click(); }")
            await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
            await pg.evaluate(T, '[data-act="sqall"]'); await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=trok]') || document.querySelector('#ov [data-act=close]'); if (c) c.click(); }"); await pg.wait_for_timeout(400)
            await pg.evaluate(T, '#qui [data-act="player"][data-v="2"]'); await pg.evaluate(T, '[data-act="ptype"][data-v="LL"]'); await pg.evaluate(T, '[data-act="zone"][data-v="9E"]'); await pg.wait_for_timeout(300)
            r = await pg.evaluate(MES)
            ok = r["columna"] >= 440 and r["tallats"] == 0 and r["noms_tallats"] == 0 and (r["solapament"] is None or r["solapament"] <= 0) and not errs; mal += 0 if ok else 1
            print("%s %-12s %s · errors: %s" % ("✓" if ok else "✗", nom, r, errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
