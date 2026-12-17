# En acabar el partit (auditoria P1·12D): primer «Desa la còpia» i «Obre l'informe»; la valoració, a sota i opcional. «Ara no» tanca
# sense haver de valorar, i en tornar a obrir l'app la pantalla no torna a sortir. La valoració només surt si s'ha dit que sí als
# informes d'ús (si encara no s'ha triat o s'ha dit que no, no s'enviaria).
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, t, p, e, d, a): return {"i": i, "t": t, "p": p, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
P09 = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "2026-12-13", "durada": 30, "part": 2, "clock": {"acc": 1800, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": [A(1, 60, 1, "N", 7, "G"), A(2, 400, 1, "R", 4, "G"), A(3, 1000, 2, "N", 9, "G")], "seq": 3, "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1}
def APP(**x):
    # un entrenador que va dir «Sí» als informes (des del 17/12/2026, sense cap tria no s'envia res ni surt la valoració)
    a = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P09", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "diagErr": True, "diagUse": True,
         "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
         "index": {"P09": {"rival": "CH Avui", "n": 3, "upd": 1, "sc": [2, 1], "date": "2026-12-13", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
    a.update(x); return a
def INIT(app): return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
                       "localStorage.setItem('peli-directe:m:P09', " + json.dumps(json.dumps(P09)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
OV = "() => { const o = document.getElementById('ov'); return o && !o.hidden ? { h2: (o.querySelector('h2') || {}).textContent || '', acts: [...o.querySelectorAll('[data-act]')].map(x => x.dataset.act), txt: o.textContent } : null; }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        async def obre(app):
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT(app))
            await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
            await pg.evaluate("() => { const e = document.querySelector(\"[data-act='endpart']\"); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(500)
            return b, pg, errs
        print("A) Qui envia informes d'ús:")
        b, pg, errs = await obre(APP())
        o = await pg.evaluate(OV) or {"h2": "", "acts": [], "txt": ""}
        ix = lambda a: o["acts"].index(a) if a in o["acts"] else 999
        arano = next((i for i, a in enumerate(o["acts"]) if a == "close" and i > ix("endreport")), 999)   # «Ara no» (la creu de dalt també és «close»)
        ok(o["h2"] == "Partit acabat", "en acabar surt «%s»" % o["h2"])
        ok(ix("bkexport") < ix("endreport") < arano < ix("rate") < 999, "primer «Desa la còpia», després «Obre l'informe» i «Ara no», i la valoració a sota (%s)" % [a for a in o["acts"] if a in ("bkexport", "bkshare", "endreport", "export", "close", "rate")])
        ok("Opcional, d'un sol toc." in o["txt"], "la valoració diu que és opcional")
        await pg.evaluate("() => { const r = [...document.querySelectorAll(\"#ov .row [data-act='close']\")].pop(); if (r) r.click(); }"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate(OV) is None, "«Ara no» tanca la pantalla sense haver de valorar")
        await pg.reload(); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
        o2 = await pg.evaluate(OV)
        ok(not (o2 and "bkexport" in o2["acts"]), "en tornar a obrir l'app, la pantalla final no torna a sortir")
        # la valoració, quan es vol, va d'un sol toc i després surt la pregunta de millora
        await pg.evaluate(CLOSE); await pg.evaluate("() => { const e = document.querySelector(\"[data-act='endpart']\"); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        if not (await pg.evaluate(OV) or {}).get("acts"):   # el partit ja és acabat: la pantalla s'obre des del menú de còpies
            await pg.evaluate("() => window.__peli.m && (window.__peli.m.done = false)")
            await pg.evaluate("() => { const e = document.querySelector(\"[data-act='endpart']\"); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const r = document.querySelector(\"#ov [data-act='rate'][data-v='Bé']\"); if (r) r.click(); }"); await pg.wait_for_timeout(300)
        o3 = await pg.evaluate(OV) or {"acts": []}
        ok(await pg.evaluate("() => (window.__peli.app.rated || {}).P09") == "Bé" and "mqa" in o3["acts"], "valorar és un sol toc, i després surt la pregunta de millora")
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        for nom, app in (("B) Encara no ha triat si envia informes:", APP(diagQ=1)), ("C) No envia informes d'ús:", APP(diagUse=False))):
            print(nom)
            b, pg, errs = await obre(app)
            o = await pg.evaluate(OV) or {"acts": [], "txt": ""}
            ok("bkexport" in o["acts"] and "endreport" in o["acts"] and "rate" not in o["acts"] and "Opcional" not in o["txt"], "la pantalla final surt, sense la valoració (%s)" % [a for a in o["acts"] if a in ("bkexport", "endreport", "close", "rate")])
            ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
