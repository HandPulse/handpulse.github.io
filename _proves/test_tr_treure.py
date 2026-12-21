# Treure un jugador d'un equip del partidet (i tornar-lo a posar des de la llista «Afegeix»)
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
ROSTER = [{"d": d, "n": "J" + str(d), "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 99}
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"

EQ = "() => [...document.querySelectorAll('#ov .trcol')].map(c => [...c.querySelectorAll('.trp')].map(x => +x.getAttribute('data-v')))"
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, t):
            nonlocal mal; mal += 0 if c else 1; print("%s %s" % ("✓" if c else "✗", t))
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1024, "height": 768}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(700)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=close]'); if (c) c.click(); }")
        await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
        await pg.evaluate(T, '[data-act="sqall"]'); await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(400)
        e0 = await pg.evaluate(EQ)
        await pg.evaluate("() => { const x = [...document.querySelectorAll('#ov .trp')].find(e => e.getAttribute('data-v') === '2'); if (x) x.click(); }"); await pg.wait_for_timeout(250)
        bt = await pg.evaluate("() => !!document.querySelector('#ov [data-act=trout]')")
        await pg.evaluate("() => { const x = document.querySelector('#ov [data-act=trout]'); if (x) x.click(); }"); await pg.wait_for_timeout(250)
        e1 = await pg.evaluate(EQ); ad = await pg.evaluate("() => [...((document.getElementById('tradds') || {}).options || [])].map(o => o.value)")
        ok(any(2 in t for t in e0) and bt and not any(2 in t for t in e1) and "2" in ad, "1-2. el 2 era en un equip %s · botó «Treu-lo»: %s · ara als equips %s · a la llista «Afegeix»: %s" % (e0, bt, e1, "2" in ad))
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=trok]'); if (c) c.click(); }"); await pg.wait_for_timeout(400)
        A = await pg.evaluate("() => [...document.querySelectorAll('#qui [data-act=player]')].map(x => +x.getAttribute('data-v'))"); B = await pg.evaluate("() => [...document.querySelectorAll('[data-act=rplayer]')].map(x => +x.getAttribute('data-v'))")
        ok(2 not in A and 2 not in B and A and B, "3. a la pantalla del partidet, Equip A %s · Equip B %s · el 2 no hi és" % (A, B))
        await pg.evaluate(T, '[data-act="trteams"]'); await pg.wait_for_timeout(400)
        await pg.evaluate("() => { const s = document.getElementById('tradds'); if (s) { s.value = '2'; s.dispatchEvent(new Event('change', { bubbles: true })); } }"); await pg.wait_for_timeout(300)
        e2 = await pg.evaluate(EQ)
        ok(any(2 in t for t in e2), "4. tornat a afegir des de la llista: %s" % e2)
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close(); print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
