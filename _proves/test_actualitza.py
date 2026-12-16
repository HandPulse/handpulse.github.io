# Versió nova publicada (auditoria P1·13): l'app no s'actualitza sola amb un partit començat i sense acabar, tampoc al descans amb el
# rellotge aturat (ho avisa a l'inici i es fa amb el botó); sense partit en marxa, o amb el partit acabat, sí que s'actualitza sola.
# L'app només ho comprova a la web publicada (https): aquí se serveix la mateixa app com si fos a https, i la comprovació troba una versió nova.
# Des del 16/12 (auditoria 3·A5, 2·F19) la comprovació mira el número de sw.js (1,6 KB), no l'index.html sencer (505 KB).
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, re
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
BASE = HP_URL.rsplit("/", 1)[0] + "/"; WEB = "https://handpulse.prova/"
def A(i, t, p, e, d, a): return {"i": i, "t": t, "p": p, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
# el partit és d'avui (un partit d'un dia anterior ja compta com a acabat)
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
def P09(**x):
    mm = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "__AVUI__", "durada": 30, "part": 2, "clock": {"acc": 900, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
          "acts": [A(1, 60, 1, "N", 7, "G"), A(2, 400, 1, "R", 4, "G")], "seq": 2, "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1}
    mm.update(x); return mm
def APP(cur):
    return {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": cur, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
            "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
            "index": {"P09": {"rival": "CH Avui", "n": 2, "upd": 1, "sc": [1, 1], "date": "__AVUI__", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
def INIT(cur, mm):
    return ("window.__hpTest = true; window.__hpNav = function (u) { window.__navTo = u; }; const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); " +
            "localStorage.setItem('peli-directe:app', " + js(APP(cur)) + "); localStorage.setItem('peli-directe:m:P09', " + js(mm) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
CASOS = [("partit al descans, amb el rellotge aturat", "P09", P09(), False),
         ("partit començat, amb el rellotge aturat a la 1a part", "P09", P09(part=1, clock={"acc": 400, "start": None}), False),
         ("cap partit en marxa", None, P09(done=True), True),
         ("el partit obert ja s'ha acabat", "P09", P09(clock={"acc": 1800, "start": None}, done=True), True)]
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        for nom, cur, mm, sola in CASOS:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 860}, service_workers="block"); await ctx.add_init_script(INIT(cur, mm))
            chk = []
            async def rt(r):
                u = r.request.url
                if not u.startswith(WEB): await r.abort(); return
                cami = u[len(WEB):].split("?")[0] or "index.html"
                resp = await r.fetch(url=BASE + cami)
                if "hpchk=" in u:   # la web publicada ja té una versió més nova
                    t = await resp.text(); chk.append((cami, len(t.encode("utf-8"))))
                    if cami == "sw.js":
                        t = re.sub(r'const CACHE = "handpulse-[^"]+"', 'const CACHE = "handpulse-20991231-1"', t, count=1)
                        await r.fulfill(status=200, content_type="text/javascript; charset=utf-8", body=t)
                    else:
                        t = re.sub(r'var VNUM = "[^"]+"', 'var VNUM = "20991231"', t, count=1)
                        await r.fulfill(status=200, content_type="text/html; charset=utf-8", body=t)
                else: await r.fulfill(response=resp)
            await ctx.route("**/*", rt)
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(WEB + "index.html"); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(2500)   # l'app ho comprova sola en obrir-se
            nav = await pg.evaluate("() => window.__navTo || ''")
            if sola: ok("v=20991231" in nav, "%s: s'actualitza sola (%s)" % (nom, nav or "no"))
            else:
                await pg.evaluate(CLOSE); await pg.evaluate("() => { const h = document.querySelector(\"[data-act='home']\"); if (h) h.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(300)
                bar = await pg.evaluate("() => !!document.querySelector(\"#home [data-act='updnow']\")")
                ok(not nav and bar, "%s: no s'actualitza sola, i l'inici avisa amb el botó «Actualitza» (%s)" % (nom, "s'ha actualitzat" if nav else ("avís" if bar else "sense avís")))
            ok(chk and all(c == "sw.js" for c, n in chk) and max(n for c, n in chk) < 20000,
               "la comprovació només baixa sw.js (%s), no l'index.html sencer" % ", ".join("%s %.1f KB" % (c, n / 1024) for c, n in chk))
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
