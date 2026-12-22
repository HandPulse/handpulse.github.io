# Amb un jugador triat a l'informe, «PDF» fa la fitxa d'aquell jugador, no l'informe de l'equip (detectat pels usuaris, 22/12/2026).
# Comprova: el partit, la temporada i l'entrenament; triat al desplegable o tocant el seu nom; també des de «Mapes» (que són els seus); amb
# «Tot l'equip», l'informe de sempre. La fitxa: la capçalera a tota l'amplada, tots els partits als gràfics de l'evolució (també amb 26), cada
# secció en una pàgina, i els porters amb els seus mapes. Als entrenaments, el porter amb les seves aturades. Un dorsal que aquell dia portava
# un jugador que ja no hi és no es pot triar. La comparació amb un altre jugador només surt al PDF si l'entrenador l'ha triada (no la que proposa
# l'app). I la nota de l'entrenador: el primer toc a «PDF» funciona i la nota hi surt; dos PDF seguits, bé.
# Amb la versió 20261221 (1), falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from datetime import date, timedelta
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
SEL = "([i, v]) => { const s = document.getElementById(i); if (!s) return null; s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); return s.value; }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
PDF = """() => { const P = document.getElementById('print'); return { doc: document.title, txt: P.textContent.replace(/\\s+/g, ' '),
  t: [...P.querySelectorAll('.pp')].map(s => ((s.querySelector('.ptitle, .fxh b') || {}).textContent || '').trim()), sub: (P.querySelector('.fxh > span') || {}).textContent || '',
  k: [...P.querySelectorAll('.pgfx .repcard')].map(c => [((c.querySelector('h3') || {}).textContent || '').trim(), [...c.querySelectorAll('.pkpis > *')].map(x => [x.querySelector('span').textContent.trim(), x.querySelector('b').textContent.trim()])]) }; }"""
REAL = {"ipad": (644, 881), "chrome": (726, 1054)}   # la mida útil d'una pàgina A4 (com a test_pdf_ipad.py)

# una temporada llarga: 26 partits (els 8 de sempre, repetits amb altres dates)
def llarga(n):
    out = []
    for k in range(n):
        mm = json.loads(json.dumps(MS[k % 8])); mm["id"] = "P%02d" % (k + 1); mm["jor"] = str(k + 1); mm["date"] = (date(2026, 9, 2) + timedelta(days=4 * k)).isoformat(); out.append(mm)
    return out
def init_de(ms):
    ix = {mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 1, "sc": [20, 20], "date": mm["date"], "comp": mm["comp"], "jor": mm["jor"], "lloc": mm["lloc"], "done": True, "tr": 0} for mm in ms}
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app_json(index=ix, diagQ=0))) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")

# un partit del 3/10 en què el 5 era un jugador que ja no hi és; ara el 5 és l'Alta Nova
def A(i, d, a): return {"i": i, "t": 100 * i, "p": 1, "e": "N", "d": d, "a": a, "z": "9C", "k": None, "g": 5, "s": None, "gk": 1, "rgk": None, "x": 0}
def P(mid, dt, noms, acts): return {"id": mid, "uid": "u" + mid, "rival": "CH Prova", "date": dt, "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": None, "rivals": [],
                                    "acts": acts, "seq": len(acts), "squad": [1, 5, 7], "comp": "Lliga", "jor": "1", "lloc": "Casa", "upd": 5, "done": True, "fv": 2, "noms": noms}
