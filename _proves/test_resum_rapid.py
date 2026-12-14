# El resum ràpid (auditoria P1·06): el marcador del resum és sempre el del partit, també quan una acció cau a la mateixa dècima de segon
# que el temps mort o que el rellotge aturat (abans es comptava pel temps arrodonit i en podia faltar o sobrar un gol); el parcial d'un
# temps mort compta des del temps mort anterior, encara que siguin al mateix segon.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, t, e, d, a): return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
# el rellotge s'ha aturat a 300,06 s i l'últim gol, arrodonit a dècimes, és a 300,1 s
P09 = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "2026-12-13", "durada": 30, "part": 1, "clock": {"acc": 300.06, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": [A(1, 100, "N", 7, "G"), A(2, 200, "R", 4, "G"), A(3, 300.1, "N", 9, "G")], "seq": 3, "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P09", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
       "index": {"P09": {"rival": "CH Avui", "n": 3, "upd": 1, "sc": [2, 1], "date": "2026-12-13", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
INIT = ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "localStorage.setItem('peli-directe:m:P09', " + json.dumps(json.dumps(P09)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
BRIEF = "() => { const b = document.querySelector('#ov .brief'); return b ? [(b.querySelector('.bhead b') || {}).textContent || '', (b.querySelector('.note') || {}).textContent || ''] : null; }"
CLICK = "(s) => { const e = document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
MARC = "() => { const g = e => window.__peli.m.acts.filter(a => a.a === 'G' && a.e === e).length; return g('N') + '–' + g('R'); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT)
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
        # A) des del menú, amb el rellotge aturat
        await pg.evaluate(CLICK, "#board [data-act='menu']"); await pg.wait_for_timeout(250); await pg.evaluate(CLICK, "#ov [data-act='brief']"); await pg.wait_for_timeout(400)
        r = await pg.evaluate(BRIEF) or ["", ""]; mc = await pg.evaluate(MARC)
        ok(r[0] == mc == "2–1", "resum ràpid des del menú: %s, com el marcador (%s)" % (r[0], mc))
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        # B) temps mort nostre a la mateixa dècima que l'últim gol
        await pg.evaluate(CLICK, "[data-act='tm'][data-v='N']"); await pg.wait_for_timeout(400)
        r = await pg.evaluate(BRIEF) or ["", ""]
        ok(r[0] == "2–1" and "Parcial 2–1" in r[1], "temps mort nostre: %s · %s" % (r[0], r[1]))
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        # C) gol del rival després del temps mort (encara a 300,1 s) i temps mort del rival: el parcial és des del primer temps mort
        await pg.evaluate("() => { const m = window.__peli.m; m.seq++; m.acts.push({ i: m.seq, t: 300.1, p: 1, e: 'R', d: 5, a: 'G', k: null, z: '6C', g: 5, s: null, gk: 1, rgk: 16 }); window.__peli.saveMatch(); }")
        await pg.evaluate(CLICK, "[data-act='tm'][data-v='R']"); await pg.wait_for_timeout(400)
        r = await pg.evaluate(BRIEF) or ["", ""]; mc = await pg.evaluate(MARC)
        ok(r[0] == mc == "2–2" and "Parcial 0–1" in r[1], "temps mort del rival: %s (marcador %s) · %s" % (r[0], mc, r[1]))
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
