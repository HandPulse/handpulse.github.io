# Partit nou (auditoria P1·12B): «Comença el partit» sempre a la vista (també al mòbil), amb el recompte de convocats; a dalt el que cal
# (rival, data, minuts, convocats, porter i nivell) i la resta plegada a «Més opcions». Amb un nivell que no és Complet, l'avís surt sota
# el selector i el partit comença d'un sol toc (abans calia «Comença igualment»). Amb un partit del calendari, les seves dades no surten.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
UA_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.7 Mobile/15E148 Safari/604.1"
APARELLS = [("iPhone", {"viewport": {"width": 390, "height": 664}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True, "user_agent": UA_IPHONE}),
            ("Galaxy S23", {"viewport": {"width": 360, "height": 700}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}),
            ("iPad vertical", {"viewport": {"width": 768, "height": 950}, "device_scale_factor": 2, "is_mobile": True, "has_touch": True}),
            ("Ordinador", {"viewport": {"width": 1440, "height": 790}})]
R = [{"d": 1, "n": "Porter U", "gk": True}, {"d": 12, "n": "Porter D", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 17)]
def APP(**x):
    a = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "index": {}, "det": "com"}
    a.update(x); return a
FIX = [{"j": 9, "d": "2027-06-20", "h": "10:00", "riv": "CH Calendari", "casa": True}]
def INIT(app): return "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
T = "(s) => { const e = document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
VIST = "(s) => { const b = document.querySelector(s); if (!b) return false; const r = b.getBoundingClientRect(); if (!r.width || r.bottom > innerHeight + 0.5 || r.top < 0) return false; const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!t && (t === b || b.contains(t)); }"
async def obre(b, dev, app, errs):
    ctx = await b.new_context(**dev); await ctx.add_init_script(INIT(app)); await ctx.route("https://**/*", lambda r: r.abort())
    pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
    await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
    await pg.evaluate(T, '#home [data-act="partits"]'); await pg.wait_for_timeout(200); await pg.evaluate(T, '#ov [data-act="pnew"]'); await pg.wait_for_timeout(350)
    return ctx, pg
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nom, dev in APARELLS:
            print(nom + ":")
            errs = []; ctx, pg = await obre(b, dev, APP(), errs)
            ok(await pg.evaluate(VIST, "#ov [data-act='nstart']"), "«Comença el partit» a la vista sense desplaçar")
            ok(await pg.evaluate("() => { const d = document.getElementById('nmore'); return !!d && !d.open && !!d.querySelector('#nlloc') && !!d.querySelector('#nrivals') && !!d.querySelector('#nkits') && !d.contains(document.getElementById('sqgrid')) && !d.contains(document.getElementById('ngk')); }"),
               "lloc, jugadors del rival i equipacions, plegats a «Més opcions»; convocats i porter, a la vista")
            # el nivell Ràpid: l'avís, sota el selector; i el partit comença d'un sol toc
            await pg.evaluate(T, "#ov [data-act='ndet'][data-v='rap']"); await pg.wait_for_timeout(200)
            av = await pg.evaluate("() => (document.querySelector('#ndet .detwarn') || {}).textContent || ''")
            await pg.evaluate("() => { const e = document.getElementById('nriv'); e.value = 'CH Prova'; e.dispatchEvent(new Event('input', { bubbles: true })); }")
            await pg.evaluate(T, "#ov [data-act='sqall']"); await pg.wait_for_timeout(200)
            cnt = await pg.evaluate("() => (document.getElementById('nmcount') || {}).textContent || ''")
            await pg.evaluate(T, "#ov [data-act='nstart']"); await pg.wait_for_timeout(400)
            mm = await pg.evaluate("() => window.__peli.m ? [window.__peli.m.det, window.__peli.m.rival, window.__peli.m.squad.length] : null")
            ok(av == "Amb aquest nivell, l'informe tindrà menys dades." and cnt == "Convocats: 16" and mm == ["rap", "CH Prova", 16],
               "Ràpid: avís sota el selector («%s»), «%s» i el partit comença d'un sol toc (%s)" % (av[:30] + "…" if av else "cap", cnt, mm))
            ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        # un partit del calendari: les dades de la federació no surten; «Amistós» les torna a mostrar
        print("Partit del calendari:")
        errs = []; ctx, pg = await obre(b, APARELLS[0][1], APP(cal=FIX, calComp="Lliga Catalana"), errs)
        r1 = await pg.evaluate("() => [(document.getElementById('nmdet2') || {}).hidden, (document.getElementById('nrvedit') || {}).hidden, (document.getElementById('nmoren') || {}).textContent || '']")
        await pg.evaluate("() => { const s = document.getElementById('nfix'); s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(250)
        r2 = await pg.evaluate("() => [(document.getElementById('nmdet2') || {}).hidden, (document.getElementById('nrvedit') || {}).hidden, (document.getElementById('nmoren') || {}).textContent || '']")
        ok(r1 == [True, True, "staff i equipacions"] and r2[:2] == [False, False] and r2[2].startswith("lloc, hora"), "del calendari: %s · amistós: %s" % (r1, r2))
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
