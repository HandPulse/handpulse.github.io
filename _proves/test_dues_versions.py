# Importar sense perdre res (auditoria conjunta, pas 4; auditoria 2, F02 i F21; auditoria 3, A6). Decisió del 16/12/2026: dues versions
# diferents del mateix partit es guarden totes dues i es tria quina es queda.
#  A) El cas de l'auditoria: l'aparell té un 3–0 (5, 8, 10) i la còpia, més nova, un 2–0 on el gol del 8 s'ha corregit a l'11. No es perd
#     cap gol: queda el 3–0, la còpia queda apartada (no compta a la temporada), la llista diu «2 versions», el resum ho avisa i la finestra
#     ensenya les dues amb les diferències. Triant la rebuda, queda el 2–0 amb el 5 i l'11.
#  B) La continuació d'un partit s'actualitza sola; una còpia més antiga no toca res; una acció desfeta després o dues còpies iguals,
#     com toca. El partit que s'està apuntant no es toca mai.
#  C) Partits compartits: un fitxer amb una altra versió i dos fitxers alhora amb versions diferents. Compartir no envia les apartades.
#  D) Després de recuperar una còpia en un aparell net amb un partit sense acabar: «Continua P01» (2·F21).
#  E) Formats antics (3·A6): la llista del rival com a parelles [dorsal, nom] s'obre i es converteix; mai «undefined».
#  F) Una versió apartada amb codi amagat fa que la còpia no s'importi (la revisió de fitxers també la mira).
# Amb la versió 20261216 (2) aquesta prova falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, copy, tempfile
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

ROSTER = [{"d": 1, "n": "Porter Ú", "gk": True}, {"d": 5, "n": "Jugador Cinc", "gk": False}, {"d": 8, "n": "Jugador Vuit", "gk": False},
          {"d": 10, "n": "Jugador Deu", "gk": False}, {"d": 11, "n": "Jugador Onze", "gk": False}]
def A(i, e, d, a, **kw):
    x = {"i": i, "t": 120 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None,
         "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
    x.update(kw); return x
def P(acts, seq=None, done=True, upd=1797000100000, **kw):
    x = {"id": "P01", "uid": "uP01abc", "rival": "CH Prova", "date": "2026-11-07", "hora": "10:00", "durada": 30, "part": 2 if done else 1,
         "clock": {"acc": 3600 if done else 900, "start": None}, "gk": 1, "rgk": None, "rivals": [{"d": 4, "n": "Rival Quatre", "gk": False}],
         "acts": acts, "seq": seq if seq is not None else max([a["i"] for a in acts] or [0]), "squad": [1, 5, 8, 10], "comp": "Lliga", "jor": "5", "lloc": "Casa",
         "upd": upd, "done": done, "fv": 2, "noms": {"1": "Porter Ú", "5": "Jugador Cinc", "8": "Jugador Vuit", "10": "Jugador Deu"}}
    x.update(kw); return x
G5, G8, G10 = A(1, "N", 5, "G"), A(2, "N", 8, "G"), A(3, "N", 10, "G")
G8a11 = dict(G8, d=11)                       # el mateix gol (mateix número i hora real), corregit a l'11
LOCAL = P([G5, G8, G10])                     # aparell A: 3–0
COPIA = P([G5, G8a11], upd=1797000200000)    # aparell B, més nou: 2–0
def IX(mm):
    sc = [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "N"), sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "R")]
    return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": mm["upd"], "sc": sc, "date": mm["date"], "comp": "Lliga", "jor": "5", "lloc": "Casa", "done": mm["done"], "tr": 0}
def APP(ms, cur=None):
    return {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": cur, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1,
            "index": {mm["id"]: IX(mm) for mm in ms}}
def BK(*ms, app=None):
    return {"peligrograma": 1, "versio": "20261216", "creat": "2026-12-16T10:00:00.000Z", "app": app or {"roster": ROSTER, "team": "UE Sarrià", "durada": 30},
            "matches": {mm["id"]: mm for mm in ms}}
def SH(*ms):
    return {"handpulse": "share", "v": 1, "ver": "20261216", "at": "2026-12-16T10:00:00.000Z",
            "app": {"team": "UE Sarrià", "durada": 30, "roster": ROSTER, "rosterOld": [], "staff": [], "staffOld": [], "crests": {}, "index": {mm["id"]: IX(mm) for mm in ms}},
            "matches": list(ms)}
