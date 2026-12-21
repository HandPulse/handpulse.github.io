# L'app oberta en dues finestres alhora (auditoria P0·02): quan l'altra finestra hi desa, aquesta s'atura i ho diu, no sobreescriu res
# (ni des del codi ni amb els botons), i «Torna a carregar» hi torna amb les dades bones; si després desa ella, s'atura l'altra.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, t, e, d, a): return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
P09 = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "2026-12-12", "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": [A(1, 60, "N", 7, "G"), A(2, 120, "R", 4, "G"), A(3, 200, "N", 9, "G")], "seq": 3, "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P09", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
       "index": {"P09": {"rival": "CH Avui", "n": 3, "upd": 1, "sc": [2, 1], "date": "2026-12-12", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
# les dades es posen un sol cop (la segona finestra i les recàrregues ja troben les que hi hagi)
INIT = ("window.__hpTest = true; if (!localStorage.getItem('hp-prova-ini')) { localStorage.setItem('hp-prova-ini', '1'); " +
        "localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); localStorage.setItem('peli-directe:m:P09', " + json.dumps(json.dumps(P09)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
ALTRA = "() => { const o = document.getElementById('ov'); return !!o && !o.hidden && !!o.querySelector(\"[data-act='altrareload']\") && o.textContent.includes(\"Aquesta finestra s'ha aturat\"); }"
DESA = "(r) => { window.__peli.m.rival = r; window.__peli.saveMatch(); }"
RIVAL = "() => JSON.parse(localStorage.getItem('peli-directe:m:P09') || '{}').rival"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT)
        errs = []
        async def obre():
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
            return pg
        fa = await obre()
        await fa.evaluate(DESA, "CH Primer"); await fa.wait_for_timeout(250)
        ok(not await fa.evaluate(ALTRA) and await fa.evaluate(RIVAL) == "CH Primer", "una sola finestra: desa i treballa com sempre")
        fb = await obre()
        ok(await fb.evaluate("() => window.__peli.m && window.__peli.m.rival") == "CH Primer", "la segona finestra obre les dades de la primera")
        await fb.evaluate(DESA, "CH Segon"); await fa.wait_for_timeout(400)
        ok(await fa.evaluate(ALTRA), "quan la segona hi desa, la primera s'atura i ho diu")
        ok(not await fb.evaluate(ALTRA), "la segona continua treballant")
        # la finestra aturada no desa res: ni des del codi ni amb els botons (només hi ha «Torna a carregar»)
        await fa.evaluate(DESA, "CH Tercer"); await fa.wait_for_timeout(250)
        await fa.evaluate("() => { const h = document.querySelector(\"[data-act='home']\"); if (h) h.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await fa.wait_for_timeout(250)
        await fa.keyboard.press("Escape"); await fa.wait_for_timeout(200)
        ok(await fa.evaluate(RIVAL) == "CH Segon" and await fa.evaluate(ALTRA), "la primera, aturada, no sobreescriu el que ha desat la segona (desat: «%s»)" % await fa.evaluate(RIVAL))
        # «Torna a carregar»: les dades bones, i torna a treballar
        await fa.evaluate("() => { const r = document.querySelector(\"#ov [data-act='altrareload']\"); if (r) r.click(); else location.reload(); }"); await fa.wait_for_timeout(300)
        await fa.wait_for_load_state("load"); await fa.add_style_tag(content=CSS); await fa.wait_for_timeout(700); await fa.evaluate(CLOSE); await fa.wait_for_timeout(150)
        ok(not await fa.evaluate(ALTRA) and await fa.evaluate("() => window.__peli.m && window.__peli.m.rival") == "CH Segon", "«Torna a carregar»: la primera torna amb les dades de la segona")
        await fa.evaluate(DESA, "CH Quart"); await fb.wait_for_timeout(400)
        ok(await fb.evaluate(ALTRA) and await fa.evaluate(RIVAL) == "CH Quart", "si després desa la primera, s'atura la segona")
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
