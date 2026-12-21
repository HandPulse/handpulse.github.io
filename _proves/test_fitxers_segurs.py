# Fitxers segurs (auditoria conjunta, pas 1, 16/12/2026; auditoria 3, S1 i S5): un partit compartit o una còpia amb codi amagat en un
# dorsal, una zona, un marcador, un codi de sessió o un enllaç no s'obre: surt «Fitxer no vàlid» i no es toca res. Els fitxers bons
# s'obren com sempre. Les dades d'abans que ja hi ha a l'aparell es revisen un cop («Dades revisades») i el codi no arriba mai a la
# pantalla, ni després de tornar a obrir l'app. La política de seguretat no deixa executar codi afegit a la pàgina i l'objecte de
# proves només existeix a l'ordinador de proves. Amb la versió 20261215 (4) aquesta prova falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, copy, tempfile, re
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

X = '"><img data-xss="1" src="x" onerror="window.__xss=(window.__xss||0)+1">'   # el que posaria algú en un fitxer manipulat
ROSTER = [{"d": 1, "n": "Porter", "gk": True, "inv": 0, "pos": "POR"}, {"d": 7, "n": "Pol Martí", "gk": False, "inv": 0, "pos": "EE"},
          {"d": 9, "n": "Àlex Roca", "gk": False, "inv": 0, "pos": "LAT"}, {"d": 11, "n": "Jan Puig", "gk": False, "inv": 0, "pos": "PIV"}]
STAFF = [{"k": "A", "n": "Marta Vila", "r": "ENT"}]
def A(i, e, d, a, z=None, k=None, g=None, s=None):
    return {"i": i, "t": 55 * i + 0.5, "p": 1 if i < 6 else 2, "e": e, "d": d, "a": a, "z": z, "k": k, "g": g, "s": s, "gk": 1, "rgk": 12, "x": 0, "w": 1797000000000 + i}
ACTS = [A(1, "N", 7, "G", "EE", g=7), A(2, "N", 9, "A", "9C", g=5), A(3, "R", 4, "G", "6C", g=1), A(4, "N", 11, "PER", k="MP"), A(5, "R", 4, "2M"),
        A(6, "N", 7, "G", "CA", g=3, s=9), A(7, "R", 12, "F", "9D"), A(8, "N", None, "TM")]
P01 = {"id": "P01", "uid": "uabc123", "rival": "CH Prova", "date": "2026-10-03", "hora": "10:00", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None},
       "gk": 1, "rgk": 12, "rivals": [{"d": 4, "n": "Rival Quatre", "gk": False, "pos": ""}, {"d": 12, "n": "Porter Rival", "gk": True, "pos": "POR"}],
       "acts": ACTS, "seq": 8, "squad": [1, 7, 9, 11], "comp": "Lliga", "jor": "1", "lloc": "Casa", "upd": 1797000009999, "done": True, "fv": 1,
       "noms": {"7": "Pol Martí"}, "df": "6:0", "dfN": "5:1", "kit": {"N": {"j": 0, "p": 0}, "R": {"j": 1, "p": 0}}, "kitR": 1}
IX = {"rival": "CH Prova", "n": 8, "upd": 1797000009999, "sc": [2, 1], "date": "2026-10-03", "comp": "Lliga", "jor": "1", "lloc": "Casa", "done": True, "tr": 0}
SHARE = {"handpulse": "share", "v": 1, "ver": "20261216", "at": "2026-12-16T10:00:00.000Z",
         "app": {"team": "UE Sarrià", "cat": "Infantil", "season": "2026-27", "durada": 30, "own": "", "crest": "", "roster": ROSTER, "rosterOld": [],
                 "staff": STAFF, "staffOld": [], "crests": {}, "index": {"P01": IX}}, "matches": [P01]}
