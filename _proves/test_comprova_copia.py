# Comprovar una còpia (auditoria conjunta, pas 5; auditoria 2, F05): el navegador no sap si el fitxer baixat s'ha desat bé. Amb
# «Comprova la còpia» es tria el fitxer i l'app el llegeix i el compara amb el que hi ha a l'aparell, sense tocar res: cada partit amb
# totes les seves accions, la plantilla i l'assistència. Per tancar una temporada, el fitxer de la temporada s'ha de comprovar abans
# d'esborrar res; si no quadra, no es pot esborrar. Amb la versió 20261216 (3) aquesta prova falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, copy, tempfile
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

ROSTER = [{"d": 1, "n": "Porter", "gk": True}, {"d": 7, "n": "Pol Martí", "gk": False}, {"d": 9, "n": "Àlex Roca", "gk": False}]
def A(i, e, d, a):
    return {"i": i, "t": 60 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None,
            "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
def P(mid, date, acts):
    return {"id": mid, "uid": "u" + mid, "rival": "CH " + mid, "date": date, "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": None,
            "rivals": [], "acts": acts, "seq": len(acts), "squad": [1, 7, 9], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 5, "done": True, "fv": 2}
# dos partits de la temporada 2025-26 (març) i un de la d'ara
P01 = P("P01", "2026-03-07", [A(1, "N", 7, "G"), A(2, "N", 9, "G"), A(3, "R", 4, "G")])
P02 = P("P02", "2026-03-14", [A(1, "N", 7, "G")])
P03 = P("P03", "2026-11-07", [A(1, "N", 9, "G"), A(2, "R", 4, "G")])
def IX(mm): return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": "Lliga", "jor": "", "lloc": "Casa", "done": True, "tr": 0,
                    "sc": [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "N"), sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "R")]}
ATT = {"sessions": [{"id": "Sm4abc12", "date": "2026-11-05", "type": "E", "st": {"7": "P", "9": "F"}, "note": ""}], "calls": []}
APP = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1,
       "index": {mm["id"]: IX(mm) for mm in (P01, P02, P03)}, "att": ATT}
