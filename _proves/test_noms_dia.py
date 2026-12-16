# El nom del dia dels jugadors que ja no hi són (auditoria conjunta, pas 4; auditoria 2, F04). Decisió del 16/12/2026: els que
# continuen a l'equip surten com fins ara (dorsal i nom d'ara); un jugador que ja no és a la plantilla surt a l'informe d'aquell partit,
# al PDF i al CSV amb el seu nom, encara que ara un altre porti el seu dorsal, i sense fitxa; a la temporada, les seves accions compten
# per al total de l'equip però no se sumen a la fila de qui porta ara el seu dorsal.
# També: les notes de l'entrenador i les correccions des de l'acta desen el partit tal com és (abans hi escrivien la còpia de l'informe,
# amb els dorsals d'ara). Amb la versió 20261216 (2) aquesta prova falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, csv, io
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

ROSTER = [{"d": 1, "n": "Porter U", "gk": True}, {"d": 5, "n": "Alta Nova", "gk": False}, {"d": 7, "n": "Pol Martí", "gk": False}, {"d": 10, "n": "Marc Roig", "gk": False}]
OLD = [{"d": 5, "n": "Jugador E", "gk": False}]
def A(i, e, d, a, t=None):
    return {"i": i, "t": t if t is not None else 100 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None,
            "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
def P(mid, date, jor, noms, squad, acts):
    return {"id": mid, "uid": "u" + mid, "rival": "CH Prova", "date": date, "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": None,
            "rivals": [{"d": 4, "n": "Rival Quatre"}], "acts": acts, "seq": len(acts), "squad": squad, "comp": "Lliga", "jor": jor, "lloc": "Casa", "upd": 5, "done": True,
            "fv": 2, "noms": noms}
# el 3/10, el 5 era el Jugador E (ja no hi és) i el Marc portava el 14 (ara el 10); el 7/11, el 5 ja és l'Alta Nova
P01 = P("P01", "2026-10-03", "1", {"1": "Porter U", "5": "Jugador E", "7": "Pol Martí", "14": "Marc Roig"}, [1, 5, 7, 14],
        [A(1, "N", 5, "G"), A(2, "N", 5, "G"), A(3, "N", 7, "G"), A(4, "N", 14, "G"), A(5, "R", 4, "G")])
P02 = P("P02", "2026-11-07", "5", {"1": "Porter U", "5": "Alta Nova", "7": "Pol Martí", "10": "Marc Roig"}, [1, 5, 7, 10],
        [A(1, "N", 5, "G"), A(2, "N", 10, "G")])
def IX(mm): return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": "Lliga", "jor": mm["jor"], "lloc": "Casa", "done": True, "tr": 0,
                    "sc": [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "N"), sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "R")]}
APP = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "rosterOld": OLD, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1,
       "index": {"P01": IX(P01), "P02": IX(P02)}, "actes": {"1": {"5": [1, None], "7": [1, None], "14": [2, None]}}}