BACKUP = {"peligrograma": 1, "versio": "20261216", "creat": "2026-12-16T10:00:00.000Z",
          "app": {"roster": ROSTER, "team": "UE Sarrià", "cat": "Infantil", "season": "2026-27", "compUrl": "https://resultadosbalonmano.isquad.es/competicion.php?id=1",
                  "durada": 30, "rivalLib": {"ch prova": [{"d": 4, "n": "Rival Quatre", "gk": False, "pos": ""}]}, "lastComp": "Lliga",
                  "att": {"sessions": [{"id": "Sm4abc12", "date": "2026-10-01", "type": "E", "st": {"7": "P", "9": "F", "Xm4z1": "P"}, "note": ""}],
                          "calls": [{"id": "Cm4abc12", "date": "2026-10-03", "time": "10:00", "place": "", "riv": "CH Prova", "note": "", "pl": [1, 7, 9], "st": {}, "j": 1}]},
                  "cal": [{"casa": True, "d": "2026-10-03", "h": "10:00", "j": 1, "of": [2, 1], "pav": "Pavelló", "riv": "CH Prova"}],
                  "calComp": "Lliga", "calSrc": "Federació", "scorers": {"UE Sarrià": [["Pol Martí", 2, 1]]}, "rivalNotes": {"ch prova": "Defensa 6:0"},
                  "own": "UE Sarrià", "standJ": 1, "standSrc": "Federació", "results": {"1": [["UE Sarrià", "CH Prova", "2-1"]]},
                  "standings": [[1, "UE Sarrià", 2, 1, 1, 0, 0, 2, 1, "123456", "https://balonmano.isquad.es/images/escut.png"]],
                  "ownScorers": [["Pol Martí", 2, 1]], "actes": {"1": {"7": [2, None], "9": [0, None]}}, "staff": STAFF, "staffOld": [], "crest": "", "crests": {},
                  "rosterOld": [], "rosterPend": [], "ownId": "123456", "actaConv": {"1": [1, 7, 9]}, "attExtra": [{"d": "Xm4z1", "n": "Convidat"}],
                  "goals": {"pol marti": [{"m": "ef", "t": 60, "d": "2026-10-01", "p": "Més passades", "l": "https://exemple.cat/pla", "dl": "2027-01-31"}]},
                  "dorsHist": [{"n": "Pol Martí", "d": 17, "fins": "2026-09-30"}]},
          "matches": {"P01": P01}}
NOU = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1, "diagQ": 1, "fvM": 2, "fv": 2}
def init(app, ms):
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app)) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
XSS = "() => ({ el: document.querySelectorAll('[data-xss]').length, run: window.__xss || 0 })"
# totes les pestanyes de l'informe obert: el codi no ha d'aparèixer a cap
TABS = """async () => {
  const out = []; const tabs = [...document.querySelectorAll('#rep [data-act="rtab"]')].map(b => b.dataset.v);
  for (const t of tabs) { const b = document.querySelector('#rep [data-act="rtab"][data-v="' + t + '"]'); if (b) b.click(); await new Promise(r => setTimeout(r, 250));
    out.push(t + ':' + document.querySelectorAll('[data-xss]').length); }
  return { tabs: tabs.length, xss: document.querySelectorAll('[data-xss]').length, run: window.__xss || 0, det: out.join(' ') };
}"""
IDB = """(id) => new Promise(res => { let done = false; const fin = v => { if (!done) { done = true; res(v); } };
  try { const rq = indexedDB.open('handpulse', 1);
    rq.onsuccess = () => { try { const g = rq.result.transaction('m', 'readonly').objectStore('m').get(id); g.onsuccess = () => fin(g.result || localStorage.getItem('peli-directe:m:' + id)); g.onerror = () => fin(localStorage.getItem('peli-directe:m:' + id)); } catch (e) { fin(localStorage.getItem('peli-directe:m:' + id)); } };
    rq.onerror = () => fin(localStorage.getItem('peli-directe:m:' + id)); } catch (e) { fin(localStorage.getItem('peli-directe:m:' + id)); }
  setTimeout(() => fin(localStorage.getItem('peli-directe:m:' + id)), 3000); })"""

