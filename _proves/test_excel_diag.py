# Pas 6 de l'auditoria conjunta (17/12/2026), la resta:
#  A) «Excel (CSV)» (2·F20): el botó ho diu, la columna Equip mai queda buida (nom de l'equip, el de la federació o «El nostre equip»)
#     i hi ha una columna nova al final, «Codi del partit», sense moure les d'abans.
#  B) Diagnòstics (2·F18, decisió 4 del 17/12): un perfil d'abans de la pregunta, sense cap tria, no envia res i veu la pregunta un sol
#     cop; un perfil que ja havia triat no la torna a veure.
#  C) «Esborra'l» a la finestra de partits sense acabar, amb la confirmació de sempre (decidit el 17/12).
# Amb la versió 20261216 (4) aquesta prova falla.
import asyncio, json, os, sys, csv, io
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL") or (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8772/index.html")
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

ROSTER = [{"d": 1, "n": "Porter", "gk": True}, {"d": 7, "n": "Pol Martí", "gk": False}, {"d": 9, "n": "Àlex Roca", "gk": False}]
def A(i, e, d, a):
    return {"i": i, "t": 20 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None,
            "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
def P(mid, date, acts, part, acc, done):
    x = {"id": mid, "uid": "u" + mid, "rival": "CH " + mid, "date": date, "durada": 30, "part": part, "clock": {"acc": acc, "start": None}, "gk": 1, "rgk": None,
         "rivals": [], "acts": acts, "seq": len(acts), "squad": [1, 7, 9], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 5, "fv": 2}
    if done: x["done"] = True
    return x
def IX(mm, done):
    return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": "Lliga", "jor": "", "lloc": "Casa", "tr": 0, "done": done,
            "sc": [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "N"), sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "R")]}
