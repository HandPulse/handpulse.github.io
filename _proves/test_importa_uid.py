# Importar còpies i partits compartits (auditoria P0·03): cada partit nou porta el seu identificador; dos partits el mateix dia contra el
# mateix rival no es barregen mai (ni amb codis diferents a cada aparell), el mateix partit s'actualitza sense duplicar-se, i amb els
# partits d'abans (sense identificador), davant del dubte es conserven tots dos.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, copy
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, e, a): return {"i": i, "t": 30 * i, "p": 1, "e": e, "d": 7 if e == "N" else 4, "a": a, "k": None, "z": "9C", "g": 5, "s": None, "gk": 1, "rgk": 16}
def MT(id, uid, date, rival, n, upd, hora=""):
    mm = {"id": id, "rival": rival, "date": date, "durada": 30, "part": 2, "clock": {"acc": 1800, "start": None}, "gk": 1, "rgk": 16, "rivals": [], "done": True,
          "acts": [A(i + 1, "N" if i % 2 == 0 else "R", "G") for i in range(n)], "seq": n, "squad": [1, 7], "comp": "Torneig de Nadal", "jor": "", "upd": upd}
    if uid: mm["uid"] = uid
    if hora: mm["hora"] = hora
    return mm
DIA = "2026-11-29"
LOCAL = [MT("P01", "uA", DIA, "CH Torneig", 5, 100, "10:00"),
         MT("P02", "uB", "2026-11-30", "CH Doble", 4, 100), MT("P03", "uC", "2026-11-30", "CH Doble", 6, 100),
         MT("P04", None, "2026-10-10", "CH Vell", 3, 100, "10:00")]
def IX(mm): return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": mm["upd"], "sc": [0, 0], "date": mm["date"], "comp": mm["comp"], "jor": "", "done": True, "tr": 0}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": None, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "roster": [{"d": 1, "n": "Porter", "gk": True}, {"d": 7, "n": "Pol", "gk": False}], "index": {mm["id"]: IX(mm) for mm in LOCAL}}
INIT = ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in LOCAL) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
# l'estat: per a cada partit propi, [rival, data, hora, accions, uid]
ESTAT = "() => Object.keys(window.__peli.app.index).filter(k => k !== 'EX').sort().map(k => { const x = window.__peli.matchOf(k) || {}; return [k, x.rival, x.date, x.hora || '', (x.acts || []).length, x.uid || '']; })"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT)
        await ctx.route("https://script.google.com/**", lambda r: r.abort())   # la federació no es consulta a les proves
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE)
        async def restaura(ms):
            r = await pg.evaluate("(ms) => window.__peli.applyBackup({ peligrograma: 1, app: {}, matches: ms })", {mm["id"]: mm for mm in ms}); await pg.wait_for_timeout(150)
            return r, await pg.evaluate(ESTAT)
        # 1) un partit nou té identificador propi
        T = "(s) => { const e = document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"
        await pg.evaluate(T, '#home [data-act="partits"]'); await pg.wait_for_timeout(100); await pg.evaluate(T, '#ov [data-act="pnew"]'); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { const s = document.getElementById('nfix'); if (s) { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } const e = document.getElementById('nriv'); if (e) { e.value = 'CH Nou'; e.dispatchEvent(new Event('input', { bubbles: true })); } const all = document.querySelector('[data-act=\"sqall\"]'); if (all) all.click(); document.querySelector('[data-act=\"nstart\"]').click(); }"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const o = document.querySelector('[data-act=\"nstartok\"]'); if (o) o.click(); }"); await pg.wait_for_timeout(300)
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(100)
        uid = await pg.evaluate("() => (window.__peli.m || {}).uid || ''")
        ok(isinstance(uid, str) and uid.startswith("u") and len(uid) > 6, "un partit nou porta el seu identificador (%s)" % (uid or "cap"))
        await pg.evaluate("() => { const h = document.querySelector(\"[data-act='home']\"); if (h) h.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(200)
        # 2) una còpia d'un altre aparell: el seu P01 és un altre partit del mateix dia i contra el mateix rival → es conserven tots dos
        r, st = await restaura([MT("P01", "uZ", DIA, "CH Torneig", 7, 200, "12:00")])
        p01 = [x for x in st if x[1] == "CH Torneig"]
        ok(r["added"] == 1 and sorted(x[4] for x in p01) == [5, 7] and [x for x in st if x[0] == "P01"][0][4] == 5,
           "dos partits el mateix dia contra el mateix rival: es conserven tots dos (%s)" % [x[0] + ":" + str(x[4]) for x in p01])
        # 3) el mateix partit (mateix identificador) amb un altre codi i més nou: s'actualitza, no es duplica
        r, st = await restaura([MT("P31", "uA", DIA, "CH Torneig", 9, 300, "10:00")])
        p01 = [x for x in st if x[5] == "uA"]
        ok(r["updated"] == 1 and r["added"] == 0 and len(p01) == 1 and p01[0][0] == "P01" and p01[0][4] == 9, "el mateix partit amb un altre codi: s'actualitza (%s)" % [x[0] + ":" + str(x[4]) for x in p01])
        # 4) dos partits del mateix dia i rival que ja tens, amb els codis d'un altre aparell: no es duplica cap (abans el segon es duplicava)
        r, st = await restaura([MT("P05", "uB", "2026-11-30", "CH Doble", 4, 100), MT("P06", "uC", "2026-11-30", "CH Doble", 6, 100)])
        dob = [x for x in st if x[1] == "CH Doble"]
        ok(r["added"] == 0 and len(dob) == 2 and sorted(x[4] for x in dob) == [4, 6], "dos partits del mateix dia i rival, ja tinguts: cap duplicat (%s)" % [x[0] + ":" + str(x[4]) for x in dob])
        # 5) partits d'abans, sense identificador: el mateix dia, rival i hora → el mateix; amb una altra hora → tots dos
        r1, st = await restaura([MT("P04", None, "2026-10-10", "CH Vell", 8, 300, "10:00")])
        r2, st = await restaura([MT("P09", None, "2026-10-10", "CH Vell", 2, 300, "18:00")])
        vell = [x for x in st if x[1] == "CH Vell"]
        ok(r1["updated"] == 1 and r2["added"] == 1 and sorted(x[4] for x in vell) == [2, 8], "partits d'abans: el mateix s'actualitza i un altre (una altra hora) es conserva (%s)" % [x[0] + ":" + str(x[4]) for x in vell])
        # 6) un partit compartit (WhatsApp) que ja tens amb un altre codi: s'actualitza el teu, no se'n fa un de nou ni se'n sobreescriu un altre
        sh = MT("P44", "uC", "2026-11-30", "CH Doble", 8, 900)
        await pg.evaluate("(mm) => window.__peli.openShared({ handpulse: 'share', v: 1, app: { team: 'UE Sarrià', roster: [{ d: 1, n: 'Porter', gk: true }, { d: 7, n: 'Pol', gk: false }], index: {} }, matches: [mm] })", sh)
        await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const v = document.querySelector(\"[data-act='vimport']\"); if (v) v.click(); }"); await pg.wait_for_timeout(500)
        st = await pg.evaluate(ESTAT); dob = [x for x in st if x[1] == "CH Doble"]
        ok(len(dob) == 2 and sorted(x[4] for x in dob) == [4, 8] and [x for x in dob if x[5] == "uB"][0][4] == 4,
           "partit compartit que ja tens: s'actualitza el mateix i l'altre del dia queda igual (%s)" % [x[0] + ":" + str(x[4]) for x in dob])
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
