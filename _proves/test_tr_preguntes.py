# Partidet d'entrenament: després d'una pèrdua per mal passe, l'app pregunta qui l'ha recuperat i ensenya l'altre equip (en les dues direccions)
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
ROSTER = [{"d": d, "n": "J" + str(d), "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 99}
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
async def main():
    async with async_playwright() as p:
        mal = 0
        for nom, dev in (("tauleta", {"viewport": {"width": 1366, "height": 1024}}), ("iPad", p.devices["iPad Pro 11"])):
            b = await p.chromium.launch(); ctx = await b.new_context(**dev)
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=\"close\"]'); if (c) c.click(); }")
            await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
            await pg.evaluate(T, '[data-act="sqall"]'); await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=\"trok\"]') || document.querySelector('#ov [data-act=\"close\"]'); if (c) c.click(); }"); await pg.wait_for_timeout(400)
            A = await pg.evaluate("() => [...document.querySelectorAll('#qui [data-act=\"player\"]')].map(x => +x.getAttribute('data-v'))")
            B = await pg.evaluate("() => [...document.querySelectorAll('[data-act=\"rplayer\"]')].map(x => +x.getAttribute('data-v'))")
            for qui, sel, altre in (("A", '#qui [data-act="player"][data-v="%d"]' % [x for x in A if x not in (1, 12)][0], B), ("B", '[data-act="rplayer"][data-v="%d"]' % [x for x in B if x not in (1, 12)][0], A)):
                await pg.evaluate(T, sel); await pg.wait_for_timeout(150)
                await pg.evaluate(T, '[data-act="action"][data-v="PER"]'); await pg.wait_for_timeout(150)
                await pg.evaluate(T, '[data-act="tipus"][data-v="MP"]'); await pg.wait_for_timeout(200)
                q = await pg.evaluate("() => (document.querySelector('#que .hint, .hint') || {}).textContent || ''")
                ops = await pg.evaluate("() => [...document.querySelectorAll('[data-act=\"opp\"]')].map(x => x.getAttribute('data-v')).filter(v => /^\\d+$/.test(v)).map(Number)")
                tria = [x for x in ops if x not in (1, 12)][0] if ops else None
                if tria is not None: await pg.evaluate(T, '[data-act="opp"][data-v="%d"]' % tria); await pg.wait_for_timeout(250)
                a = await pg.evaluate("() => { const a = (window.__peli.m.acts || []).slice(-1)[0]; return a ? { e: a.e, a: a.a, k: a.k, od: a.od } : null; }")
                ok = q.startswith("Qui l'ha recuperat?") and ops and set(ops) <= set(altre) and a and a["a"] == "PER" and a["k"] == "MP" and a["od"] == tria; mal += 0 if ok else 1
                print("%s %-7s perd un de l'Equip %s · «%s» · opcions %s · desat %s" % ("✓" if ok else "✗", nom, qui, q[:40], ops, a))
            if errs: mal += 1; print("   errors:", errs)
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