def init(app, ms):
    return ("window.__hpTest = true; window.print = () => {}; window.__blobs = []; try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch (e) {} " +
            "(function () { var o = URL.createObjectURL; URL.createObjectURL = function (b) { window.__blobs.push(b); return o.call(URL, b); }; })(); " +
            "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
            "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
OV = "() => { const o = document.getElementById('ov'); return o && !o.hidden ? { h: (o.querySelector('h2') || {}).textContent || '', t: o.textContent.replace(/\\s+/g, ' ') } : { h: '', t: '' }; }"
# el partit desat (IndexedDB o localStorage) i el que en diu l'índex
EST = """(id) => { const P = window.__peli, mm = P.matchOf(id), ix = P.app.index[id] || {};
  return mm ? { n: mm.acts.length, ds: mm.acts.filter(a => a.a === 'G' && a.e === 'N').map(a => a.d), alt: (mm.alt || []).length,
    altDs: (mm.alt || []).map(x => x.acts.filter(a => a.a === 'G' && a.e === 'N').map(a => a.d)), altFrom: (mm.alt || []).map(x => x.altFrom),
    ixAlt: ix.alt || 0, sc: ix.sc || null, rivals: mm.rivals } : null; }"""
def fitxer(obj):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8"); f.write(json.dumps(obj, ensure_ascii=False)); f.close(); return f.name

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(app, ms, dev="Galaxy Tab S4"):
            ctx = await b.new_context(**p.devices[dev]); await ctx.add_init_script(init(app, ms)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900)
            return ctx, pg
        async def recupera(pg, path):     # Còpia de seguretat > Recuperar una còpia
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
            await pg.evaluate("() => document.querySelector(\"#home [data-act='backup']\").click()"); await pg.wait_for_timeout(300)
            await pg.set_input_files("#bkfile", path); await pg.wait_for_timeout(300)
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkimport']\").click()"); await pg.wait_for_timeout(1300)
        async def clic(pg, sel):
            return await pg.evaluate("(s) => { const e = document.querySelector(s); if (!e) return false; e.click(); return true; }", sel)

        print("A) El cas de l'auditoria: 3–0 a l'aparell, 2–0 corregit a la còpia (més nova):")
        ctx, pg = await obre(APP([LOCAL]), [LOCAL])
        await recupera(pg, fitxer(BK(COPIA)))
        e = await pg.evaluate(EST, "P01")
        ok(e and e["ds"] == [5, 8, 10] and e["sc"] == [3, 0], "no es perd cap gol: queda el 3–0 amb el 5, el 8 i el 10 (%s)" % (e and e["ds"]))
        ok(e and e["alt"] == 1 and e["altDs"] == [[5, 11]] and e["altFrom"] == ["c"] and e["ixAlt"] == 1, "la còpia queda apartada com a segona versió (%s)" % (e and e["altDs"]))
        o = await pg.evaluate(OV)
        ok(o["h"] == "Còpia importada" and "dues versions" in o["t"] and "P01 contra CH Prova" in o["t"], "el resum ho avisa: %s" % o["t"][:150])
        ok(await pg.evaluate("() => !!document.querySelector(\"#ov [data-act='vershow'][data-v='P01']\")"), "el resum té el botó per triar-la")
        # la temporada compta només la que hi havia
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; window.__peli.openReport(); }"); await pg.wait_for_timeout(900)
        await pg.evaluate("() => { const b = [...document.querySelectorAll('#rep [data-act=\"rtab\"]')].find(x => x.dataset.v === 'jugadors'); if (b) b.click(); }"); await pg.wait_for_timeout(500)
        rt = await pg.evaluate("() => [...document.querySelectorAll('#rep table.rt tr')].map(r => r.textContent.replace(/\\s+/g, ' ').trim()).filter(t => /^\\d/.test(t))")
        ok(any(t.startswith("10Jugador Deu1") for t in rt) and any(t.startswith("8Jugador Vuit1") for t in rt) and not any("Onze" in t for t in rt), "a la temporada compta la que hi havia: el 10 amb el seu gol, i l'11 (de la versió apartada) no hi surt (%s)" % [t[:20] for t in rt])
        await pg.evaluate("() => { const c = document.querySelector('#rep [data-act=\"rclose\"]'); if (c) c.click(); }"); await pg.wait_for_timeout(300)
        # la llista de partits: «2 versions»; en tocar-lo, la finestra amb les dues
        await clic(pg, "#home [data-act='partits']"); await pg.wait_for_timeout(400)
        it = await pg.evaluate("() => { const b = document.querySelector(\"#ov .mitem[data-v='P01']\"); return b ? b.textContent.replace(/\\s+/g, ' ') : ''; }")
        ok("2 versions" in it, "la llista diu «2 versions» (%s)" % it[:90])
        await clic(pg, "#ov .mitem[data-v='P01']"); await pg.wait_for_timeout(500)
        v = await pg.evaluate("""() => ({ h: (document.querySelector('#ov h2') || {}).textContent || '', cards: [...document.querySelectorAll('#ov .vercard')].map(c => c.textContent.replace(/\\s+/g, ' ')),
          picks: document.querySelectorAll("#ov [data-act='verpick']").length })""")
        ok(v["h"].startswith("Dues versions del partit P01") and len(v["cards"]) == 2 and v["picks"] == 2, "la finestra ensenya les dues versions (%s)" % v["h"])
        c0, c1 = (v["cards"] + ["", ""])[:2]
        ok("3–0" in c0 and "3 accions" in c0 and "La que tenies" in c0, "la que tenies: 3–0 i 3 accions")
        ok("2–0" in c1 and "2 accions" in c1 and "d'una còpia" in c1, "la rebuda: 2–0, 2 accions, d'una còpia")
        ok("8 Jugador Vuit · Gol → 4′ · 11 Jugador Onze · Gol" in c1 and "10 Jugador Deu · Gol · només a la que tenies" in c1 and "1 corregida" in c1,
           "les diferències: el gol corregit (8 → 11) i el del 10, només a la que tenies (%s)" % c1[c1.find("Diferències"):][:200])
        await clic(pg, "#ov [data-act='verpick'][data-v='1']"); await pg.wait_for_timeout(700)
        e = await pg.evaluate(EST, "P01")
        r = await pg.evaluate("() => ({ m: window.__peli.m ? window.__peli.m.id : null, n: window.__peli.m ? window.__peli.m.acts.length : 0, toast: (document.getElementById('toast') || {}).textContent || '' })")
        ok(e and e["ds"] == [5, 11] and e["sc"] == [2, 0] and e["alt"] == 0 and e["ixAlt"] == 0, "triant la rebuda: 2–0 amb el 5 i l'11, i ja no hi ha cap versió apartada (%s)" % (e and e["ds"]))
        ok(r["m"] == "P01" and r["n"] == 2, "i s'obre el partit que havies tocat (%s)" % r["m"])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("A2) Quedar-se la que tenies:")
        ctx, pg = await obre(APP([LOCAL]), [LOCAL])
        await recupera(pg, fitxer(BK(COPIA)))
        await clic(pg, "#ov [data-act='vershow'][data-v='P01']"); await pg.wait_for_timeout(500)
        await clic(pg, "#ov [data-act='verpick'][data-v='0']"); await pg.wait_for_timeout(600)
        e = await pg.evaluate(EST, "P01"); o = await pg.evaluate(OV)
        ok(e and e["ds"] == [5, 8, 10] and e["alt"] == 0 and e["ixAlt"] == 0, "queda el 3–0 i la rebuda s'esborra")
        ok(not o["h"], "la finestra es tanca (ja no queda cap partit per triar)")
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("B) Altres casos de la còpia:")
        casos = [
            ("la continuació (la còpia té el mateix i més): s'actualitza sola", P([G5, G8]), P([G5, G8, G10, A(4, "R", 4, "G")], upd=1797000300000), [5, 8, 10], 0),
            ("una còpia més antiga (té menys accions i cap de nova): no toca res", P([G5, G8, G10]), P([G5, G8], upd=1797000000500), [5, 8, 10], 0),
            ("una acció desfeta després (la còpia, més antiga, encara la té): dues versions", P([G5, G8], seq=3), P([G5, G8, G10], upd=1797000000500), [5, 8], 1),
            ("la mateixa còpia (només canvia el que és d'aquest aparell): res", P([G5, dict(G8, x=1, star=1), G10]), P([G5, G8, G10], upd=1797000300000), [5, 8, 10], 0),
            ("dues continuacions diferents del mateix partit: dues versions", P([G5, G8, G10]), P([G5, G8, A(3, "N", 11, "G", w=1797000003500)], upd=1797000300000), [5, 8, 10], 1),
        ]
        for nom, loc, cop, ds, alt in casos:
            ctx, pg = await obre(APP([loc]), [loc])
            await recupera(pg, fitxer(BK(cop)))
            e = await pg.evaluate(EST, "P01")
            ok(e and e["ds"] == ds and e["alt"] == alt, "%s (%s, %d apartades)" % (nom, e and e["ds"], e and e["alt"]))
            if not pg._errs is None and pg._errs: ok(False, "errors: %s" % pg._errs)
            await ctx.close()
        # x i star (d'aquest aparell) es conserven en quedar-se la continuació
        loc = P([G5, dict(G8, x=1, star=1)]); cop = P([G5, G8, G10], upd=1797000300000)
        ctx, pg = await obre(APP([loc]), [loc])
        await recupera(pg, fitxer(BK(cop)))
        fl = await pg.evaluate("() => window.__peli.matchOf('P01').acts.map(a => [a.d, a.x || 0, a.star || 0])")
        ok(fl == [[5, 0, 0], [8, 1, 1], [10, 0, 0]], "la continuació conserva les accions ja passades al Registre i les destacades (%s)" % fl)
        await ctx.close()
        # el partit que s'està apuntant no es toca mai
        viu = P([G5, G8], done=False)
        ctx, pg = await obre(APP([viu], cur="P01"), [viu])
        await recupera(pg, fitxer(BK(P([G5, G8a11, G10], upd=1797000300000))))
        e = await pg.evaluate(EST, "P01"); o = await pg.evaluate(OV)
        ok(e and e["ds"] == [5, 8] and e["alt"] == 0, "el partit que s'està apuntant no es toca (%s)" % (e and e["ds"]))
        ok("no s'ha tocat" in o["t"], "i el resum ho diu: %s" % o["t"][:160])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("C) Partits compartits:")
        ctx, pg = await obre(APP([LOCAL]), [LOCAL])
        await pg.evaluate(CLOSE)
        await pg.evaluate("(o) => window.__peli.openShared(o)", SH(COPIA)); await pg.wait_for_timeout(700)
        await clic(pg, '#rep [data-act="vimport"]'); await pg.wait_for_timeout(800)
        e = await pg.evaluate(EST, "P01"); o = await pg.evaluate(OV)
        ok(e and e["ds"] == [5, 8, 10] and e["alt"] == 1 and e["altFrom"] == ["s"], "en desar-lo als propis, no es perd cap gol i el rebut queda apartat (%s)" % (e and e["altDs"]))
        ok(o["h"].startswith("Dues versions del partit P01") and "d'un partit compartit" in o["t"], "i s'obre la finestra per triar (%s)" % o["h"])
        # compartir no envia la versió apartada
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { window.__blobs = []; window.__peli.shareIds(['P01']); }"); await pg.wait_for_timeout(600)
        txt = await pg.evaluate("() => window.__blobs.length ? window.__blobs[window.__blobs.length - 1].text() : ''")
        d = json.loads(txt) if txt else {}
        mm0 = (d.get("matches") or [{}])[0]
        ok(d.get("handpulse") == "share" and "alt" not in mm0 and "alt" not in json.dumps(d.get("app", {}).get("index", {})) and len(mm0.get("acts", [])) == 3,
           "compartir-lo envia només la versió que compta, sense l'apartada")
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        # dos fitxers alhora amb versions diferents del mateix partit, en un aparell que no el té
        ctx, pg = await obre(APP([]), [])
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        async with pg.expect_file_chooser() as fc:
            await pg.evaluate("() => document.querySelector(\"#home [data-act='shopen']\").click()")
        await (await fc.value).set_files([fitxer(SH(LOCAL)), fitxer(SH(COPIA))]); await pg.wait_for_timeout(1000)
        vw = await pg.evaluate("() => ({ view: window.__peli.isView(), n: document.querySelectorAll('#rep [data-act=\"vimport\"]').length })")
        ok(vw["view"], "els dos fitxers s'obren junts")
        await clic(pg, '#rep [data-act="vimport"]'); await pg.wait_for_timeout(800)
        e = await pg.evaluate(EST, "P01"); ix = await pg.evaluate("() => Object.keys(window.__peli.app.index)")
        ok(ix == ["P01"] and e and e["ds"] == [5, 8, 10] and e["altDs"] == [[5, 11]], "es desa un sol partit, amb l'altra versió apartada per triar (%s · %s)" % (ix, e and e["altDs"]))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("D) Recuperar en un aparell net amb un partit sense acabar (2·F21):")
        mig = P([G5, G8], done=False)
        ctx, pg = await obre(APP([]), [])
        await recupera(pg, fitxer(BK(mig)))
        o = await pg.evaluate(OV)
        bt = await pg.evaluate("() => [...document.querySelectorAll('#ov button')].map(b => b.textContent.trim())")
        ok(o["h"] == "Còpia importada" and "P01 contra CH Prova: està sense acabar" in o["t"], "el resum diu que el P01 està sense acabar (%s)" % o["t"][:120])
        ok("Continua P01" in bt and "Revisa la importació" in bt, "i ofereix «Continua P01» i «Revisa la importació», no «Partit nou» (%s)" % bt)
        await clic(pg, "#ov [data-act='open'][data-v='P01']"); await pg.wait_for_timeout(700)
        r = await pg.evaluate("() => ({ m: window.__peli.m ? window.__peli.m.id : null, ov: !document.getElementById('ov').hidden, qui: document.querySelectorAll(\"#qui [data-act='player']\").length })")
        ok(r["m"] == "P01" and r["qui"] > 0, "«Continua P01» obre el partit per continuar apuntant (%s)" % r)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("E) Formats antics (3·A6): la llista del rival com a [dorsal, nom]:")
        vell = P([G5, A(2, "R", 4, "G")], rivals=[[4, "Rival Quatre"], [12, "Porter Rival", 1]])
        ctx, pg = await obre(APP([]), [])
        await recupera(pg, fitxer(BK(vell)))
        e = await pg.evaluate(EST, "P01")
        ok(e and e["rivals"] == [{"d": 4, "n": "Rival Quatre"}, {"d": 12, "n": "Porter Rival", "gk": True}], "la còpia s'importa i la llista passa al format d'ara (%s)" % (e and e["rivals"]))
        await pg.evaluate(CLOSE); await ctx.close()
        ctx, pg = await obre(APP([]), [])
        await pg.evaluate(CLOSE)
        await pg.evaluate("(o) => window.__peli.openShared(o)", SH(vell)); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("() => window.__peli.isView()"), "un partit compartit amb el format antic també s'obre")
        await ctx.close()
        # a l'aparell (dades d'abans de la revisió): es converteix en llegir-lo i la pantalla d'apuntar ensenya els noms
        vell2 = P([G5], done=False, rivals=[[4, "Rival Quatre"], [12, "Porter Rival", 1]]); del vell2["fv"]
        ctx, pg = await obre(dict(APP([vell2], cur="P01"), fv=1, fvM=None), [vell2])
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
        rv = await pg.evaluate("() => window.__peli.m ? window.__peli.m.rivals : null")
        ok(rv == [{"d": 4, "n": "Rival Quatre"}, {"d": 12, "n": "Porter Rival", "gk": True}], "les dades de l'aparell també es converteixen (%s)" % rv)
        await clic(pg, "#qui [data-act='rival'], #qui [data-act='rivalpad'], [data-act='rivals']"); await pg.wait_for_timeout(300)
        und = await pg.evaluate("() => document.body.innerText.indexOf('undefined')")
        ok(und < 0, "enlloc surt «undefined»")
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("F) Una versió apartada manipulada:")
        dol = copy.deepcopy(LOCAL); alt = copy.deepcopy(COPIA); alt["acts"][0]["d"] = '"><img data-xss="1" src="x" onerror="window.__xss=1">'; alt["altFrom"] = "c"; dol["alt"] = [alt]
        ctx, pg = await obre(APP([]), [])
        await recupera(pg, fitxer(BK(dol)))
        r = await pg.evaluate("() => ({ ix: Object.keys(window.__peli.app.index), msg: (document.getElementById('bkmsg') || {}).textContent || '', xss: window.__xss || 0 })")
        o = await pg.evaluate(OV)
        ok(r["ix"] == [] and r["xss"] == 0 and ("no s'ha importat res" in r["msg"] or "no s'ha importat res" in o["t"]), "la còpia no s'importa (%s)" % (r["msg"] or o["t"])[:120])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
