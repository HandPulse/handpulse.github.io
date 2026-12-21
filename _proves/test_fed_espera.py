# La federació no respon i l'script de Google està en mode d'espera («bloquejada»): l'app ho diu a l'instant, amb el dia de les últimes
# dades que fa servir, i durant 30 minuts no hi torna a preguntar (ni la classificació ni la plantilla); passat aquest temps, ho torna a provar.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, time
from playwright.async_api import async_playwright
URL = "https://resultadosbalonmano.isquad.es/clasificacion.php?seleccion=0&id=9990001&id_ambito=0&id_territorial=17&id_superficie=1&iframe=0&id_categoria=9077&id_competicion=999806"
L11 = int(time.mktime((2026, 12, 11, 20, 0, 0, 0, 0, -1)) * 1000)   # l'última classificació, de l'11/12 al vespre
def APP(lang, sync="2026-12-12", at=L11):
    return {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": [{"d": 1, "n": "Porter", "gk": True}], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1,
            "compUrl": URL, "lang": lang, "ownId": "51234", "own": "UE SARRIÀ", "fedSyncAt": sync, "leagueAt": at}
ESP = {"ca": ("La federació no respon ara mateix: es fan servir les dades del 12/12.", "La federació no respon ara mateix. Ho tornarem a provar més tard."),
       "es": ("La federación no responde ahora mismo: se usan los datos del 12/12.", None)}
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        for lang, app, esp, mes in (("ca", APP("ca"), ESP["ca"][0], True), ("es", APP("es"), ESP["es"][0], False), ("ca", APP("ca", "", 0), ESP["ca"][1], False)):
            print("%s%s:" % (lang, "" if app["fedSyncAt"] else ", sense dades d'abans"))
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 800}); crides = []
            async def rt(r):
                crides.append(r.request.url)
                await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": False, "bloquejada": True, "des": "2026-12-14 07:12", "error": "La federació no respon (mode d'espera)."}))
            await ctx.route("https://script.google.com/**", rt)
            await ctx.route("https://fonts.googleapis.com/**", lambda r: r.abort())
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(800); await pg.evaluate(CLOSE)
            await pg.evaluate("() => { window.__peli.setLeagueApi('https://script.google.com/macros/s/PROVA/exec'); window.__peli.leagueFetch(true, false); }"); await pg.wait_for_timeout(1200)
            n1 = len(crides); err = await pg.evaluate("() => window.__peli.lg.err || ''")
            vist = await pg.evaluate("(e) => document.body.innerText.includes(e)", esp)
            ok(n1 >= 1 and err == esp and vist, "primer intent: l'app diu «%s» (%d crides)" % (err, n1))
            # tot seguit, cap crida més: la classificació i la plantilla responen a l'instant amb el mateix missatge
            await pg.evaluate("() => { const t = document.getElementById('toast'); if (t) { t.textContent = ''; t.hidden = true; } window.__peli.leagueFetch(true, false); }"); await pg.wait_for_timeout(300)
            vist2 = await pg.evaluate("(e) => document.body.innerText.includes(e)", esp)
            await pg.evaluate("() => window.__peli.fedSync(false)"); await pg.wait_for_timeout(300)
            ok(len(crides) == n1 and vist2 and await pg.evaluate("() => window.__peli.fedIsDown()"), "tot seguit: el mateix avís a l'instant, sense tornar a preguntar (%d crides noves)" % (len(crides) - n1))
            if mes:   # passats 30 minuts, ho torna a provar
                await pg.evaluate("() => { const n0 = Date.now.bind(Date); Date.now = () => n0() + 31 * 60000; window.__peli.leagueFetch(true, true); }"); await pg.wait_for_timeout(600)
                ok(len(crides) > n1, "passats 30 minuts, ho torna a provar (%d crides noves)" % (len(crides) - n1))
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
