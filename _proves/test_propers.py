# Partit nou omplert sol amb el proper partit de les designacions (competició triada una vegada): rival, dia, hora, casa o fora i competició
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
JF = "LLIGA CATALANA JUVENIL FEMENINA - FASE UNICA Grup Únic"; AL = "LLIGA CATALANA ALEVÍ MIXTA - NIVELL 1 - PRIMERA FASE Grup B"
PROP = {"ok": True, "partits": [
  {"comp": AL, "local": "MUBAK - BM LAROCA", "visit": "UE SARRIA BLAU", "casa": False, "rival": "MUBAK - BM LAROCA", "data": "2099-11-29", "hora": "11:30", "pista": "Pavelló de La Roca", "adreca": "", "arb": ["A"]},
  {"comp": JF, "local": "OAR GRACIA SABADELL", "visit": "UNIO ESPORTIVA SARRIA", "casa": False, "rival": "OAR GRACIA SABADELL", "data": "2099-11-29", "hora": "12:45", "pista": "PABELLON MUNICIPAL OAR GRACIA SABADELL", "adreca": "", "arb": ["B", "C"]},
  {"comp": JF, "local": "UNIO ESPORTIVA SARRIA", "visit": "HANDBOL SANT JOAN DESPI A", "casa": True, "rival": "HANDBOL SANT JOAN DESPI A", "data": "2099-12-05", "hora": "12:00", "pista": "PAVELLO U.E. SARRIà", "adreca": "", "arb": ["D"]}]}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": [{"d": 1, "n": "Porter", "gk": True}, {"d": 3, "n": "Jugador 3", "gk": False}, {"d": 5, "n": "Jugador 5", "gk": False}], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1}
OBRE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='partits']\").click(); setTimeout(() => document.querySelector(\"[data-act='pnew']\").click(), 150); }"
CAMPS = "() => ['nriv', 'ndate', 'nhora', 'nlloc', 'ncomp'].map(i => (document.getElementById(i) || {}).value)"
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, t):
            nonlocal mal; mal += 0 if c else 1; print("%s %s" % ("✓" if c else "✗", t))
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 800}); crides = []
        async def rt(r):
            crides.append(r.request.url); await r.fulfill(status=200, content_type="application/json", body=json.dumps(PROP if "a=propers" in r.request.url else {"ok": False}))
        await ctx.route("https://script.google.com/**", rt)
        await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(700)
        await pg.evaluate("() => window.__peli.setLeagueApi('https://script.google.com/macros/s/PROVA/exec')")
        await pg.evaluate(OBRE); await pg.wait_for_timeout(900)
        ops = await pg.evaluate("() => [...document.querySelectorAll('#npcomp option')].map(o => o.value)")
        ok(ops[1:] == [AL, JF] and await pg.evaluate("() => document.getElementById('nriv').value") == "", "1. la llista de competicions de la UE Sarrià: %s · el rival encara buit" % ops[1:])
        await pg.evaluate("(v) => { const s = document.getElementById('npcomp'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", JF); await pg.wait_for_timeout(300)
        c1 = await pg.evaluate(CAMPS); pc = await pg.evaluate("() => window.__peli.app.propComp")
        ok(c1 == ["OAR GRACIA SABADELL", "2099-11-29", "12:45", "Fora", JF] and pc == JF, "2. en triar el juvenil femení s'omple sol: %s · competició recordada: %s" % (c1, pc == JF))
        await pg.evaluate("() => { const x = document.querySelector(\"#ov [data-act='mback'], #ov [data-act='close']\"); if (x) x.click(); }"); await pg.wait_for_timeout(300)
        await pg.evaluate(OBRE); await pg.wait_for_timeout(900)
        c2 = await pg.evaluate(CAMPS)
        ok(c2 == c1, "3. en tornar-lo a obrir, s'omple sense triar res: %s" % c2)
        await pg.evaluate("() => { const t = document.querySelector(\"#ov [data-act='sqall']\"); if (t) t.click(); }"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => document.querySelector(\"#ov [data-act='nstart']\").click()"); await pg.wait_for_timeout(600)
        tst = await pg.evaluate("() => [...document.querySelectorAll('.toast, #toast')].map(x => x.textContent.trim()).join(' | ')")
        m = await pg.evaluate("() => { const m = window.__peli.m; return m ? [m.rival, m.date, m.hora, m.lloc, m.comp] : null; }")
        ok(m == ["OAR GRACIA SABADELL", "2099-11-29", "12:45", "Fora", JF], "4. el partit es crea amb aquestes dades: %s%s" % (m, "" if m else " · avís: " + tst))
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