INIT = ("window.__hpTest = true; window.print = () => {}; window.__blobs = []; try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch (e) {} " +
        "(function () { var o = URL.createObjectURL; URL.createObjectURL = function (b) { window.__blobs.push(b); return o.call(URL, b); }; })(); " +
        "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in (P01, P02)) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
ROWS = "() => [...document.querySelectorAll('#rep table.rt tr')].map(r => [...r.children].map(c => c.textContent.replace(/\\s+/g, ' ').trim()).join(' ').trim())"
CLIC = "([a, v]) => { const b = document.createElement('button'); b.dataset.act = a; if (v != null) b.dataset.v = v; document.body.appendChild(b); b.click(); b.remove(); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
        async def informe(sel, tab="jugadors"):
            await pg.evaluate("(s) => { window.__peli.rep.sel = s; window.__peli.openReport(); }", sel); await pg.wait_for_timeout(700)
            await pg.evaluate("(t) => { const b = [...document.querySelectorAll('#rep [data-act=\"rtab\"]')].find(x => x.dataset.v === t); if (b) b.click(); }", tab); await pg.wait_for_timeout(400)
            return [r for r in await pg.evaluate(ROWS) if r and r[0].isdigit() or r.startswith("Total") or r.startswith("Sense")]

        print("A) L'informe del partit del 3/10 (el 5 era el Jugador E, que ja no hi és):")
        r = await informe("P01")
        ok(any(x.startswith("5 Jugador E 2") for x in r) and not any("Alta Nova" in x for x in r), "el 5 surt amb el nom d'aquell dia i els seus 2 gols (%s)" % [x[:18] for x in r])
        ok(any(x.startswith("10 Marc Roig 1") for x in r) and any(x.startswith("7 Pol Martí 1") for x in r), "els que continuen, com fins ara: el Marc amb el dorsal d'ara (10)")
        ok(any(x.startswith("Total equip 4") for x in r), "el total de l'equip: 4 gols")
        lk = await pg.evaluate("() => ({ e: document.querySelectorAll('#rep table.rt .plink[data-v=\"5\"]').length, m: document.querySelectorAll('#rep table.rt .plink[data-v=\"10\"]').length })")
        ok(lk["e"] == 0 and lk["m"] == 1, "el Jugador E no té fitxa (sense enllaç); el Marc sí")
        # la comparació amb l'acta oficial (dorsals d'aquell dia): el Marc hi surt com el 14, amb el seu nom, no com una diferència del 10
        ok(any(x.startswith("14 Marc Roig 1 2") for x in r) and not any(x.startswith("14 0") or x.startswith("10 Marc Roig 1 0") for x in r),
           "la comparació amb l'acta fa servir els dorsals i els noms d'aquell dia (14 Marc Roig)")
        await pg.evaluate(CLIC, ["pfitxa", "5"]); await pg.wait_for_timeout(300)
        t = await pg.evaluate("() => ({ tab: window.__peli.rep.tab, toast: (document.getElementById('toast') || {}).textContent || '' })")
        ok(t["tab"] == "jugadors" and "ja no és a la plantilla" in t["toast"], "si s'intenta obrir-li la fitxa, l'app diu que ja no és a la plantilla")
        # el CSV
        await pg.evaluate("() => { window.__blobs = []; const b = document.querySelector('#rep [data-act=\"rcsv\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(600)
        txt = await pg.evaluate("() => window.__blobs.length ? window.__blobs[window.__blobs.length - 1].text() : ''")
        rows = list(csv.reader(io.StringIO(txt.lstrip("﻿")), delimiter=";"))
        gols = [(x[5], x[6]) for x in rows[1:] if len(x) > 7 and x[4] == "UE Sarrià" and x[7] in ("Gol", "G")]
        ok(gols.count(("5", "Jugador E")) == 2 and not any("Alta Nova" in x[1] for x in gols), "el CSV posa el Jugador E als gols del 5 (%s)" % gols)
        # el PDF
        await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rprint\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(900)
        pdf = await pg.evaluate("() => (document.getElementById('print') || {}).textContent || ''")
        ok("Jugador E" in pdf and "Alta Nova" not in pdf, "el PDF també (%d caràcters)" % len(pdf))
        await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rclose\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(300)

        print("B) La temporada:")
        r = await informe("TEMP")
        ok(any(x.startswith("5 Alta Nova 1") for x in r) and not any("Jugador E" in x for x in r), "l'Alta Nova només té el seu gol: els del Jugador E no se li sumen (%s)" % [x[:18] for x in r])
        ok(any(x.startswith("10 Marc Roig 2") for x in r), "el Marc ho té tot junt, amb el dorsal d'ara (14 i 10)")
        ok(any(x.startswith("Total equip 6") for x in r) and not any(x.startswith("Sense jugador") for x in r), "el total de l'equip compta els 6 gols, sense cap fila «Sense jugador»")
        await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rclose\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(300)
        r = await informe("P02")
        ok(any(x.startswith("5 Alta Nova 1") for x in r), "el partit del 7/11: el 5 és l'Alta Nova")
        await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rclose\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(300)

        print("C) Desar des de l'informe no canvia els dorsals del partit desat:")
        await informe("P01")
        await pg.evaluate(CLIC, ["pfitxa", "10"]); await pg.wait_for_timeout(500)
        nt = await pg.evaluate("() => { const t = document.getElementById('fxnote'); if (!t) return false; t.value = 'Bon partit'; t.dispatchEvent(new Event('input', { bubbles: true })); return true; }")
        await pg.wait_for_timeout(900)
        st = await pg.evaluate("() => { const mm = window.__peli.matchOf('P01'); return { ds: mm.acts.map(a => a.d), pn: mm.pn || null, dep: '_dep' in mm, bx: mm.acts.some(a => a.bx) }; }")
        ok(nt and st["pn"] and list(st["pn"].values()) == ["Bon partit"], "la nota de l'entrenador es desa (%s)" % st["pn"])
        ok(st["ds"] == [5, 5, 7, 14, 4] and not st["dep"] and not st["bx"], "i el partit desat conserva els dorsals d'aquell dia (%s)" % st["ds"])
        # una correcció des de l'acta: el segon gol del 5, al 7
        await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rclose\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(200)
        await informe("P01", "resum")
        await pg.evaluate(CLIC, ["actamove", "2|7"]); await pg.wait_for_timeout(700)
        st = await pg.evaluate("() => { const mm = window.__peli.matchOf('P01'); return { ds: mm.acts.map(a => a.d), dep: '_dep' in mm, bx: mm.acts.some(a => a.bx) }; }")
        ok(st["ds"] == [5, 7, 7, 14, 4] and not st["dep"] and not st["bx"], "una correcció des de l'acta canvia només aquell gol (%s)" % st["ds"])
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
