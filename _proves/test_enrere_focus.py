# Pas 7 de l'auditoria conjunta (17/12/2026): el gest enrere i el focus de les finestres.
#  A) Gest enrere (3·U2): tanca la finestra oberta, després l'informe, torna un pas de l'acció a mig apuntar i, des del partit,
#     torna a l'inici; només des de l'inici, amb res obert, surt de l'app. Si es tanca tot amb els botons, no queda cap pas de més.
#  B) Focus (2·F14): en obrir una finestra el focus hi entra i té el títol per nom; amb el tabulador no en surt; el que hi ha darrere
#     queda inactiu; en tancar-la, el focus torna al botó que l'havia oberta.
# Els tocs són de debò (page.click), com els d'un dit: el navegador només fa cas de l'historial d'una pàgina que s'ha tocat.
# Amb la versió 20261217 (1) aquesta prova falla.
import asyncio, json, os, sys, datetime
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL") or (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8772/index.html")
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

AVUI = datetime.date.today().isoformat()
ROSTER = [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11, 13)]
def A(i, e, d, a): return {"i": i, "t": 30 * i, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a == "G" else None, "k": None, "g": 5 if a == "G" else None, "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
M = {"id": "P01", "uid": "uP01", "rival": "CH Rival", "date": AVUI, "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": None, "rivals": [],
     "acts": [A(1, "N", 7, "G"), A(2, "R", 4, "G")], "seq": 2, "squad": [r["d"] for r in ROSTER], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 5, "fv": 2}
APP = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagErr": False, "diagUse": False,
       "index": {"P01": {"rival": "CH Rival", "n": 2, "upd": 5, "date": AVUI, "comp": "Lliga", "jor": "", "lloc": "Casa", "tr": 0, "sc": [1, 1], "done": False}}}
def init(app, ms):
    # la prova passa abans per about:blank (la pàgina d'abans de l'app): allà no s'hi pot desar res
    return ("if (location.protocol.indexOf('http') === 0) { window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app)) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "} }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
EST = """() => { const P = window.__peli; return { app: location.href.indexOf('index.html') >= 0, ov: document.getElementById('ov').hidden ? '' : (document.getElementById('ov')._m || '?'),
  rep: !!(P && P.rep && P.rep.open), pend: P && P.pending ? [P.pending.d == null ? null : P.pending.d, P.pending.a || null] : null,
  home: !document.getElementById('home').hidden }; }"""