VELL = [P("P01", "2026-10-03", {"1": "Porter U", "5": "Jugador E", "7": "Pol Martí"}, [A(1, 5, "G"), A(2, 5, "G"), A(3, 7, "G")]),
        P("P02", "2026-11-07", {"1": "Porter U", "5": "Alta Nova", "7": "Pol Martí"}, [A(1, 5, "G"), A(2, 7, "G")])]

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        async def obre(ini, temporada=True, **opt):
            opt.setdefault("viewport", {"width": 390, "height": 844})
            ctx = await b.new_context(**opt); await ctx.add_init_script(ini); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate("() => { window.__np = 0; window.print = () => { window.__np++; }; }"); await pg.evaluate(CLOSE)
            if temporada: await pg.evaluate("() => document.querySelector(\"#home [data-act='seasonrep']\").click()"); await pg.wait_for_timeout(600)
            return ctx, pg
        async def tria(pg, i, v): r = await pg.evaluate(SEL, [i, v]); await pg.wait_for_timeout(450); return r
        async def acaba(pg): await pg.evaluate("() => window.dispatchEvent(new Event('afterprint'))"); await pg.wait_for_timeout(120)
        async def pdf(pg, act="rprint"):
            await pg.evaluate(TAP, "#rep [data-act='%s']" % act); await pg.wait_for_timeout(700); r = await pg.evaluate(PDF); await acaba(pg); return r
        val = lambda r, card, nom: next((dict(k).get(nom) for h, k in r["k"] if h.startswith(card)), None)
        seva = lambda r, nm: r["doc"] == "Fitxa " + nm and len(r["t"]) >= 1 and all(nm in t for t in r["t"]) and "Informe del" not in r["txt"] and "Informe de la" not in r["txt"]

        print("A) L'informe d'un partit, amb un jugador triat al desplegable")
        POSI = {1: "POR", 3: "LE", 5: "LE", 7: "CE", 9: "CE", 11: "LE"}
        ctx, pg = await obre(init_script(diagQ=0, roster=[dict(x, pos=POSI[x["d"]]) for x in ROSTER]))
        await tria(pg, "repsel", "P01"); await tria(pg, "repjug", "7")
        r = await pdf(pg)
        ok(seva(r, "7 Jugador 7"), "«PDF» fa la seva fitxa: %s · %s" % (r["doc"], r["t"]))
        ok("Partit contra BM Costa Nova · 06/09" in r["sub"] and val(r, "7 Jugador 7", "Gols") == str(goals_of(7, ["P01"])), "la d'aquell partit, amb els seus gols (%s · %s gols)" % (r["sub"], val(r, "7 Jugador 7", "Gols")))
        g, n = goals_of(7, ["P01"]), sum(1 for x in MS[0]["acts"] if x["e"] == "N" and x["d"] == 7 and x["a"] in ("G", "A", "F", "P", "B"))
        ok("Mapes: 7 Jugador 7" in r["t"] and "Llançaments %d/%d" % (g, n) in r["txt"], "amb els seus mapes (%d/%d)" % (g, n))
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='mapes']"); await pg.wait_for_timeout(250)
        r2 = await pdf(pg); r3 = await pg.evaluate("() => window.__peli.rep.tab")
        ok(seva(r2, "7 Jugador 7") and r2["t"] == r["t"] and r3 == "mapes", "des de la pestanya «Mapes», també")
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='jugador']"); await pg.wait_for_timeout(250)
        r2 = await pdf(pg, "pprint")
        ok(r2["t"] == r["t"] and r2["doc"] == r["doc"], "«PDF de la fitxa» fa el mateix")
        pro = await pg.evaluate("() => (document.getElementById('pcmpsel') || {}).value")
        ok(pro == "9" and not any(t.startswith("Comparació") for t in r["t"]), "a la pantalla l'app proposa comparar-lo amb el %s; al PDF no surt cap altre jugador" % pro)
        await tria(pg, "pcmpsel", "3"); r2 = await pdf(pg)
        ok(r2["t"][-1] == "Comparació: 7 Jugador 7 · 3 Jugador 3" and r2["t"][:-1] == r["t"], "si l'entrenador tria amb qui comparar-lo, sí: %s" % r2["t"][-1])
        await tria(pg, "pcmpsel", "")
        await tria(pg, "repjug", "")
        r = await pdf(pg)
        ok(r["doc"].startswith("Informe P01") and r["t"][0].startswith("Informe del partit") and len(r["t"]) >= 5, "amb «Tot l'equip», l'informe de sempre: %s, %d seccions" % (r["doc"], len(r["t"])))

        print("B) La temporada: un jugador de camp i el porter")
        await tria(pg, "repsel", "TEMP"); await tria(pg, "repjug", "7"); r = await pdf(pg)
        ok(seva(r, "7 Jugador 7") and "Temporada" in r["sub"] and val(r, "7 Jugador 7", "Gols") == str(goals_of(7)), "el 7: %s · %s gols" % (r["sub"], val(r, "7 Jugador 7", "Gols")))
        await tria(pg, "repjug", "1"); r = await pdf(pg)
        at = sum(1 for mm in MS for x in mm["acts"] if x["e"] == "R" and x["a"] == "A"); gr = sum(1 for mm in MS for x in mm["acts"] if x["e"] == "R" and x["a"] == "G")
        ok(seva(r, "1 Porter Únic") and val(r, "Com a porter", "Aturades") == str(at) and val(r, "Com a porter", "Gols rebuts") == str(gr), "el porter: %s aturades i %s gols rebuts" % (val(r, "Com a porter", "Aturades"), val(r, "Com a porter", "Gols rebuts")))
        ok(any(t.startswith("Mapes: 1 Porter Únic") for t in r["t"]) and "%d/%d" % (at, at + gr) in r["txt"], "amb els mapes d'on li xuten i on l'encerten (%d/%d)" % (at, at + gr))
        flt = await pg.evaluate("() => [window.__peli.rep.f.jug, window.__peli.rep.f.por]")
        ok(flt == ["", "1"], "i a la pantalla, els mapes filtrats pel porter (%s)" % flt)

        print("C) Triat tocant el seu nom a la taula de jugadors")
        await tria(pg, "repjug", ""); await tria(pg, "repsel", "P01")
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='jugadors']"); await pg.wait_for_timeout(300)
        await pg.evaluate(TAP, "#rep [data-act='pfitxa'][data-v='9']"); await pg.wait_for_timeout(300)
        r = await pdf(pg); d = await pg.evaluate("() => document.getElementById('repjug').value")
        ok(d == "9" and seva(r, "9 Jugador 9"), "al desplegable hi ha el %s i el PDF és el seu: %s" % (d, r["doc"]))
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='mapes']"); await pg.wait_for_timeout(300)
        d = await pg.evaluate("() => (document.getElementById('mf_jug') || {}).value")
        ok(d == "9", "la pestanya «Mapes» és la seva, no la de tot l'equip (%s)" % repr(d))
        riv = await pg.evaluate("() => [...document.getElementById('repsel').options].map(o => o.value).filter(v => /^RIV:/.test(v))[0]")
        await tria(pg, "repsel", riv); r = await pdf(pg)
        ok(r["t"] and r["t"][0].startswith("Fitxa del rival"), "a la fitxa del rival, el PDF del rival (%s)" % r["t"][:1])
        await tria(pg, "repsel", "P01"); st = await pg.evaluate("() => [window.__peli.rep.pj, window.__peli.rep.f.jug, document.getElementById('repjug').value]"); r = await pdf(pg)
        ok(st == ["", "", ""] and r["t"][0].startswith("Informe del partit"), "i en tornar al partit, tot l'equip i els mapes sense filtre (%s)" % st)
        await ctx.close()

        print("D) La fitxa en paper: la capçalera a tota l'amplada, tots els partits als gràfics i cada secció en una pàgina")
        for mode in ("chrome", "ipad"):
            for n, ini in ((8, init_script(diagQ=0)), (26, init_de(llarga(26)))):
                for d in ("7", "1"):
                    ctx, pg = await obre(ini, viewport={"width": 1024, "height": 748})
                    if mode == "ipad": await pg.evaluate("() => document.documentElement.classList.add('ios')")
                    await tria(pg, "repjug", d); await pg.evaluate(TAP, "#rep [data-act='rprint']"); await pg.wait_for_timeout(1000)
                    pgm = await pg.evaluate("() => document.getElementById('print').getAttribute('data-pg')") or "0x0"
                    W, H = map(int, pgm.split("x")); W0, H0 = REAL[mode]; Hp = H0 * max(W, 1) / W0
                    await pg.set_viewport_size({"width": max(W, 320), "height": 1000}); await pg.emulate_media(media="print"); await pg.wait_for_timeout(300)
                    m = await pg.evaluate("""() => { const P = document.getElementById('print'), hd = P.querySelector('.fxh'), pw = P.getBoundingClientRect(), g = l => [...P.querySelectorAll('svg.evo')].filter(s => s.getAttribute('aria-label') === l);
                      const talla = [...P.querySelectorAll('svg.evo, table.rt, .rcourt, .rgoal')].filter(s => { const c = s.closest('.repcard'); return c && s.getBoundingClientRect().right > c.getBoundingClientRect().right + 1; }).length;
                      return { hw: hd ? Math.round(100 * hd.getBoundingClientRect().width / hd.closest('.pp').getBoundingClientRect().width) : 0, gols: g('Gols per partit').reduce((n, s) => n + s.querySelectorAll('rect').length, 0),
                        bal: g('Balanç per partit').reduce((n, s) => n + s.querySelectorAll('rect').length, 0), talla: talla,
                        alt: [...P.querySelectorAll(':scope > .pp')].map(s => { const r = s.getBoundingClientRect(); return Math.round([...s.querySelectorAll('*')].reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), r.bottom) - r.top); }) }; }""")
                    ok(m["hw"] >= 97 and m["gols"] == n and m["bal"] == n and m["talla"] == 0 and all(h <= Hp for h in m["alt"]),
                       "%s, %d partits, el %s: capçalera %d %%, %d i %d partits als gràfics, %d blocs tallats, %d seccions (la més alta, %d de %d px)" % (mode, n, d, m["hw"], m["gols"], m["bal"], m["talla"], len(m["alt"]), max(m["alt"] or [0]), Hp))
                    await ctx.close()

        print("E) Un entrenament: un jugador i els porters")
        ros = [{"d": d, "n": "J%d" % d, "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
        ap = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ros, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 99, "diagQ": 0}
        ctx, pg = await obre("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(ap)) + "); }", False, viewport={"width": 1194, "height": 834})
        await pg.evaluate(TAP, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
        await pg.evaluate(TAP, '[data-act="sqall"]'); await pg.evaluate(TAP, '[data-act="trstart"]'); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=trok]') || document.querySelector('#ov [data-act=close]'); if (c) c.click(); }"); await pg.wait_for_timeout(300)
        for sel, res in (('#qui [data-act="player"][data-v="2"]', 'G:5'), ('[data-act="rplayer"][data-v="5"]', 'G:5'), ('#qui [data-act="player"][data-v="2"]', 'A:5')):
            for x in (sel, '[data-act="ptype"][data-v="LL"]', '[data-act="zone"][data-v="9C"]', '[data-act="gres"][data-v="%s"]' % res): await pg.evaluate(TAP, x)
            await pg.wait_for_timeout(250); await pg.evaluate("() => { const x = document.querySelector('[data-act=rebot]'); if (x) x.click(); }"); await pg.wait_for_timeout(150)
        ac = await pg.evaluate("() => window.__peli.m.acts.filter(a => a.a === 'G' || a.a === 'A').map(a => [a.e, a.d, a.a, a.e === 'N' ? a.rgk : a.gk])")   # qui llança, què passa i quin porter
        await pg.evaluate(TAP, '[data-act="report"]'); await pg.wait_for_timeout(600)
        await tria(pg, "repjug", "2"); r = await pdf(pg)
        ok(seva(r, "2 J2") and "Entrenament" in r["sub"] and val(r, "2 J2", "Llançaments") == "2", "el 2: %s · %s · %s llançaments" % (r["doc"], r["sub"], val(r, "2 J2", "Llançaments")))
        for g in (1, 12):
            a, n = sum(1 for x in ac if x[3] == g and x[2] == "A"), sum(1 for x in ac if x[3] == g)
            await tria(pg, "repjug", str(g)); r = await pdf(pg)
            pt = await pg.evaluate("() => { const c = [...document.querySelectorAll('#rep .repcard')].find(c => /^Com a porter/.test((c.querySelector('h3') || {}).textContent || '')); return c ? [...c.querySelectorAll('.pkpis b')].map(x => x.textContent) : []; }")
            ok(n > 0 and pt[:3] == [str(a), str(n - a), str(n)] and val(r, "Com a porter", "Aturades") == str(a) and val(r, "Com a porter", "Llançaments rebuts") == str(n) and any(t.startswith("Mapes") for t in r["t"]),
               "el porter %d: %s de %s, a la pantalla i al PDF, amb els mapes (%s)" % (g, val(r, "Com a porter", "Aturades"), val(r, "Com a porter", "Llançaments rebuts"), pt[:3]))
        await tria(pg, "repjug", ""); r = await pdf(pg)
        ok(r["t"] and r["t"][0].startswith("Resum:") and any("Equip B" in t for t in r["t"]), "amb «Tot l'equip», l'informe de l'entrenament (%d seccions)" % len(r["t"]))
        await ctx.close()

        print("F) Un dorsal que aquell dia portava un jugador que ja no hi és")
        ap = app_json(index={mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": "Lliga", "jor": "1", "lloc": "Casa", "done": True, "tr": 0, "sc": [2, 0]} for mm in VELL}, diagQ=0, fv=2,
                      roster=[{"d": 1, "n": "Porter U", "gk": True}, {"d": 5, "n": "Alta Nova", "gk": False}, {"d": 7, "n": "Pol Martí", "gk": False}], rosterOld=[{"d": 5, "n": "Jugador E", "gk": False}])
        ctx, pg = await obre("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(ap)) + "); " +
                             "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in VELL) + "}")
        await tria(pg, "repjug", "5"); r = await pdf(pg)
        ok(seva(r, "5 Alta Nova") and val(r, "5 Alta Nova", "Gols") == "1", "a la temporada, l'Alta Nova amb el seu gol (%s)" % val(r, "5 Alta Nova", "Gols"))
        await tria(pg, "repsel", "P01")
        o = await pg.evaluate("() => ({ ops: [...document.getElementById('repjug').options].map(o => o.textContent), v: document.getElementById('repjug').value })"); r = await pdf(pg)
        ok(o["v"] == "" and not any("Alta Nova" in x for x in o["ops"]) and any("Pol Martí" in x for x in o["ops"]) and "Alta Nova" not in r["txt"] and "Jugador E" in r["txt"],
           "al partit del 3/10 no surt al desplegable (els gols del 5 són del Jugador E): %s" % o["ops"])
        await tria(pg, "repsel", "P02"); r = await tria(pg, "repjug", "5")
        ok(r == "5", "al del 7/11, sí")
        await ctx.close()

        print("G) La nota de l'entrenador i dos PDF seguits, amb tocs de debò")
        for nom, opt in (("ordinador", {"viewport": {"width": 1280, "height": 900}}), ("mòbil", {"viewport": {"width": 390, "height": 844}, "has_touch": True, "is_mobile": True})):
            ctx, pg = await obre(init_script(diagQ=0), **opt)
            await pg.evaluate("() => { window.__np = 0; window.print = () => { window.__np++; }; }")
            await tria(pg, "repsel", "P01"); await tria(pg, "repjug", "7")
            for k, nota in enumerate(("Molt bona defensa", " i millor atac")):
                await pg.click("#fxnote"); await pg.keyboard.press("End"); await pg.keyboard.type(nota); await pg.wait_for_timeout(60)
                bt = pg.locator("#rep [data-act='rprint']").first; await bt.scroll_into_view_if_needed(); bx = await bt.bounding_box(); x, y = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
                await (pg.touchscreen.tap(x, y) if nom == "mòbil" else pg.mouse.click(x, y)); await pg.wait_for_timeout(1700)
                r = await pg.evaluate(PDF); np = await pg.evaluate("() => window.__np")
                ok(np == k + 1 and ("Molt bona defensa" + (nota if k else "")) in r["txt"], "%s, PDF %d: surt al primer toc, amb la nota (%d impressions, %d seccions)" % (nom, k + 1, np, len(r["t"])))
                if nom == "ordinador": await acaba(pg)
            if nom == "mòbil":   # un altre PDF tot seguit, sense tocar res més: el toc que recull el PDF d'abans no pot recollir el nou
                bx = await pg.locator("#rep [data-act='rprint']").first.bounding_box()
                await pg.touchscreen.tap(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2); await pg.wait_for_timeout(1000)
                r = await pg.evaluate(PDF); np = await pg.evaluate("() => window.__np")
                ok(np == 3 and seva(r, "7 Jugador 7"), "mòbil, un tercer PDF sense tocar res més: no surt en blanc (%d seccions)" % len(r["t"]))
            c = await pg.evaluate("() => ({ taula: [...document.querySelectorAll('#rep td.nt')].map(x => x.textContent).join('|'), desat: (window.__peli.matchOf('P01').pn || {})['7'] })")
            ok(c["taula"] == "Molt bona defensa i millor atac" and c["desat"] == "Molt bona defensa i millor atac", "la nota queda desada i surt a la taula de la fitxa (%s)" % c["taula"])
            await ctx.close()
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
