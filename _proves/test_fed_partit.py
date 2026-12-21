# La plantilla de la federació arriba tard, amb un partit en joc (auditoria P2·16C): no es toca res del partit ni s'obre cap finestra
# al damunt (un jugador que la federació dona de baixa continua al seu lloc i el seu gol hi és); quan el partit s'acaba, s'aplica i
# l'inici ensenya el resum de canvis. Tornar-ho a demanar durant el partit no fa cap crida nova.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, time
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright
URL = "https://resultadosbalonmano.isquad.es/clasificacion.php?seleccion=0&id=9990001&id_ambito=0&id_territorial=17&id_superficie=1&iframe=0&id_categoria=9077&id_competicion=999806"
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
R = [{"d": 1, "n": "Pere Porta", "gk": True}, {"d": 7, "n": "Jan Garcia"}, {"d": 9, "n": "Pol Puig"}, {"d": 10, "n": "Marc Roca"}, {"d": 11, "n": "Biel Soler"}]
GOL = {"i": 1, "t": 300, "p": 1, "e": "N", "d": 7, "a": "G", "k": None, "z": "9C", "g": 5, "s": None, "gk": 1, "rgk": None, "lv": "com"}
P01 = {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "__AVUI__", "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": None,
       "rivals": [], "acts": [GOL], "seq": 1, "squad": [1, 7, 9, 10, 11], "comp": "Lliga", "jor": "", "upd": 1, "det": "com"}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "compUrl": URL,
       "ownId": "51234", "own": "UE SARRIÀ", "fedSyncAt": "", "leagueAt": int(time.time() * 1000), "diagQ": 0,
       "index": {"P01": {"rival": "CH Rival", "n": 1, "upd": 1, "date": "__AVUI__", "done": False, "tr": 0}}}
EQUIP = {"ok": True, "players": [{"n": "Pere Porta"}, {"n": "Jan Garcia", "b": "13/12/2026"}, {"n": "Pol Puig"}, {"n": "Marc Roca"}, {"n": "Biel Soler"}, {"n": "Nil Nou"}],
         "staff": [], "kits": [], "matches": []}
INIT = ("window.__hpTest = true; const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + js(APP) + "); " +
        "localStorage.setItem('peli-directe:m:P01', " + js(P01) + "); }")
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
MODAL = "() => { const o = document.getElementById('ov'); return o.hidden ? null : ((o.querySelector('h2') || {}).textContent || '?'); }"
DORSALS = "() => window.__peli.app.roster.map(p => p.d)"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}); crides = []
        async def rt(r):
            q = parse_qs(urlparse(r.request.url).query); a = (q.get("a") or [""])[0]; crides.append(a)
            body = EQUIP if a == "equip" else ({"ok": True, "ps": [[21, "Nil Nou"]], "pendents": 0} if a == "darrera" else {"ok": False, "error": "prova"})
            await r.fulfill(status=200, content_type="application/json", body=json.dumps(body))
        await ctx.route("https://script.google.com/**", rt)
        await ctx.route("https://fonts.googleapis.com/**", lambda r: r.abort())
        await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(800)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
        ok(await pg.evaluate("() => window.__peli.liveMatch()") and await pg.evaluate("() => !!document.querySelector(\"#qui [data-act='player'][data-v='7']\")"),
           "partit en joc (P01, 10:00, gol del 7) i el 7 a la graella")
        # arriba la plantilla de la federació: el 7, de baixa; un jugador nou amb el 21
        await pg.evaluate("() => { window.__peli.setLeagueApi('https://script.google.com/macros/s/PROVA/exec'); window.__peli.fedSync(true); }"); await pg.wait_for_timeout(900)
        n1 = len(crides)
        ok(n1 >= 2 and "equip" in crides, "la plantilla s'ha demanat (%s)" % ", ".join(crides))
        ok(await pg.evaluate(DORSALS) == [1, 7, 9, 10, 11], "durant el partit la plantilla no canvia: %s" % await pg.evaluate(DORSALS))
        ok(await pg.evaluate("() => !!document.querySelector(\"#qui [data-act='player'][data-v='7']\")"), "el 7 continua a la graella")
        ok(await pg.evaluate(MODAL) is None, "cap finestra al damunt del partit (%s)" % await pg.evaluate(MODAL))
        ok(await pg.evaluate("() => !!window.__peli.lg.fedPend && !window.__peli.app.fedSyncAt"), "la plantilla queda esperant el final del partit")
        # tornar-ho a demanar durant el partit: l'avís, sense cap crida
        await pg.evaluate("() => window.__peli.fedSync(false)"); await pg.wait_for_timeout(400)
        tst = await pg.evaluate("() => document.getElementById('toast').textContent")
        ok(len(crides) == n1 and "quan acabi el partit" in tst, "tornar-ho a demanar: «%s» i cap crida nova (%d)" % (tst, len(crides) - n1))
        # també al descans: res
        await pg.evaluate(TAP, "[data-act='endpart']"); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate("() => window.__peli.m.part") == 2 and await pg.evaluate(DORSALS) == [1, 7, 9, 10, 11] and await pg.evaluate(MODAL) is None,
           "al descans, tampoc: plantilla igual i cap finestra")
        # fi del partit: s'aplica; la finestra de final es queda, i el resum de la federació surt a l'inici
        await pg.evaluate(TAP, "[data-act='endpart']"); await pg.wait_for_timeout(700)
        fi = await pg.evaluate(MODAL)
        ok(await pg.evaluate("() => !window.__peli.liveMatch()") and fi and "federació" not in fi.lower(), "partit acabat; surt la finestra del final (%s)" % fi)
        ok(await pg.evaluate(DORSALS) == [1, 9, 10, 11, 21] and await pg.evaluate("() => !!window.__peli.app.fedSyncAt && !window.__peli.lg.fedPend"),
           "ara sí: el 7 de baixa i el 21 nou (%s)" % await pg.evaluate(DORSALS))
        mm = await pg.evaluate("() => window.__peli.matchOf('P01')")
        ok(mm["acts"][0]["d"] == 7 and (mm.get("noms") or {}).get("7") == "Jan Garcia", "el gol del 7 es manté al partit, amb el seu nom (%s)" % (mm.get("noms") or {}).get("7"))
        # en tancar la finestra del final (o, si no, a l'inici), el resum de la federació
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"); await pg.wait_for_timeout(400)
        if await pg.evaluate(MODAL) is None: await pg.evaluate(TAP, "[data-act='home']"); await pg.wait_for_timeout(600)
        txt = await pg.evaluate("() => document.getElementById('ov').hidden ? '' : document.getElementById('ov').innerText")
        ok("federació" in txt.lower() and ("baixa" in txt.lower() or "nou" in txt.lower()), "després del final, el resum de la federació (%s)" % txt[:90].replace("\n", " · "))
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