def fitxer(obj, txt=None):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8"); f.write(txt if txt is not None else json.dumps(obj, ensure_ascii=False)); f.close(); return f.name

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(app, ms, dev="iPad (gen 7)"):
            ctx = await b.new_context(**p.devices[dev]); await ctx.add_init_script(init(app, ms)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900)
            return ctx, pg
        async def comparteix(pg, path):   # «Obre un partit compartit», com ho fa l'entrenador (triant el fitxer)
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
            async with pg.expect_file_chooser() as fc:
                await pg.evaluate("() => document.querySelector(\"#home [data-act='shopen']\").click()")
            await (await fc.value).set_files(path); await pg.wait_for_timeout(900)
        async def recupera(pg, path):     # Còpia de seguretat > Recuperar una còpia
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
            await pg.evaluate("() => document.querySelector(\"#home [data-act='backup']\").click()"); await pg.wait_for_timeout(300)
            await pg.set_input_files("#bkfile", path); await pg.wait_for_timeout(300)
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkimport']\").click()"); await pg.wait_for_timeout(1200)
        avis = "() => { const o = document.getElementById('ov'); return o && !o.hidden ? ((o.querySelector('h2') || {}).textContent || '') + ' | ' + ((o.querySelector('p') || {}).textContent || '') : ''; }"

        print("A) Els fitxers bons s'obren com sempre:")
        ctx, pg = await obre(NOU, [])
        await comparteix(pg, fitxer(SHARE))
        r = await pg.evaluate("() => ({ view: window.__peli.isView(), rep: !!(document.getElementById('rep') && !document.getElementById('rep').hidden) })")
        ok(r["view"] and r["rep"], "el partit compartit s'obre i ensenya l'informe (%s)" % r)
        t = await pg.evaluate(TABS)
        ok(t["tabs"] >= 4 and t["xss"] == 0 and t["run"] == 0, "es poden mirar totes les pestanyes (%d)" % t["tabs"])
        await pg.evaluate("() => document.querySelector('#rep [data-act=\"vimport\"]').click()"); await pg.wait_for_timeout(800)
        ix = await pg.evaluate("() => Object.keys(window.__peli.app.index)")
        ok(ix == ["P01"], "«Desa'l als meus partits» el desa (%s)" % ix)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        ctx, pg = await obre(NOU, [])
        await recupera(pg, fitxer(BACKUP))
        r = await pg.evaluate("() => { const a = window.__peli.app; return { ix: Object.keys(a.index), ses: ((a.att || {}).sessions || []).length, std: (a.standings || []).length, url: a.compUrl || '', msg: (document.getElementById('bkmsg') || {}).textContent || '' }; }")
        ok(r["ix"] == ["P01"] and r["ses"] == 1 and r["std"] == 1 and r["url"].startswith("https://"), "la còpia bona es recupera sencera (%s)" % {k: v for k, v in r.items() if k != "msg"})
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("B) Partits compartits manipulats: no s'obren, surt l'avís i no es toca res:")
        def s_dorsal(o): o["app"]["roster"][1]["d"] = X
        def s_zona(o): o["matches"][0]["acts"][0]["z"] = X
        def s_rival(o): o["matches"][0]["rivals"][0]["d"] = X
        def s_marcador(o): o["app"]["index"]["P01"]["sc"] = [X, 1]
        def s_durada(o): o["app"]["durada"] = X
        def s_tipus(o): del o["matches"][0]["acts"][1]["a"]
        def s_minut(o): o["matches"][0]["acts"][2]["t"] = X
        casos = [("dorsal d'un jugador", s_dorsal), ("zona d'una acció", s_zona), ("dorsal d'un jugador rival", s_rival), ("marcador de la llista", s_marcador),
                 ("minuts per part", s_durada), ("acció sense tipus (2 gols → 1)", s_tipus), ("minut d'una acció", s_minut)]
        for nom, f in casos:
            o = copy.deepcopy(SHARE); f(o)
            ctx, pg = await obre(NOU, [])
            await comparteix(pg, fitxer(o))
            av = await pg.evaluate(avis); v = await pg.evaluate("() => window.__peli.isView()")
            tb = await pg.evaluate(TABS) if v else {"xss": 0, "run": 0}
            x = await pg.evaluate(XSS)
            ok("Fitxer no vàlid" in av and not v and x["el"] == 0 and x["run"] == 0 and tb["xss"] == 0 and tb["run"] == 0,
               "%s: no s'obre (%s) · codi a la pantalla: %d · executat: %d" % (nom, av[:70] or "s'ha obert", max(x["el"], tb["xss"]), max(x["run"], tb["run"])))
            ok(not pg._errs, "   sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        # una clau que cap fitxer de l'app porta mai («__proto__»)
        txt = json.dumps(SHARE, ensure_ascii=False).replace('"noms": {"7": "Pol Martí"}', '"noms": {"__proto__": {"x": 1}, "7": "Pol Martí"}')
        assert "__proto__" in txt
        ctx, pg = await obre(NOU, [])
        await comparteix(pg, fitxer(None, txt))
        av = await pg.evaluate(avis); v = await pg.evaluate("() => window.__peli.isView()")
        ok("Fitxer no vàlid" in av and not v, "clau «__proto__»: no s'obre (%s)" % (av[:60] or "s'ha obert"))
        # dos fitxers alhora: el bo s'obre, el manipulat no, i l'avís ho diu
        o = copy.deepcopy(SHARE); s_dorsal(o); o2 = copy.deepcopy(SHARE); o2["matches"][0]["id"] = "P02"; o2["matches"][0]["uid"] = "uxyz789"; o2["app"]["index"] = {"P02": IX}
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        async with pg.expect_file_chooser() as fc:
            await pg.evaluate("() => document.querySelector(\"#home [data-act='shopen']\").click()")
        await (await fc.value).set_files([fitxer(o), fitxer(o2)]); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("() => ({ view: window.__peli.isView(), toast: (document.getElementById('toast') || {}).textContent || '' })")
        x = await pg.evaluate(XSS)
        ok(r["view"] and "no s'ha obert" in r["toast"] and x["el"] == 0, "dos fitxers: s'obre el bo i l'avís diu que l'altre no (%s)" % r["toast"][:90])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("C) Còpies manipulades: no s'importa res:")
        def b_rival(o): o["matches"]["P01"]["rivals"][0]["d"] = X
        def b_sessio(o): o["app"]["att"]["sessions"][0]["id"] = X
        def b_jornada(o): o["app"]["standJ"] = X
        def b_enllac(o): o["app"]["compUrl"] = "javascript:window.__xss=1"
        def b_classif(o): o["app"]["standings"][0][2] = X
        def b_escut(o): o["app"]["crest"] = "data:image/svg+xml,<svg onload=\"window.__xss=1\">"
        def b_codi(o): o["matches"] = {'P0"><b data-xss="1">': o["matches"]["P01"]}
        casos = [("dorsal d'un jugador rival (es desava i tornava a sortir)", b_rival), ("codi d'una sessió d'assistència", b_sessio),
                 ("jornada de la classificació", b_jornada), ("enllaç «javascript:»", b_enllac), ("xifra de la classificació", b_classif),
                 ("escut en SVG amb codi", b_escut), ("codi de partit", b_codi)]
        for nom, f in casos:
            o = copy.deepcopy(BACKUP); f(o)
            ctx, pg = await obre(NOU, [])
            await recupera(pg, fitxer(o))
            r = await pg.evaluate("() => { const a = window.__peli.app; return { ix: Object.keys(a.index).length, ses: ((a.att || {}).sessions || []).length, url: a.compUrl || '', j: a.standJ || null, msg: (document.getElementById('bkmsg') || {}).textContent || '' }; }")
            x = await pg.evaluate(XSS)
            ok(r["ix"] == 0 and r["ses"] == 0 and not r["url"] and r["j"] is None and "no s'ha importat res" in r["msg"] and x["el"] == 0 and x["run"] == 0,
               "%s: no s'importa (%s)" % (nom, (r["msg"] or "importada: %d partits" % r["ix"])[:80]))
            ok(not pg._errs, "   sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("D) Dades d'abans a l'aparell (d'una còpia manipulada amb una versió vella): es netegen un cop:")
        app = copy.deepcopy(NOU); app.pop("fvM"); app["fv"] = 1
        app["roster"] = copy.deepcopy(ROSTER); app["roster"][2]["d"] = X
        app["att"] = copy.deepcopy(BACKUP["app"]["att"]); app["att"]["sessions"].append({"id": X, "date": "2026-10-02", "type": "E", "st": {}, "note": ""})
        app["standJ"] = X; app["compUrl"] = "javascript:window.__xss=1"; app["index"] = {"P01": dict(IX, sc=[X, 1])}
        app["standings"] = copy.deepcopy(BACKUP["app"]["standings"]); app["standings"][0][3] = X
        mm = copy.deepcopy(P01); mm["rivals"][0]["d"] = X; mm["acts"][0]["z"] = X; del mm["acts"][4]["a"]
        ctx, pg = await obre(app, [mm])
        await pg.wait_for_timeout(1500)
        av = await pg.evaluate(avis)
        ok("Dades revisades" in av and re.search(r"\b([6-9]|\d\d)\b", av), "en obrir l'app, avís «Dades revisades» (%s)" % av[:110])
        r = await pg.evaluate("""() => { const a = window.__peli.app, m = window.__peli.matchOf('P01');
          return { roster: a.roster.length, dsense: a.roster.filter(q => q.d == null).length, ses: a.att.sessions.length, j: a.standJ === undefined, url: a.compUrl === undefined,
            sc: (a.index.P01 || {}).sc === undefined, std: a.standings.length, riv: m.rivals[0].d === undefined, z: m.acts[0].z === undefined, acts: m.acts.length, fv: m.fv }; }""")
        ok(r["roster"] == 4 and r["dsense"] == 1 and r["ses"] == 1 and r["j"] and r["url"] and r["sc"] and r["std"] == 0 and r["riv"] and r["z"] and r["acts"] == 7 and r["fv"] == 2,
           "es treu només el que no encaixa: el dorsal del jugador (el jugador es queda), la sessió dolenta, la jornada, l'enllaç, el marcador, la fila de la classificació, la zona, el dorsal rival i l'acció sense tipus (%s)" % r)
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { window.__peli.rep.sel = 'P01'; window.__peli.openReport(); }"); await pg.wait_for_timeout(900)
        t = await pg.evaluate(TABS)
        ok(t["tabs"] >= 4 and t["xss"] == 0 and t["run"] == 0, "informe del partit, %d pestanyes: el codi no surt enlloc (%s)" % (t["tabs"], t["det"]))
        await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; window.__peli.openReport(); }"); await pg.wait_for_timeout(900)
        t = await pg.evaluate(TABS)
        ok(t["xss"] == 0 and t["run"] == 0, "informe de la temporada: tampoc (%s)" % t["det"])
        await pg.wait_for_timeout(600)
        raw = await pg.evaluate(IDB, "P01"); lsa = await pg.evaluate("() => localStorage.getItem('peli-directe:app') || ''")
        ok(raw and '"fv":2' in raw and "data-xss" not in raw and "data-xss" not in lsa and '"fvM":2' in lsa, "les dades desades ja són netes (partit amb format 2, app sense el codi)")
        await pg.reload(); await pg.wait_for_timeout(1500)
        av = await pg.evaluate(avis); x = await pg.evaluate(XSS)
        ok("Dades revisades" not in av and x["el"] == 0 and x["run"] == 0, "en tornar a obrir l'app ja no avisa i el codi no hi és (%s)" % (av[:50] or "cap avís"))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("E) La política de seguretat:")
        ctx, pg = await obre(NOU, [])
        csp = await pg.evaluate("() => (document.querySelector('meta[http-equiv=\"Content-Security-Policy\"]') || {}).content || ''")
        img = (re.search(r"img-src ([^;]*)", csp) or [None, ""])[1]
        ok("'sha256-" in csp and " https:" not in (" " + img + " ").replace("https://", ""), "el codi s'identifica pel resum i les imatges només de l'app, de l'aparell o de la federació (img-src %s)" % img)
        await pg.evaluate("() => { const d = document.createElement('div'); d.innerHTML = '<img src=\"data:,\" onerror=\"window.__xss=1\"><a id=\"jx\" href=\"javascript:window.__xss=2\">x</a>'; document.body.appendChild(d); document.getElementById('jx').click(); }")
        await pg.wait_for_timeout(500)
        ok(await pg.evaluate("() => !window.__xss"), "codi afegit a la pàgina (onerror, javascript:): no s'executa")
        ok(await pg.evaluate("() => !!window.__peli && document.querySelectorAll('#home').length > 0"), "l'app funciona amb la política (i a l'ordinador de proves hi ha l'objecte de proves)")
        await ctx.close()
        # la mateixa app servida des d'una adreça de veritat (https): l'objecte de proves no existeix
        html = open(os.path.join(DIR, "..", "index.html"), encoding="utf-8").read()
        ctx = await b.new_context(**p.devices["iPad (gen 7)"])
        async def ruta(rt):
            if rt.request.url.split("?")[0].endswith("/index.html"): await rt.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)
            else: await rt.abort()
        await ctx.route("https://**/*", ruta)
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto("https://handpulse.prova/index.html"); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("() => ({ peli: typeof window.__peli, home: document.querySelectorAll('#home').length, txt: document.body.innerText.length })")
        ok(r["peli"] == "undefined" and r["home"] > 0 and r["txt"] > 20, "a la web publicada no hi ha l'objecte de proves i l'app funciona (%s)" % r)
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        await b.close()
    print("RESUM: %d problemes" % mal)

asyncio.run(main())