DINS = "() => { const ov = document.getElementById('ov'), a = document.activeElement; return !ov.hidden && !!a && ov.contains(a); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(app, ms, dev):
            ctx = await b.new_context(**dev); await ctx.add_init_script(init(app, ms)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto("about:blank"); await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900)
            return ctx, pg
        async def enrere(pg):
            try: await pg.go_back(timeout=3000)
            except Exception: pass
            await pg.wait_for_timeout(350)
            try: return await pg.evaluate(EST)
            except Exception: return {"app": False}
        MOB = {"viewport": {"width": 412, "height": 830}, "device_scale_factor": 2.6, "is_mobile": True, "has_touch": True}

        print("A) El gest enrere, al mòbil:")
        ctx, pg = await obre(APP, [M], MOB)
        await pg.click("#home [data-act=partits]"); await pg.wait_for_timeout(250)        # Inici > Partits > Continua P01, amb tocs de debò
        await pg.click("#ov [data-act=gomatch]"); await pg.wait_for_timeout(400)
        await pg.click("#clock"); await pg.wait_for_timeout(300)
        e0 = await pg.evaluate(EST)
        e1 = await enrere(pg)
        ok(e0["ov"] and e1["app"] and e1["ov"] == "" and not e1["home"], "una finestra oberta: enrere la tanca i l'app continua al partit (%s → %s)" % (e0["ov"], e1))
        await pg.click("#foot [data-act=fmes]"); await pg.wait_for_timeout(250)
        await pg.click("#ov [data-act=report]"); await pg.wait_for_timeout(700)
        await pg.click("#rep [data-act=gloss]"); await pg.wait_for_timeout(300)
        e0 = await pg.evaluate(EST)
        e1 = await enrere(pg)
        e2 = await enrere(pg)
        ok(e0["rep"] and e0["ov"] and e1["app"] and e1["rep"] and e1["ov"] == "" and e2["app"] and not e2["rep"] and not e2["home"],
           "informe amb una finestra a sobre: primer tanca la finestra, després l'informe (%s · %s · %s)" % (e0["ov"], e1, e2))
        await pg.click('#qui [data-act=player][data-v="7"]'); await pg.wait_for_timeout(250)
        await pg.click("#que [data-act=action] >> text=Pèrdua"); await pg.wait_for_timeout(250)
        e0 = await pg.evaluate(EST)
        e1 = await enrere(pg)
        e2 = await enrere(pg)
        ok(e0["pend"] and e0["pend"][1] and e1["app"] and e1["pend"] and e1["pend"][0] == 7 and not e1["pend"][1] and e2["app"] and e2["pend"] is None and not e2["home"],
           "una acció a mig apuntar: enrere torna un pas i després la deixa (%s · %s · %s)" % (e0["pend"], e1["pend"], e2["pend"]))
        e1 = await enrere(pg)
        ok(e1["app"] and e1["home"] and e1["ov"] == "", "al partit, sense res obert: enrere torna a l'inici (%s)" % e1)
        e2 = await enrere(pg)
        ok(not e2["app"], "a l'inici, sense res obert: enrere surt de l'app (%s)" % pg.url)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("A2) Si es tanca tot amb els botons, no queda cap pas de més:")
        ctx, pg = await obre(APP, [M], MOB)
        await pg.click("#home [data-act=partits]"); await pg.wait_for_timeout(250)
        await pg.click("#ov [data-act=gomatch]"); await pg.wait_for_timeout(400)
        await pg.click("#clock"); await pg.wait_for_timeout(300)
        await pg.click("#ov .mhead .bk"); await pg.wait_for_timeout(300)
        await pg.click("#board [data-act=home]"); await pg.wait_for_timeout(600)
        e0 = await pg.evaluate(EST)
        e1 = await enrere(pg)
        ok(e0["home"] and e0["ov"] == "" and not e1["app"], "tancat amb ← i a l'inici amb la casa: un sol enrere surt de l'app (%s)" % pg.url)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("A3) La guia d'inici i l'assistència:")
        ctx, pg = await obre(dict(APP, current=None), [M], MOB)
        await pg.click("#home [data-act=att]"); await pg.wait_for_timeout(400)
        e0 = await pg.evaluate(EST)
        e1 = await enrere(pg)
        ok(not e0["home"] and e1["app"] and e1["home"], "des de l'assistència, enrere torna a l'inici (%s)" % e1)
        await pg.evaluate("() => { const b = document.createElement('button'); b.dataset.act = 'guide'; document.body.appendChild(b); b.click(); b.remove(); }"); await pg.wait_for_timeout(300)
        await pg.click("#ov [data-act=gnext]"); await pg.wait_for_timeout(250)
        g0 = await pg.evaluate("() => (document.querySelector('#ov h2') || {}).textContent || ''")
        e1 = await enrere(pg)
        g1 = await pg.evaluate("() => (document.querySelector('#ov h2') || {}).textContent || ''")
        e2 = await enrere(pg)
        ok(e1["app"] and e1["ov"] == "guide" and g0 != g1 and e2["app"] and e2["ov"] == "", "a la guia, enrere torna a la pantalla d'abans i, a la primera, la tanca («%s» → «%s»)" % (g0[:20], g1[:20]))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("A4) Tancar i obrir de seguida (en una sola tirada), moltes vegades:")
        ctx, pg = await obre(dict(APP, current=None), [M], MOB)
        await pg.click("#home [data-act=partits]"); await pg.wait_for_timeout(250)
        await pg.click("#ov .mhead .bk"); await pg.wait_for_timeout(300)
        n0 = await pg.evaluate("() => history.length")
        for _ in range(6):
            await pg.evaluate("""() => { const c = document.querySelector("#rep [data-act='rclose']"); if (c && c.offsetParent) c.click();
              const b = document.createElement('button'); b.dataset.act = 'seasonrep'; document.body.appendChild(b); b.click(); b.remove(); }""")
            await pg.wait_for_timeout(120)
        await pg.evaluate("() => { const c = document.querySelector(\"#rep [data-act='rclose']\"); if (c) c.click(); }"); await pg.wait_for_timeout(400)
        e0 = await pg.evaluate(EST); n1 = await pg.evaluate("() => history.length")
        e1 = await enrere(pg)
        ok(e0["app"] and not e0["rep"] and n1 <= n0 + 1 and not e1["app"], "l'historial no creix (%d → %d) i, amb tot tancat, un enrere surt de l'app" % (n0, n1))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("A5) Canviar d'idioma (l'app es torna a carregar) des de la finestra d'idiomes:")
        ctx, pg = await obre(dict(APP, current=None), [M], MOB)
        await pg.click("#home [data-act=langmenu]"); await pg.wait_for_timeout(300)
        n0 = await pg.evaluate("() => [history.length, !!(history.state && history.state.hpnav)]")
        async with pg.expect_navigation(timeout=8000):
            await pg.click('#ov [data-act=lang][data-v="es"]')
        await pg.wait_for_timeout(900)
        n1 = await pg.evaluate("() => [history.length, !!(history.state && history.state.hpnav), document.documentElement.lang]")
        e1 = await enrere(pg)
        ok(n0[1] and n1[2] == "es" and not n1[1] and not e1["app"], "l'app torna en castellà sense cap entrada de més: a l'inici, un enrere surt (%s → %s)" % (n0, n1))
        await ctx.close()

        print("B) El focus de les finestres, amb el teclat:")
        NOU = {"v": 1, "roster": [], "durada": 30, "current": None, "index": {}, "upd": 0, "diagQ": 1}
        ctx, pg = await obre(NOU, [], {"viewport": {"width": 1280, "height": 900}})
        r = await pg.evaluate("""() => { const ov = document.getElementById('ov'), sh = ov.querySelector('.sheet'), t = sh && document.getElementById(sh.getAttribute('aria-labelledby') || '-');
          return { m: ov._m, dins: !ov.hidden && ov.contains(document.activeElement), nom: t ? t.textContent.trim() : '', inert: ['app', 'home'].every(id => document.getElementById(id).hasAttribute('inert')) }; }""")
        ok(r["dins"] and r["nom"], "la benvinguda rep el focus i té nom («%s»)" % r["nom"])
        ok(r["inert"], "el que hi ha darrere queda inactiu")
        fora = 0
        for _ in range(30):
            await pg.keyboard.press("Tab"); await pg.wait_for_timeout(15)
            if not await pg.evaluate(DINS): fora += 1
        for _ in range(8):
            await pg.keyboard.press("Shift+Tab"); await pg.wait_for_timeout(15)
            if not await pg.evaluate(DINS): fora += 1
        ok(fora == 0, "amb el tabulador (endavant i enrere) el focus no surt de la finestra (%d cops fora)" % fora)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        # en tancar, el focus torna al botó que l'havia oberta
        ctx, pg = await obre(dict(APP, current=None), [M], {"viewport": {"width": 1280, "height": 900}})
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { const b = document.createElement('button'); b.dataset.act = 'home'; document.body.appendChild(b); b.click(); b.remove(); }"); await pg.wait_for_timeout(300)
        await pg.focus("#home [data-act=privacitat]"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
        d0 = await pg.evaluate("() => [document.getElementById('ov')._m, document.getElementById('ov').contains(document.activeElement)]")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
        d1 = await pg.evaluate("() => [document.getElementById('ov').hidden, (document.activeElement || {}).getAttribute ? document.activeElement.getAttribute('data-act') : null, ['app', 'home'].some(id => document.getElementById(id).hasAttribute('inert'))]")
        ok(d0[0] == "privacitat" and d0[1] and d1[0] and d1[1] == "privacitat" and not d1[2], "en tancar «Privacitat», el focus torna al seu botó i res queda inactiu (%s · %s)" % (d0, d1))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        await b.close()
    print("RESUM: " + ("tot correcte" if not mal else "%d errors" % mal))
    sys.exit(1 if mal else 0)
asyncio.run(main())