INIT = ("window.__hpTest = true; window.print = () => {}; try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch (e) {} " +
        "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in (P01, P02, P03)) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
def fitxer(obj):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8"); f.write(json.dumps(obj, ensure_ascii=False)); f.close(); return f.name
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    # els missatges de l'app comencen amb ✓ o ✗: es mostren amb √ i × perquè el llançador (executa.py) no els prengui per un error de la prova
    def vis(t): return t.replace("\u2717", "×").replace("\u2713", "√")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
        async def finestra():
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
            await pg.evaluate("() => document.querySelector(\"#home [data-act='backup']\").click()"); await pg.wait_for_timeout(400)
        async def comprova(obj):
            await finestra()
            await pg.set_input_files("#bkfile", fitxer(obj)); await pg.wait_for_timeout(200)
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkcheck']\").click()"); await pg.wait_for_timeout(900)
            return await pg.evaluate("() => (document.getElementById('bkmsg') || {}).textContent || ''")

        print("A) Desar una còpia i comprovar-la:")
        await finestra()
        nota0 = await pg.evaluate("() => [...document.querySelectorAll('#ov p.note')].map(p => p.textContent).join(' | ')")
        async with pg.expect_download() as dl:
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkexport']\").click()")
        d = await dl.value; path = "/tmp/comprova_copia.json"; await d.save_as(path)
        COP = json.load(open(path, encoding="utf-8"))
        ok(sorted(COP.get("matches", {})) == ["P01", "P02", "P03"], "la còpia es desa amb els 3 partits")
        await finestra()
        nota1 = await pg.evaluate("() => [...document.querySelectorAll('#ov p.note')].map(p => p.textContent).join(' | ')")
        ok("Encara no l'has comprovada" in nota1, "la finestra diu que encara no s'ha comprovat")
        msg = await comprova(COP)
        ok(msg.startswith("✓ Còpia comprovada: hi ha els 3 partits i entrenaments"), "comprovada: «%s»" % vis(msg)[:110])
        await finestra()
        nota2 = await pg.evaluate("() => [...document.querySelectorAll('#ov p.note')].map(p => p.textContent).join(' | ')")
        ok("Comprovada." in nota2, "i la finestra ja diu «Comprovada»")

        print("B) Còpies que no tenen tot el que hi ha a l'aparell:")
        c1 = copy.deepcopy(COP); del c1["matches"]["P02"]
        msg = await comprova(c1); ok(msg.startswith("✗") and "hi falta P02" in msg, "sense el P02: «%s»" % vis(msg)[:120])
        c2 = copy.deepcopy(COP); c2["matches"]["P01"]["acts"] = c2["matches"]["P01"]["acts"][:2]
        msg = await comprova(c2); ok("P01: hi té menys accions o diferents" in msg, "el P01 amb una acció menys: «%s»" % vis(msg)[:120])
        c3 = copy.deepcopy(COP); c3["app"]["att"]["sessions"] = []
        msg = await comprova(c3); ok("hi falta 1 sessió o convocatòria d'assistència" in msg, "sense la sessió d'assistència: «%s»" % vis(msg)[:120])
        c4 = copy.deepcopy(COP); c4["app"]["roster"] = c4["app"]["roster"][:2]
        msg = await comprova(c4); ok("hi falta 1 jugador de la plantilla" in msg, "sense un jugador de la plantilla: «%s»" % vis(msg)[:120])
        msg = await comprova({"handpulse": "share", "v": 1, "app": {}, "matches": []}); ok("no és una còpia de HandPulse" in msg, "un fitxer que no és una còpia: «%s»" % vis(msg)[:80])
        c5 = copy.deepcopy(COP); c5["matches"]["P01"]["acts"][0]["d"] = "<b>7</b>"
        msg = await comprova(c5); ok("té dades que HandPulse no fa mai" in msg, "una còpia manipulada: «%s»" % vis(msg)[:100])
        st = await pg.evaluate("() => ({ ix: Object.keys(window.__peli.app.index).sort(), n: window.__peli.matchOf('P01').acts.length, d: window.__peli.matchOf('P01').acts[0].d })")
        ok(st == {"ix": ["P01", "P02", "P03"], "n": 3, "d": 7}, "comprovar no toca res de l'aparell (%s)" % st)

        print("C) Tancar una temporada: el fitxer s'ha de comprovar abans d'esborrar:")
        await finestra()
        await pg.evaluate("() => document.querySelector(\"#ov [data-act='tanca']\").click()"); await pg.wait_for_timeout(300)
        g0 = await pg.evaluate("() => { const b = document.querySelector(\"#ov [data-act='tcgo']\"); return b ? b.disabled : null; }")
        async with pg.expect_download() as dl:
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='tcsave']\").click()")
        d = await dl.value; tpath = "/tmp/comprova_temporada.json"; await d.save_as(tpath)
        TEMP = json.load(open(tpath, encoding="utf-8"))
        await pg.wait_for_timeout(300)
        g1 = await pg.evaluate("() => document.querySelector(\"#ov [data-act='tcgo']\").disabled")
        ok(g0 is True and g1 is True and sorted(TEMP.get("matches", {})) == ["P01", "P02"], "desar el fitxer (P01 i P02) no n'hi ha prou: «Tanca-la» continua desactivat")
        t1 = copy.deepcopy(TEMP); del t1["matches"]["P02"]
        await pg.set_input_files("#tcfile", fitxer(t1)); await pg.evaluate("() => document.querySelector(\"#ov [data-act='tccheck']\").click()"); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => ({ g: document.querySelector(\"#ov [data-act='tcgo']\").disabled, t: [...document.querySelectorAll('#ov p.note')].map(p => p.textContent).join(' | ') })")
        ok(r["g"] and "hi falta P02" in r["t"], "un fitxer que no té el P02: no es pot tancar")
        await pg.set_input_files("#tcfile", tpath); await pg.evaluate("() => document.querySelector(\"#ov [data-act='tccheck']\").click()"); await pg.wait_for_timeout(900)
        r = await pg.evaluate("() => ({ g: document.querySelector(\"#ov [data-act='tcgo']\").disabled, t: [...document.querySelectorAll('#ov p.note')].map(p => p.textContent).join(' | ') })")
        ok(not r["g"] and "Còpia de la temporada comprovada: hi ha els 2 partits" in r["t"], "el fitxer bo: comprovat i «Tanca-la» activat")
        await pg.evaluate("() => document.querySelector(\"#ov [data-act='tcgo']\").click()"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => document.querySelector(\"#ov [data-act='tcgo']\").click()"); await pg.wait_for_timeout(500)
        ix = await pg.evaluate("() => Object.keys(window.__peli.app.index).sort()")
        ok(ix == ["P03"], "es tanca la temporada 2025-26 i queda la d'ara (%s)" % ix)
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
