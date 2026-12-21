# Compartir un partit (auditoria P1·14B): el fitxer porta només els jugadors i el cos tècnic que hi surten, amb el nom que tenien el dia
# del partit (un antic que hi va jugar, sí; el jugador d'ara amb el mateix dorsal, no), i cap altra dada de l'equip.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, e, d, a, **x):
    r = {"i": i, "t": 60 * i, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    r.update(x); return r
P01 = {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "2026-12-06", "durada": 30, "part": 2, "clock": {"acc": 1800, "start": None}, "gk": 1, "rgk": 16, "rivals": [], "done": True,
       "squad": [1, 3, 5, 7, 9], "noms": {"1": "Jugador 1", "3": "Jugador 3", "5": "Jugador 5", "7": "Jugador 7", "9": "Antic Jugat"},
       "acts": [A(1, "N", 3, "G", s=5), A(2, "R", 4, "G"), A(3, "N", 9, "G"), A(4, "N", None, "TG", o="A"), A(5, "N", 7, "PER")], "seq": 5, "comp": "Lliga", "jor": "10", "upd": 5}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "season": "2026-27", "durada": 30, "current": None, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d in (1, 12)} for d in range(1, 17)],
       "rosterOld": [{"d": 9, "n": "Antic Jugat"}, {"d": 21, "n": "Antic Absent"}],
       "staff": [{"k": "A", "r": "ENT", "n": "Entrenadora Ana"}, {"k": "B", "r": "DEL", "n": "Delegat Bru"}], "staffOld": [{"k": "C", "r": "OFI", "n": "Tècnic Antic"}],
       "att": {"sessions": [{"id": "s1", "d": "2026-12-01", "st": {"7": "P"}}], "calls": []}, "rivalNotes": {"ch rival": "nota privada"},
       "index": {"P01": {"rival": "CH Rival", "n": 5, "upd": 5, "sc": [2, 1], "date": "2026-12-06", "comp": "Lliga", "jor": "10", "done": True, "tr": 0}}}
# el fitxer que es comparteix es llegeix del Blob que l'app desa (sense el menú de compartir del sistema)
INIT = ("window.__hpTest = true; window.__blobs = []; try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch (e) {} " +
        "(function () { var o = URL.createObjectURL; URL.createObjectURL = function (b) { window.__blobs.push(b); return o.call(URL, b); }; })(); " +
        "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(P01)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}, accept_downloads=True); await ctx.add_init_script(INIT)
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE)
        await pg.evaluate("() => window.__peli.shareIds(['P01'])"); await pg.wait_for_timeout(600)
        txt = await pg.evaluate("() => window.__blobs.length ? window.__blobs[window.__blobs.length - 1].text() : ''")
        d = json.loads(txt) if txt else {}
        ap = d.get("app", {})
        noms = lambda k: sorted(x.get("n", "") for x in ap.get(k, []))
        ok(d.get("handpulse") == "share" and [mm.get("id") for mm in d.get("matches", [])] == ["P01"], "es comparteix el partit P01")
        ok(noms("roster") == ["Jugador 1", "Jugador 3", "Jugador 5", "Jugador 7"], "de la plantilla, només qui va jugar (%s)" % noms("roster"))
        ok("Jugador 9" not in noms("roster") and noms("rosterOld") == ["Antic Jugat"], "el 9 d'aquell dia (ara antic), sí; el 9 d'ara i l'antic que no hi va jugar, no (%s)" % noms("rosterOld"))
        ok(noms("staff") == ["Entrenadora Ana"] and noms("staffOld") == [], "del cos tècnic, només qui surt al partit (%s · antics: %s)" % (noms("staff"), noms("staffOld")))
        extra = sorted(k for k in ap if k not in ("index", "team", "cat", "season", "durada", "own", "cal", "std", "fed", "crest", "crests", "roster", "rosterOld", "staff", "staffOld"))
        ok(not extra and ap.get("team") == "UE Sarrià", "cap altra dada de l'equip (assistència, notes dels rivals...): %s" % (extra or "cap"))
        # i el fitxer s'obre bé en un altre aparell (mode només lectura)
        await pg.evaluate("(o) => window.__peli.openShared(o)", d); await pg.wait_for_timeout(600)
        ok(await pg.evaluate("() => window.__peli.isView()"), "el fitxer s'obre com a partit compartit")
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
