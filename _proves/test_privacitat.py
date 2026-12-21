# «Privacitat i diagnòstics»: la pantalla diu què porta cada informe (també el nom de l'equip i la categoria, com fa l'app) i els dos
# interruptors funcionen; amb tots dos desactivats, l'inici diu «no s'envia res». En català i en castellà.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
# un entrenador que va dir «Sí» als informes (des del 17/12/2026, un perfil sense cap tria veu la pregunta i no envia res: test_excel_diag.py)
def APP(lang): return {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": None, "roster": [{"d": 7, "n": "Pol", "gk": False}], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1, "lang": lang,
                       "diagErr": True, "diagUse": True}
def INIT(lang): return "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP(lang))) + "); }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
ESPERAT = {"ca": ("el nom de l'equip i la categoria", "no s'envia res"), "es": ("el nombre del equipo y la categoría", None)}
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        for lang in ("ca", "es"):
            print(lang + ":")
            b = await p.chromium.launch(); ctx = await b.new_context(**p.devices["Pixel 7"]); await ctx.add_init_script(INIT(lang))
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500); await pg.evaluate(CLOSE)
            await pg.evaluate("() => document.querySelector(\"#home [data-act='privacitat']\").click()"); await pg.wait_for_timeout(300)
            txt = await pg.evaluate("() => document.getElementById('ov').textContent")
            ok(ESPERAT[lang][0] in txt, "la pantalla diu que cada informe porta «%s»" % ESPERAT[lang][0])
            if ESPERAT[lang][1]:
                on = await pg.evaluate("() => [...document.querySelectorAll(\"#ov [data-act='diagerr'], #ov [data-act='diaguse']\")].map(x => x.getAttribute('aria-pressed'))")
                for a in ("diagerr", "diaguse"):
                    await pg.evaluate("(a) => document.querySelector(\"#ov [data-act='\" + a + \"']\").click()", a); await pg.wait_for_timeout(200)
                off = await pg.evaluate("() => [...document.querySelectorAll(\"#ov [data-act='diagerr'], #ov [data-act='diaguse']\")].map(x => x.getAttribute('aria-pressed'))")
                st = await pg.evaluate("() => [window.__peli.app.diagErr, window.__peli.app.diagUse]")
                await pg.evaluate("() => document.querySelector(\"#ov [data-act='privback']\").click()"); await pg.wait_for_timeout(250)
                nota = await pg.evaluate("() => (document.querySelector(\"#home [data-act='privacitat'] .note\") || {}).textContent || ''")
                ok(on == ["true", "true"] and off == ["false", "false"] and st == [False, False] and nota == ESPERAT[lang][1], "els dos interruptors es desactiven i l'inici diu «%s»" % nota)
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