P02 = P("P02", "2026-12-07", [A(1, "N", 7, "G"), A(2, "R", 4, "G")], 2, 3600, True)
P11 = P("P11", "2026-10-12", [A(1, "N", 7, "G")], 1, 0, False)          # proves que es van quedar a mig fer
P12 = P("P12", "2026-10-12", [A(1, "N", 9, "G"), A(2, "N", 7, "A")], 1, 1800, False)
BASE = {"v": 1, "fv": 2, "fvM": 2, "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1}
def init(app, ms):
    return ("window.__hpTest = true; window.print = () => {}; window.__blobs = []; try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch (e) {} " +
            "(function () { var o = URL.createObjectURL; URL.createObjectURL = function (b) { window.__blobs.push(b); return o.call(URL, b); }; })(); " +
            "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
            "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
CLIC = "([a, v]) => { const b = document.createElement('button'); b.dataset.act = a; if (v != null) b.dataset.v = v; document.body.appendChild(b); b.click(); b.remove(); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(app, ms, ctx=None):
            ctx = ctx or await b.new_context(viewport={"width": 1280, "height": 900})
            await ctx.add_init_script(init(app, ms)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900)
            return ctx, pg
        async def csvde(pg):
            await pg.evaluate("() => { window.__peli.rep.sel = 'P02'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
            lab = await pg.evaluate("() => (document.querySelector('#rep [data-act=rcsv]') || {}).textContent || ''")
            await pg.evaluate("() => { window.__blobs = []; const b = document.querySelector('#rep [data-act=\"rcsv\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(600)
            txt = await pg.evaluate("() => window.__blobs.length ? window.__blobs[window.__blobs.length - 1].text() : ''")
            return lab, list(csv.reader(io.StringIO(txt.lstrip("\ufeff")), delimiter=";"))

        print("A) «Excel (CSV)»:")
        for team, own, esperat in (("UE Sarrià", "", "UE Sarrià"), ("", "UNIÓ ESPORTIVA SARRIÀ", "UNIÓ ESPORTIVA SARRIÀ"), ("", "", "El nostre equip")):
            app = dict(BASE, team=team, diagQ=1, index={"P02": IX(P02, True)})
            if own: app["own"] = own
            ctx, pg = await obre(app, [P02]); await pg.evaluate(CLOSE)
            lab, rows = await csvde(pg)
            head = rows[0] if rows else []
            nostres = [x for x in rows[1:] if len(x) > 7 and x[5] == "7"]
            ok(lab.strip() == "Excel (CSV)" and head[:20] == ["Data", "Partit", "Part", "Minut", "Equip", "Dorsal", "Jugador", "Acció", "Zona", "Tipus", "Porteria", "Assistència",
               "Porter", "Altre jugador", "Origen", "Defensa rival", "La nostra defensa", "Segon", "Hora real", "Destacada"] and head[20:] == ["Codi del partit"],
               "el botó diu «Excel (CSV)» i la columna nova va al final (%s · %d columnes)" % (lab.strip(), len(head)))
            cod = lambda x: x[20] if len(x) > 20 else None
            ok(nostres and all(x[4] == esperat and cod(x) == "P02" for x in nostres), "equip «%s» i codi P02 a les nostres accions (%s)" % (esperat, [(x[4], cod(x)) for x in nostres][:2]))
            await ctx.close()

        print("B) La pregunta dels diagnòstics:")
        # un perfil d'abans de la pregunta: cap tria
        vell = dict(BASE, team="UE Sarrià", index={"P02": IX(P02, True)})
        ctx, pg = await obre(vell, [P02]); await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => ({ bar: !!document.querySelector('#home .diagbar'), q: window.__peli.app.diagQ, on: [window.__peli.app.diagErr, window.__peli.app.diagUse] })")
        ok(r["bar"] and r["q"] == 1, "un perfil sense cap tria veu la pregunta a l'inici (%s)" % r)
        nota = await pg.evaluate("() => { const b = [...document.querySelectorAll('#home [data-act=privacitat] .note')][0]; return b ? b.textContent : ''; }")
        ok("encara no has triat" in nota, "i, fins que no respongui, no s'envia res («%s»)" % nota)
        await pg.evaluate("() => { const x = document.querySelector('#home .diagbar [data-act=diagno]'); if (x) x.click(); }"); await pg.wait_for_timeout(300)
        await pg.reload(); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
        r = await pg.evaluate("() => ({ bar: !!document.querySelector('#home .diagbar'), q: window.__peli.app.diagQ, on: [window.__peli.app.diagErr, window.__peli.app.diagUse] })")
        ok(not r["bar"] and r["q"] is None and r["on"] == [False, False], "després de respondre «No», no torna a sortir (%s)" % r)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        # un perfil que ja havia triat (errors sí, ús no) no la torna a veure
        triat = dict(vell, diagErr=True, diagUse=False)
        ctx, pg = await obre(triat, [P02]); await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => ({ bar: !!document.querySelector('#home .diagbar'), q: window.__peli.app.diagQ })")
        ok(not r["bar"] and r["q"] is None, "un perfil que ja havia triat no torna a veure la pregunta (%s)" % r)
        await ctx.close()

        print("C) «Esborra'l» als partits sense acabar:")
        app = dict(BASE, team="UE Sarrià", diagQ=1, index={"P02": IX(P02, True), "P11": IX(P11, False), "P12": IX(P12, False)})
        ctx, pg = await obre(app, [P02, P11, P12]); await pg.evaluate(CLOSE)
        await pg.evaluate(CLIC, ["unfrev", None]); await pg.wait_for_timeout(300)
        bt = await pg.evaluate("() => [...document.querySelectorAll('#ov .vercard [data-act=unfdel]')].map(x => x.dataset.v + ' ' + x.textContent.trim())")
        ok(bt == ["P11 Esborra'l", "P12 Esborra'l"], "cada partit sense acabar té «Esborra'l» (%s)" % bt)
        if not bt:
            ok(False, "sense «Esborra'l» no es pot provar la resta"); await ctx.close(); await b.close()
            print("RESUM: %d errors" % mal); sys.exit(1)
        await pg.evaluate("() => document.querySelector('#ov [data-act=unfdel][data-v=P11]').click()"); await pg.wait_for_timeout(300)
        t = await pg.evaluate("() => (document.querySelector('#ov h2') || {}).textContent || ''")
        ok("P11" in t, "demana confirmació («%s»)" % t)
        await pg.evaluate("() => [...document.querySelectorAll('#ov .row .btn')].filter(x => x.dataset.act !== 'delmatch')[0].click()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => ({ m: document.getElementById('ov')._m, ix: Object.keys(window.__peli.app.index).sort() })")
        ok(r["m"] == "unfin" and "P11" in r["ix"], "«Cancel·la» torna a la finestra sense esborrar res (%s)" % r)
        await pg.evaluate("() => document.querySelector('#ov [data-act=unfdel][data-v=P11]').click()"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => document.querySelector('#ov [data-act=delmatch]').click()"); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => ({ m: document.getElementById('ov')._m, ix: Object.keys(window.__peli.app.index).sort(), cards: [...document.querySelectorAll('#ov .vercard [data-act=unfdel]')].map(x => x.dataset.v), ls: !!localStorage.getItem('peli-directe:m:P11') })")
        ok(r["m"] == "unfin" and r["ix"] == ["P02", "P12"] and r["cards"] == ["P12"] and not r["ls"], "en confirmar s'esborra el P11 i torna a la finestra amb el P12 (%s)" % r)
        await pg.evaluate("() => document.querySelector('#ov [data-act=unfdel][data-v=P12]').click()"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => document.querySelector('#ov [data-act=delmatch]').click()"); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => ({ ov: document.getElementById('ov').hidden, ix: Object.keys(window.__peli.app.index).sort(), bar: !!document.querySelector('#home .unfbar') })")
        ok(r["ov"] and r["ix"] == ["P02"] and not r["bar"], "amb l'últim, la finestra es tanca i l'avís de l'inici desapareix (%s)" % r)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        await b.close()
    print("RESUM: " + ("tot correcte" if not mal else "%d errors" % mal))
    sys.exit(1 if mal else 0)
asyncio.run(main())
