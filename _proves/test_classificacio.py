# La classificació (auditoria P2·16C): diu de quin dia i hora són les dades de la federació; i si la federació no respon, ho avisa a
# sobre de la taula (que continua amb les últimes dades), en lloc de mostrar-les com si fossin d'avui.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
URL = "https://resultadosbalonmano.isquad.es/clasificacion.php?seleccion=0&id=1038558&id_ambito=0&id_territorial=17&id_superficie=1&iframe=0&id_categoria=3077&id_competicion=211806"
STT = [[1, "UE SARRIÀ", 18, 9, 9, 0, 0, 280, 190], [2, "CH RIVAL", 14, 9, 7, 0, 2, 260, 230], [3, "CH TERCER", 10, 9, 5, 0, 4, 240, 238]]
def APP(at_js):
    a = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": [{"d": 1, "n": "Porter", "gk": True}], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1, "lang": "ca",
         "compUrl": URL, "calComp": "Lliga Catalana Infantil", "standings": STT, "standJ": 9, "own": "UE SARRIÀ", "fedSyncAt": "2026-12-12", "leagueAt": "__AT__"}
    return json.dumps(json.dumps(a)).replace('\\"__AT__\\"', '" + (' + at_js + ') + "')
def INIT(at_js): return "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + APP(at_js) + "); }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
NOTES = "() => [...document.querySelectorAll('#ov .note')].map(x => [x.textContent, x.classList.contains('warnline')])"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for cas, at, esp in (("dades d'abans d'ahir, i la federació no respon", "new Date(2026, 11, 12, 20, 5).getTime()", "dades del 12/12 20:05"),
                             ("dades de fa una hora", "Date.now() - 3600e3", None)):
            print(cas + ":")
            ctx = await b.new_context(viewport={"width": 1280, "height": 860}); crides = []
            async def rt(r):
                crides.append(1); await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": False, "bloquejada": True, "error": "La federació no respon."}))
            await ctx.route("https://script.google.com/**", rt); await ctx.route("https://fonts.googleapis.com/**", lambda r: r.abort())
            await ctx.add_init_script(INIT(at))
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE)
            await pg.evaluate("() => window.__peli.setLeagueApi('https://script.google.com/macros/s/PROVA/exec')")
            await pg.evaluate("() => { const x = document.querySelector(\"#home [data-act='standings']\"); if (x) x.click(); }"); await pg.wait_for_timeout(1200)
            ns = await pg.evaluate(NOTES); files = await pg.evaluate("() => document.querySelectorAll('#ov table.stt tr').length")
            cap = ns[0][0] if ns else ""
            if esp:
                ok(esp in cap, "a dalt: «%s»" % cap)
                av = [t for t, w in ns if w]
                ok(len(av) == 1 and av[0] == "La federació no respon ara mateix: es fan servir les dades del 12/12." and files == 4,
                   "avís: %s · la taula continua amb %d equips" % (av or "cap", files - 1))
            else:
                hora = await pg.evaluate("() => { const d = new Date(Date.now() - 3600e3); return 'dades del ' + d.getDate() + '/' + (d.getMonth() + 1) + ' ' + (d.getHours() < 10 ? '0' : '') + d.getHours(); }")
                ok(hora in cap and not crides and not [t for t, w in ns if w], "a dalt: «%s», sense consultar la federació ni cap avís" % cap)
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
