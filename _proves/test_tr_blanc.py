# Petos blancs: el blanc es pot triar per a un equip d'entrenament, i el número del peto es veu (fosc)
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
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1024, "height": 768}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(700)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=close]'); if (c) c.click(); }")
        await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
        await pg.evaluate(T, '[data-act="sqall"]'); await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(400)
        cols = await pg.evaluate("() => [...document.querySelectorAll('#ov [data-act]')].filter(x => /col/i.test(x.getAttribute('data-act'))).map(x => x.getAttribute('data-act') + '=' + x.getAttribute('data-v') + ':' + (x.getAttribute('title') || x.textContent.trim()).slice(0, 8))")
        bl = await pg.evaluate("() => { const x = [...document.querySelectorAll('#ov [data-act]')].find(e => /col/i.test(e.getAttribute('data-act')) && /Blanc/.test((e.getAttribute('title') || '') + e.textContent + (e.getAttribute('aria-label') || ''))); if (x) { x.click(); return true; } return false; }"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=trok]') || document.querySelector('#ov [data-act=close]'); if (c) c.click(); }"); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => { const btn = [...document.querySelectorAll('#qui [data-act=player]')].find(x => x.getAttribute('data-v') === '2'); if (!btn) return null; const sh = btn.querySelector('svg.shirt path'), n = btn.querySelector('.n.sh'); return { peto: sh && sh.getAttribute('fill'), numero: n && getComputedStyle(n).color }; }")
        ok = bl and r and (r["peto"] or "").upper() == "#F4F4F2" and r["numero"] not in ("rgb(255, 255, 255)",) and not errs
        print("%s petos blancs · opcions de color: %s · blanc triat: %s · %s · errors: %s" % ("✓" if ok else "✗", cols[:6], bl, r, errs or "cap"))
        await b.close(); print("RESUM: %s" % ("tot correcte" if ok else "problemes"))
asyncio.run(main())
