# Còpia de seguretat completa (auditoria, punt 3): porta els objectius de cada jugador i els canvis de dorsal, i en recuperar-la
# s'hi afegeixen sense duplicar ni sobreescriure; les còpies d'abans (sense aquestes dades) es continuen recuperant igual.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
ROSTER = [{"d": 1, "n": "Porter", "gk": True}, {"d": 7, "n": "Pol Martí", "gk": False}, {"d": 9, "n": "Àlex Roca", "gk": False}]
def A(i, e, d, a): return {"i": i, "t": 60 * i, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C" if a in ("G", "A", "F") else None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": None, "x": 0}
P01 = {"id": "P01", "rival": "CH Prova", "date": "2026-10-03", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": None, "rivals": [],
       "acts": [A(1, "N", 7, "G"), A(2, "N", 9, "A"), A(3, "R", 4, "G")], "seq": 3, "squad": [1, 7, 9], "comp": "Lliga", "jor": "1", "lloc": "Casa", "upd": 5, "done": True}
IDX = {"P01": {"rival": "CH Prova", "n": 3, "upd": 5, "sc": [1, 1], "date": "2026-10-03", "comp": "Lliga", "jor": "1", "lloc": "Casa", "done": True, "tr": 0}}
GOALS = {"pol marti": [{"m": "ef", "t": 60, "d": "2026-10-01", "p": "Més passades a l'extrem", "l": "https://exemple.cat/pla", "dl": "2027-01-31"}],
         "alex roca": [{"m": "ef9", "t": 45, "d": "2026-10-02"}]}
DORS = [{"n": "Pol Martí", "d": 17, "fins": "2026-09-30"}]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": IDX, "guideV": 1, "goals": GOALS, "dorsHist": DORS}
def init(app, ms):
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app)) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")
NOU = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1}
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        dev = p.devices["Pixel 7"]
        async def obre(app, ms):
            b = await p.chromium.launch(); ctx = await b.new_context(accept_downloads=True, **dev); await ctx.add_init_script(init(app, ms))
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
            return b, pg
        async def importa(pg, path):
            await pg.evaluate("() => document.querySelector(\"#home [data-act='backup']\").click()"); await pg.wait_for_timeout(300)
            await pg.set_input_files("#bkfile", path); await pg.wait_for_timeout(300)
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkimport']\").click()"); await pg.wait_for_timeout(1200)
            await pg.evaluate("() => { const b = [...document.querySelectorAll('#ov button')].find(x => /^(Recupera|Sí|D'acord|Afegeix)/.test(x.textContent.trim()) && x.offsetParent); if (b) b.click(); }"); await pg.wait_for_timeout(1000)
            return await pg.evaluate("() => ({ goals: window.__peli.app.goals || null, dors: window.__peli.app.dorsHist || null, ix: Object.keys(window.__peli.app.index) })")
        # A) la còpia que es desa porta els objectius i els canvis de dorsal
        print("A) Desar la còpia:")
        b, pg = await obre(APP, [P01])
        await pg.evaluate("() => document.querySelector(\"#home [data-act='backup']\").click()"); await pg.wait_for_timeout(300)
        async with pg.expect_download() as dl:
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='bkexport']\").click()")
        d = await dl.value; path = "/tmp/copia_completa.json"; await d.save_as(path)
        cop = json.load(open(path, encoding="utf-8")); a = cop.get("app", {})
        ok(a.get("goals") == GOALS and a.get("dorsHist") == DORS and list(cop.get("matches", {})) == ["P01"], "la còpia porta els objectius (%d jugadors), els canvis de dorsal (%d) i el partit" % (len(a.get("goals") or {}), len(a.get("dorsHist") or [])))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await b.close()
        # B) un aparell nou: es recupera tot
        print("B) Recuperar-la en un aparell nou:")
        b, pg = await obre(NOU, [])
        r = await importa(pg, path)
        ok(r["goals"] == GOALS and r["dors"] == DORS and r["ix"] == ["P01"], "es recuperen els objectius, els canvis de dorsal i el partit (%s)" % ({k: (len(v) if v else v) for k, v in r.items()}))
        # la fitxa del Pol mostra el seu objectiu
        await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; window.__peli.rep.pj = '7'; window.__peli.openReport(); }"); await pg.wait_for_timeout(800)
        fitxa = await pg.evaluate("() => (document.getElementById('rep') || {}).textContent || ''")
        ok("Més passades a l'extrem" in fitxa, "la fitxa del 7 mostra el seu objectiu recuperat")
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await b.close()
        # C) un aparell que ja en té: s'hi afegeix el que falta, sense duplicar ni sobreescriure
        print("C) Recuperar-la on ja hi ha objectius:")
        JA = {"pol marti": [{"m": "ef", "t": 60, "d": "2026-10-01", "p": "Text propi d'aquest aparell"}, {"m": "ef7", "t": 80, "d": "2026-11-05"}]}
        b, pg = await obre(dict(NOU, goals=JA, dorsHist=[{"n": "Pol Martí", "d": 17, "fins": "2026-09-30"}]), [])
        r = await importa(pg, path)
        pol = r["goals"].get("pol marti", []); alex = r["goals"].get("alex roca", [])
        ok(len(pol) == 2 and pol[0].get("p") == "Text propi d'aquest aparell" and pol[1]["m"] == "ef7" and len(alex) == 1,
           "el Pol manté els seus 2 objectius (cap repetit ni canviat) i l'Àlex rep el seu (%d i %d)" % (len(pol), len(alex)))
        ok(len(r["dors"]) == 1, "el canvi de dorsal que ja hi era no es repeteix (%d)" % len(r["dors"]))
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await b.close()
        # D) una còpia d'abans (sense objectius ni dorsals) es recupera igual; i una amb dades dolentes no fa mal
        print("D) Còpies d'abans i còpies amb dades estranyes:")
        vella = json.loads(json.dumps(cop)); vella["app"].pop("goals"); vella["app"].pop("dorsHist"); vella["versio"] = "20261211"
        json.dump(vella, open("/tmp/copia_vella.json", "w", encoding="utf-8"))
        b, pg = await obre(NOU, [])
        r = await importa(pg, "/tmp/copia_vella.json")
        ok(r["ix"] == ["P01"] and not r["goals"] and not r["dors"], "una còpia d'abans: es recupera el partit i res més (%s)" % r["ix"])
        rara = json.loads(json.dumps(cop))
        rara["app"]["goals"] = {"pol marti": [{"m": "ef", "t": 70, "d": "2026-10-09", "l": "javascript:alert(1)"}, {"m": "inventat", "t": 5}, {"m": "ef9", "t": "molt"}, "text"],
                                "alex roca": "no és una llista"}
        rara["app"]["dorsHist"] = [{"n": "", "d": 4}, {"n": "Àlex Roca", "d": "x"}, "res", {"n": "Àlex Roca", "d": 19, "fins": "ahir"}]
        json.dump(rara, open("/tmp/copia_rara.json", "w", encoding="utf-8"))
        r = await importa(pg, "/tmp/copia_rara.json")
        msg = await pg.evaluate("() => (document.getElementById('bkmsg') || {}).textContent || ''")
        # fitxers segurs (16/12): una còpia amb dades que l'app no fa mai (un enllaç «javascript:», un objectiu sense xifra, un dorsal «x»,
        # la data «ahir»...) no s'importa: avisa i no es toca res
        ok(not r["goals"] and not r["dors"] and r["ix"] == ["P01"] and "no s'ha importat res" in msg,
           "una còpia amb objectius i canvis de dorsal que l'app no fa mai no s'importa i ho diu (%s)" % msg[:90])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
