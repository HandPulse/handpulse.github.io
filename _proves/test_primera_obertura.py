# Primera obertura (auditoria P1·14A): l'app pregunta si es volen enviar informes d'errors i d'ús abans d'enviar res. Mentre no es tria,
# no es guarda ni s'envia cap informe; «No» els desactiva tots dos i «Sí», tots dos. Qui ja feia servir l'app i havia triat no veu la
# pregunta; qui la feia servir sense haver triat mai la veu un sol cop i, fins que respon, no s'envia res (decisió 4 del 17/12/2026).
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
VELL = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": None, "roster": [{"d": 7, "n": "Pol", "gk": False}], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1, "lang": "ca"}
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
CUA = "() => { window.__peli.report('error', 'prova', 'Error de prova ' + Math.random()); window.__peli.report('ús', 'prova', 'Ús de prova'); return window.__peli.rqLoad().length; }"
ESTAT = "() => [window.__peli.app.diagQ || 0, window.__peli.app.diagErr, window.__peli.app.diagUse]"
def T(sel): return "() => { const e = document.querySelector(\"" + sel + "\"); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        async def obre(init):
            b = await p.chromium.launch(); ctx = await b.new_context(**p.devices["Pixel 7"]); await ctx.add_init_script(init)
            await ctx.route("https://**/*", lambda r: r.abort())   # cap informe surt de la prova
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700)
            return b, pg, errs
        # A) instal·lació nova: la pregunta, i res guardat ni enviat fins que es tria; després, «No» des de l'inici
        print("A) Instal·lació nova, «No»:")
        b, pg, errs = await obre("window.__hpTest = true;")
        ok(await pg.evaluate(ESTAT) == [1, None, None], "en obrir-la per primer cop, encara no s'ha triat (%s)" % await pg.evaluate(ESTAT))
        await pg.evaluate(T("#ov [data-act='gend']")); await pg.wait_for_timeout(300)   # salta la guia: la benvinguda
        q = await pg.evaluate("() => { const d = document.querySelector('#ov .diagq'); return d ? [d.textContent, !!d.querySelector(\"[data-act='diagyes']\"), !!d.querySelector(\"[data-act='diagno']\")] : null; }")
        ok(bool(q) and "Vols enviar-los?" in q[0] and q[1] and q[2], "la benvinguda pregunta si es volen enviar els informes, amb «Sí» i «No»")
        ok(await pg.evaluate(CUA) == 0, "mentre no es tria, no es guarda cap informe per enviar")
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(250)
        await pg.evaluate(T("[data-act='home']")); await pg.wait_for_timeout(250)
        bar = await pg.evaluate("() => { const d = document.querySelector('#home .diagbar'); return d ? d.textContent : ''; }")
        nota = await pg.evaluate("() => (document.querySelector(\"#home [data-act='privacitat'] .note\") || {}).textContent || ''")
        ok("Vols enviar informes" in bar and nota == "encara no has triat", "sense triar, l'inici ho torna a preguntar i ho diu a «Privacitat» («%s»)" % nota)
        await pg.evaluate(T("#home [data-act='privacitat']")); await pg.wait_for_timeout(300)
        ok(await pg.evaluate("() => document.getElementById('ov').textContent.includes('mentre no triïs, no s\\'envia res')"), "la pantalla de privacitat diu que mentre no es tria no s'envia res")
        await pg.evaluate(CLOSE); await pg.evaluate(T("#ov [data-act='privback']")); await pg.wait_for_timeout(250)
        await pg.evaluate(T("#home .diagbar [data-act='diagno']")); await pg.wait_for_timeout(300)
        st = await pg.evaluate(ESTAT); nota = await pg.evaluate("() => (document.querySelector(\"#home [data-act='privacitat'] .note\") || {}).textContent || ''")
        ok(st == [0, False, False] and not await pg.evaluate("() => !!document.querySelector('#home .diagbar')") and nota == "no s'envia res", "«No»: tots dos desactivats, la pregunta ja no surt i l'inici diu «%s»" % nota)
        ok(await pg.evaluate(CUA) == 0, "amb «No», no es guarda cap informe")
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        # B) instal·lació nova, «Sí» a la benvinguda
        print("B) Instal·lació nova, «Sí»:")
        b, pg, errs = await obre("window.__hpTest = true;")
        await pg.evaluate(T("#ov [data-act='gend']")); await pg.wait_for_timeout(300)
        await pg.evaluate(T("#ov .diagq [data-act='diagyes']")); await pg.wait_for_timeout(300)
        st = await pg.evaluate(ESTAT); txt = await pg.evaluate("() => document.getElementById('ov').textContent")
        ok(st == [0, True, True] and "l'app envia sola informes" in txt and not await pg.evaluate("() => !!document.querySelector('#ov .diagq')"), "«Sí»: tots dos activats i la benvinguda ja no pregunta (%s)" % st)
        ok(await pg.evaluate(CUA) == 2, "amb «Sí», els informes es guarden per enviar")
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        # C) qui ja feia servir l'app sense haver triat mai: la pregunta un sol cop i, fins que respon, res guardat ni enviat
        print("C) Qui ja la feia servir sense haver triat:")
        b, pg, errs = await obre("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(VELL)) + "); }")
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => !!document.querySelector('#home .diagbar')") and await pg.evaluate(ESTAT) == [1, None, None], "veu la pregunta a l'inici")
        ok(await pg.evaluate(CUA) == 0, "fins que no respon, no es guarda ni s'envia cap informe")
        await pg.evaluate(T("#home .diagbar [data-act='diagyes']")); await pg.wait_for_timeout(300)
        ok(await pg.evaluate(ESTAT) == [0, True, True] and await pg.evaluate(CUA) == 2 and not await pg.evaluate("() => !!document.querySelector('.diagbar, .diagq')"),
           "en respondre «Sí», els informes funcionen i la pregunta ja no surt")
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        # D) qui ja feia servir l'app i havia triat: cap pregunta, i tot com abans
        print("D) Qui ja la feia servir i havia triat:")
        b, pg, errs = await obre("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(dict(VELL, diagErr=True, diagUse=True))) + "); }")
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        ok(not await pg.evaluate("() => !!document.querySelector('.diagbar, .diagq')") and await pg.evaluate(ESTAT) == [0, True, True], "no veu cap pregunta")
        ok(await pg.evaluate(CUA) == 2, "els informes funcionen com fins ara")
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
