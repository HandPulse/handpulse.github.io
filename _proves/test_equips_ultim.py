# Entrenaments: «Mateixos equips que l'últim dia» (auditoria P2·16C). En fer els equips, un botó posa els equips de l'últim entrenament
# (el més recent, no un de més antic), amb el nom, el color i el porter; els que avui no hi són surten i els nous van a l'equip més curt
# (un porter nou, a l'equip que no en té). Res es fa sol: si no es toca el botó, l'app reparteix com sempre. Sense cap entrenament
# d'abans, el botó no surt.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
ROSTER = [{"d": d, "n": "J" + str(d), "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
def TR(id, date, teams):
    return {"id": id, "uid": "u" + id, "tr": 1, "ex": "Partidet", "rival": "", "durada": 30, "part": 1, "clock": {"acc": 0, "start": None}, "gk": 0, "rgk": None, "rivals": [],
            "date": date, "comp": "", "jor": "", "lloc": "", "acts": [], "seq": 0, "upd": 1, "squad": [], "teams": teams, "exs": [{"n": "Partidet"}], "exi": 0, "gms": [], "gmi": 0, "on": [0, 1]}
E00 = TR("E00", "2026-12-01", [{"n": "Grocs", "ps": [1, 2, 3], "gk": 1, "c": 2}, {"n": "Verds", "ps": [12, 4, 5], "gk": 12, "c": 3}])
E01 = TR("E01", "2026-12-10", [{"n": "Blaus", "ps": [1, 3, 5, 7], "gk": 1, "c": 0}, {"n": "Vermells", "ps": [12, 4, 6, 8], "gk": 12, "c": 1}])
def APP(amb):
    ix = {"E00": {"rival": "", "n": 0, "upd": 1, "date": "2026-12-01", "tr": 1}, "E01": {"rival": "", "n": 0, "upd": 1, "date": "2026-12-10", "tr": 1}} if amb else {}
    return {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": ix, "guideV": 99, "lang": "ca", "diagQ": 0}
def INIT(amb):
    return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP(amb))) + "); " +
            ("localStorage.setItem('peli-directe:m:E00', " + json.dumps(json.dumps(E00)) + "); localStorage.setItem('peli-directe:m:E01', " + json.dumps(json.dumps(E01)) + "); " if amb else "") + "}")
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
COLS = "() => [...document.querySelectorAll('#ov .trcol')].map(c => ({ n: c.querySelector('.trn').value, ps: [...c.querySelectorAll('.trp b')].map(b => +b.textContent), gk: +(c.querySelector('select[data-tg]') || {}).value || 0 }))"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for amb, vp in ((True, {"width": 1180, "height": 820}), (True, {"width": 390, "height": 664}), (False, {"width": 1180, "height": 820})):
            print("%s, %dx%d:" % ("amb entrenaments d'abans" if amb else "primer entrenament", vp["width"], vp["height"]))
            ctx = await b.new_context(viewport=vp); await ctx.add_init_script(INIT(amb)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=close]'); if (c) c.click(); }")
            # avui: 1, 3, 5, 12, 4, 6 i el 9 (nou); el 7, el 8 i el 2 no hi són
            await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(250)
            await pg.evaluate(T, '[data-act="sqall"]'); await pg.wait_for_timeout(100)
            for d in (2, 7, 8): await pg.evaluate(T, '#sqgrid [data-act="sqt"][data-v="%d"]' % d); await pg.wait_for_timeout(60)
            await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(400)
            boto = await pg.evaluate("() => { const e = document.querySelector(\"#ov [data-act='trlast']\"); if (!e) return null; const r = e.getBoundingClientRect(); return { t: e.textContent, vis: r.width > 0 && r.top >= 0 && r.bottom <= innerHeight && r.right <= innerWidth + 1 }; }")
            abans = await pg.evaluate(COLS)
            if not amb:
                ok(boto is None, "sense cap entrenament d'abans, el botó no surt")
                ok(len(abans) == 2 and sorted(abans[0]["ps"] + abans[1]["ps"]) == [1, 3, 4, 5, 6, 9, 12], "l'app reparteix com sempre: %s" % abans)
            else:
                ok(boto and boto["t"] == "Mateixos equips que l'últim dia (10/12)" and boto["vis"], "el botó, a la vista: «%s»" % (boto or {}).get("t"))
                ok(abans and abans[0]["n"] == "Equip A", "res es fa sol: abans de tocar-lo, el repartiment de sempre (%s)" % [c["n"] for c in abans])
                await pg.evaluate(T, "#ov [data-act='trlast']"); await pg.wait_for_timeout(300)
                r = await pg.evaluate(COLS)
                ok(r == [{"n": "Blaus", "ps": [1, 3, 5, 9], "gk": 1}, {"n": "Vermells", "ps": [4, 6, 12], "gk": 12}],
                   "els equips del 10/12 (no els de l'1/12), sense el 7 i el 8, i el 9 nou a l'equip més curt: %s" % r)
                tst = await pg.evaluate("() => document.getElementById('toast').textContent")
                ok("revisa'ls" in tst, "ho diu: «%s»" % tst)
                await pg.evaluate(T, "#ov [data-act='trok']"); await pg.wait_for_timeout(400)
                tm = await pg.evaluate("() => window.__peli.m.teams.map(t => [t.n, t.ps.slice().sort((a, b) => a - b), t.gk, t.c])")
                ok(tm == [["Blaus", [1, 3, 5, 9], 1, 0], ["Vermells", [4, 6, 12], 12, 1]], "en començar, l'entrenament els desa amb el nom, el porter i el color: %s" % tm)
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
