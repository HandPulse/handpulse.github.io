# Mapes de l'informe: filtres de situació (igualtat, superioritat i inferioritat nostres) i de defensa (la del rival al nostre atac, la nostra a l'atac del rival), a la pantalla, al PDF, a la temporada i al mòbil
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
def partit(pid, date, acts):
    acts = sorted(acts, key=lambda x: x["t"])
    for i, x in enumerate(acts): x["i"] = i + 1
    return {"id": pid, "rival": "CH Sant Esteve", "date": date, "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": 16, "rivals": [], "acts": acts,
            "seq": len(acts), "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "1", "lloc": "Casa", "upd": 1, "done": True}
def tir(e, t, a, d, **kw):
    x = {"e": e, "d": d, "a": a, "p": 1 if t < 1800 else 2, "t": t, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    x.update(kw); return x
# P01: el nostre 2′ als 600 s (inferioritat fins als 720) i el del rival als 1200 s (superioritat fins als 1320)
A1 = ([tir("N", t, a, 7, df="6:0") for t, a in ((100, "G"), (150, "A"), (200, "G"), (250, "A"))] +                     # igualtat, contra la 6:0
      [tir("N", 610, "G", 9, df="6:0"), tir("N", 650, "A", 9, df="6:0")] +                                               # inferioritat nostra
      [tir("N", t, a, 5, df="5:1") for t, a in ((1210, "G"), (1250, "G"), (1290, "F"))] +                                # superioritat nostra, contra la 5:1
      [tir("N", 1500, "G", 3, df="5:1", z=None, ty="CD")] +                                                              # contraatac: no compta per a la defensa
      [tir("N", 1600, "G", 11)] +                                                                                        # sense defensa indicada
      [tir("R", 300, "G", 4, dfN="6:0"), tir("R", 350, "A", 5, dfN="6:0"), tir("R", 630, "G", 6, dfN="6:0"), tir("R", 1230, "G", 7, dfN="3:2:1")] +
      [{"e": "N", "d": 5, "a": "2M", "p": 1, "t": 600, "k": None, "z": None, "g": None, "s": None, "gk": 1, "rgk": 16},
       {"e": "R", "d": 4, "a": "2M", "p": 1, "t": 1200, "k": None, "z": None, "g": None, "s": None, "gk": 1, "rgk": 16}])
# P02: sense exclusions; un gol als 610 s és d'igualtat (les exclusions són de cada partit)
A2 = [tir("N", 610, "G", 7, df="6:0"), tir("R", 700, "A", 4, dfN="6:0")]
MS[:] = [partit("P01", "2026-09-06", A1), partit("P02", "2026-09-13", A2)]
IDX.clear()
for mm in MS: IDX[mm["id"]] = {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 1, "sc": [0, 0], "date": mm["date"], "comp": mm["comp"], "jor": mm["jor"], "lloc": mm["lloc"], "done": True, "tr": 0}
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        async def obre(sel):
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(400)
            await pg.evaluate("(v) => { const s = document.getElementById('repsel'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", sel); await pg.wait_for_timeout(300)
            await pg.evaluate("() => document.querySelector(\"#rep [data-act='rtab'][data-v='mapes']\").click()"); await pg.wait_for_timeout(300)
        async def tria(k, v):
            await pg.evaluate("([k, v]) => { const s = document.getElementById('mf_' + k); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", [k, v]); await pg.wait_for_timeout(250)
        opts = "(k) => { const s = document.getElementById('mf_' + k); return s ? [...s.options].map(o => o.textContent) : null; }"
        zona = "() => { const a = document.querySelector('#rep [data-k=\"map:att:9C\"]'), d = document.querySelector('#rep [data-k=\"map:def:9C\"]'); return [a ? a.getAttribute('data-v') : null, d ? d.getAttribute('data-v') : null]; }"
        nota = "() => { const n = document.querySelector('#rep .mapf .mfn'); return n ? n.textContent : ''; }"
        await obre("P01")
        # 1) els filtres nous, amb les opcions que hi ha al partit
        ok(await pg.evaluate(opts, "sit") == ["Totes", "Igualtat", "Superioritat nostra", "Inferioritat nostra"], "situació: %s" % await pg.evaluate(opts, "sit"))
        ok(await pg.evaluate(opts, "dfr") == ["Totes", "6:0", "5:1", "Sense indicar"], "defensa del rival: %s" % await pg.evaluate(opts, "dfr"))
        ok(await pg.evaluate(opts, "dfn") == ["Totes", "6:0", "3:2:1"], "la nostra defensa: %s" % await pg.evaluate(opts, "dfn"))
        ok(await pg.evaluate(zona) == ["6/10", "3/4"] and await pg.evaluate(nota) == "", "sense filtres: %s, sense nota" % await pg.evaluate(zona))
        # 2) la situació: superioritat, inferioritat i igualtat nostres, als dos mapes
        await tria("sit", "sup")
        ok(await pg.evaluate(zona) == ["2/3", "1/1"] and await pg.evaluate(nota) == "Amb aquests filtres: 3 llançaments nostres i 1 del rival.", "superioritat: %s · %s" % (await pg.evaluate(zona), await pg.evaluate(nota)))
        await tria("sit", "inf")
        ok(await pg.evaluate(zona) == ["1/2", "1/1"], "inferioritat: %s" % await pg.evaluate(zona))
        await tria("sit", "eq")
        ok(await pg.evaluate(zona) == ["3/5", "1/2"] and "6 llançaments nostres i 2 del rival" in await pg.evaluate(nota), "igualtat: %s · %s" % (await pg.evaluate(zona), await pg.evaluate(nota)))
        await tria("sit", "")
        # 3) la defensa del rival (el nostre atac) i la nostra (l'atac del rival): només l'atac posicional
        await tria("dfr", "5:1")
        n = await pg.evaluate(nota)
        ok(await pg.evaluate(zona) == ["2/3", "3/4"] and n.startswith("Amb aquests filtres: 3 llançaments nostres i 4 del rival.") and "només compta l'atac posicional" in n, "contra la 5:1: %s · %s" % (await pg.evaluate(zona), n))
        await tria("dfr", "6:0")
        ok(await pg.evaluate(zona) == ["3/6", "3/4"], "contra la 6:0: %s" % await pg.evaluate(zona))
        await tria("dfr", "-")
        ok(await pg.evaluate(zona) == ["1/1", "3/4"], "sense defensa indicada: %s" % await pg.evaluate(zona))
        await tria("dfr", ""); await tria("dfn", "3:2:1")
        ok(await pg.evaluate(zona) == ["6/10", "1/1"], "la nostra 3:2:1: %s" % await pg.evaluate(zona))
        # 4) combinats, i al PDF
        await tria("dfn", ""); await tria("sit", "sup"); await tria("dfr", "5:1")
        ok(await pg.evaluate(zona) == ["2/3", "1/1"], "superioritat i 5:1: %s" % await pg.evaluate(zona))
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(500)
        pn = await pg.evaluate("() => [...document.querySelectorAll('#print .pnote')].map(x => x.textContent).find(t => t.startsWith('Mapes')) || ''")
        ok(pn.startswith("Mapes: Tot el partit · Situació: Superioritat nostra · Defensa del rival: 5:1. Amb aquests filtres: 3 llançaments nostres i 1 del rival."), "PDF: «%s»" % pn[:150])
        pz = await pg.evaluate("() => { const a = document.querySelector('#print [data-k=\"map:att:9C\"]'); return a ? a.getAttribute('data-v') : null; }")
        ok(pz == "2/3", "els mapes del PDF també: %s" % pz)
        await pg.evaluate("() => { const x = document.querySelector(\"#print [data-act='pclose'], [data-act='endprint']\"); if (x) x.click(); }")
        # 5) la temporada: les exclusions de cada partit (el gol del P02 als 610 s és d'igualtat)
        await pg.evaluate("(v) => { const s = document.getElementById('repsel'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", "TEMP"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rtab'][data-v='mapes']\").click()"); await pg.wait_for_timeout(300)
        await tria("dfr", ""); await tria("sit", "inf")
        ok(await pg.evaluate(zona) == ["1/2", "1/1"], "temporada, inferioritat: %s" % await pg.evaluate(zona))
        await tria("sit", "eq")
        ok(await pg.evaluate(zona) == ["4/6", "1/3"], "temporada, igualtat: %s" % await pg.evaluate(zona))
        # 6) en tornar a obrir l'informe, sense filtres de situació ni de defensa
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rclose']\").click()"); await pg.wait_for_timeout(200)
        await obre("P01")
        v = await pg.evaluate("() => ['sit', 'dfr', 'dfn'].map(k => document.getElementById('mf_' + k).value)")
        ok(v == ["", "", ""] and await pg.evaluate(zona) == ["6/10", "3/4"], "en tornar a obrir, sense filtres: %s" % v)
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        # 7) en castellà; i al mòbil (390 px), sense sortir de la pantalla
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True); await ctx.add_init_script(init_script("es"))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await obre("P01")
        lb = await pg.evaluate("() => [...document.querySelectorAll('#rep .mapf label')].map(x => x.textContent)")
        ok(lb[-3:] == ["Situación", "Defensa del rival", "Nuestra defensa"] and await pg.evaluate(opts, "sit") == ["Todas", "Igualdad", "Nuestra superioridad", "Nuestra inferioridad"], "en castellà: %s" % lb)
        await tria("sit", "sup")
        ok(await pg.evaluate(nota) == "Con estos filtros: 3 lanzamientos nuestros y 1 del rival.", "nota en castellà: %s" % await pg.evaluate(nota))
        w = await pg.evaluate("() => { const c = document.querySelector('#rep .mapf'), r = c.getBoundingClientRect(); return [Math.round(r.right), [...c.querySelectorAll('select')].every(s => s.getBoundingClientRect().right <= r.right + 1), document.documentElement.scrollWidth]; }")
        ok(w[0] <= 390 and w[1] and w[2] <= 391, "al mòbil, cap filtre surt de la pantalla: %s" % w)
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
