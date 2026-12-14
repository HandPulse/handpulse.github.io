# Al mòbil en vertical (auditoria P1·10): amb 16 convocats, es veuen tots els dorsals i el botó del rival sense haver de desplaçar la
# pantalla, als mòbils de l'equip; els botons no queden massa petits per tocar-los, i es pot apuntar una acció del rival.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
UA_IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.7 Mobile/15E148 Safari/604.1"
def MOB(w, h, dpr, ua=None):
    d = {"viewport": {"width": w, "height": h}, "device_scale_factor": dpr, "is_mobile": True, "has_touch": True}
    if ua: d["user_agent"] = ua
    return d
MOBILS = [("Galaxy S23", MOB(360, 700, 3)), ("realme 14x 5G", MOB(360, 720, 2)), ("Galaxy A17 5G", MOB(384, 760, 2.8)), ("Mòbil Android 17", MOB(412, 830, 2.6)),
          ("iPhone", MOB(390, 664, 3, UA_IPHONE)), ("Pixel 8 Pro", MOB(448, 910, 3))]
R = [{"d": 1, "n": "Porter U", "gk": True}, {"d": 12, "n": "Porter D", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 17)]
P01 = {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "2026-12-14", "durada": 30, "part": 1, "clock": {"acc": 400, "start": None}, "gk": 1, "rgk": None, "rivals": [],
       "acts": [], "seq": 0, "squad": [q["d"] for q in R], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 1, "det": "com"}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "index": {"P01": {"rival": "CH Rival", "n": 0, "upd": 1, "date": "2026-12-14", "done": False, "tr": 0}}}
INIT = ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(P01)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
# un botó es veu si el seu centre és dins la pantalla i és el que hi ha a sobre (no el tapa res)
MIRA = """() => { const H = innerHeight, W = innerWidth, q = document.getElementById('qui');
  const vis = el => { const r = el.getBoundingClientRect(); const cx = r.left + r.width / 2, cy = r.top + r.height / 2; if (!r.width || cy < 0 || cy > H || cx < 0 || cx > W) return false;
    const t = document.elementFromPoint(cx, cy); return !!t && (t === el || el.contains(t)); };
  const pls = [...document.querySelectorAll("#qui [data-act='player']")], riv = document.querySelector("#qui [data-act='rival']");
  const mida = pls.map(x => x.getBoundingClientRect()).map(r => Math.min(r.width, r.height));
  return { pl: pls.length, plvis: pls.filter(vis).length, rivvis: riv ? vis(riv) : false, despl: q ? q.scrollHeight - q.clientHeight : 0, min: mida.length ? Math.round(Math.min(...mida)) : 0 }; }"""
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nom, dev in MOBILS:
            ctx = await b.new_context(**dev); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
            await pg.evaluate("() => { const b = document.querySelector(\"#home [data-act='partits']\"); if (b) b.click(); }"); await pg.wait_for_timeout(250)
            await pg.evaluate("() => { const b = document.querySelector(\"#ov [data-act='gomatch'], #ov [data-act='open'][data-v='P01']\"); if (b) b.click(); }"); await pg.wait_for_timeout(400)
            r = await pg.evaluate(MIRA)
            ok(r["pl"] == 16 and r["plvis"] == 16 and r["rivvis"] and r["despl"] <= 1 and r["min"] >= 44,
               "%s: %d de %d dorsals i el rival a la vista, sense desplaçar (%d px de més), botons de %d px com a mínim" % (nom, r["plvis"], r["pl"], r["despl"], r["min"]))
            # el botó del rival funciona: obre el teclat de dorsals del rival
            await pg.evaluate("() => { const r = document.querySelector(\"#qui [data-act='rival']\"); if (r) r.click(); }"); await pg.wait_for_timeout(300)
            pad = await pg.evaluate("() => { const q = document.getElementById('qui'); return !!q && q.classList.contains('rpad'); }")
            ok(pad and not errs, "%s: «Rival» obre el teclat del rival, sense errors (%s)" % (nom, errs or "cap"))
            await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
