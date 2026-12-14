# El resum ràpid curt (auditoria P1·12C): a la primera vista, el marcador, el parcial i els quatre factors amb d'on surt cada percentatge
# («4 de 10»); les últimes possessions i el rival, plegats (un toc els obre i es queden oberts la vegada següent); «Torna al partit»
# sempre a la vista, d'un sol toc, sense engegar el rellotge ni canviar-ne el temps; i, si el rellotge està aturat, ho diu.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
UA_IPAD = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
def A(i, t, e, d, a, z="9C"): return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": "MP" if a == "PER" else None, "z": z if a != "PER" else None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16, "lv": "com"}
ACTS = [A(1, 60, "N", 7, "G"), A(2, 100, "R", 4, "G"), A(3, 150, "N", 9, "A"), A(4, 200, "R", 8, "G", "6E"), A(5, 260, "N", 7, "PER"), A(6, 300, "R", 4, "A"),
        A(7, 340, "N", 11, "G", "6D"), A(8, 400, "R", 8, "G", "6E"), A(9, 460, "N", 5, "F"), A(10, 520, "R", 10, "PER"), A(11, 580, "N", 9, "G")]
P09 = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "2026-12-13", "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": ACTS, "seq": len(ACTS), "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1, "det": "com"}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P09", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "diagQ": 0,
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
       "index": {"P09": {"rival": "CH Avui", "n": len(ACTS), "upd": 1, "date": "2026-12-13", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
INIT = ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " +
        "localStorage.setItem('peli-directe:m:P09', " + json.dumps(json.dumps(P09)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
CLICK = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
# què es veu sense desplaçar: el botó de tornar, dins la pantalla i no tapat; la taula dels quatre factors, a sobre del peu
VIST = """() => { const b = document.querySelector('#ov .brief'); if (!b) return null;
  const f = b.querySelector('.bfoot'), bt = f && f.querySelector("[data-act='close']"), t = b.querySelector('.fft'), H = innerHeight, W = innerWidth;
  if (!f || !bt || !t) return { boto: false, text: '', taula: false, plegats: [...b.querySelectorAll('details.bmore')].map(d => d.open), dins: true, nota: '' };
  const rb = bt.getBoundingClientRect(), rf = f.getBoundingClientRect(), rt = t.getBoundingClientRect();
  const top = document.elementFromPoint(rb.left + rb.width / 2, rb.top + rb.height / 2);
  return { boto: rb.top >= 0 && rb.bottom <= H + 1 && rb.left >= 0 && rb.right <= W + 1 && !!top && (top === bt || bt.contains(top)), text: bt.textContent,
    taula: rt.top >= 0 && rt.bottom <= rf.top + 1, plegats: [...b.querySelectorAll('details.bmore')].map(d => d.open),
    dins: [...b.querySelectorAll('*')].every(e => { const r = e.getBoundingClientRect(); return !r.width || (r.left >= -1 && r.right <= W + 1); }),
    nota: (f.querySelector('.note') || {}).textContent || '' }; }"""
FILA = "() => [...document.querySelectorAll('#ov .fft tr')].slice(1).map(tr => [...tr.children].map(td => td.textContent).join(' | '))"
EQUIP = [("iPhone", {"viewport": {"width": 390, "height": 664}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}),
         ("Galaxy S23", {"viewport": {"width": 360, "height": 700}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}),
         ("iPad vertical", {"viewport": {"width": 810, "height": 1080}, "device_scale_factor": 2, "is_mobile": False, "has_touch": True, "user_agent": UA_IPAD}),
         ("Ordinador", {"viewport": {"width": 1280, "height": 800}})]
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nom, dev in EQUIP:
            print(nom + ":")
            ctx = await b.new_context(**dev); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
            t0 = await pg.evaluate("() => window.__peli.m.clock.acc")
            # temps mort nostre: s'obre sol el resum
            await pg.evaluate(CLICK, "[data-act='tm'][data-v='N']"); await pg.wait_for_timeout(500)
            v = await pg.evaluate(VIST)
            if nom in ("iPhone", "Ordinador"): await pg.screenshot(path="/tmp/cap/resum_%s.png" % nom.replace(" ", "_"))
            ok(v and v["boto"] and v["text"] == "Torna al partit", "«Torna al partit» a la vista i a l'abast, sense desplaçar")
            ok(v and v["taula"], "els quatre factors, sencers a la primera vista")
            ok(v and v["plegats"] == [False, False], "possessions i rival, plegats (%s)" % (v or {}).get("plegats"))
            ok(v and v["dins"], "res surt per un costat")
            ok(v and "rellotge continua aturat" in v["nota"], "diu que el rellotge continua aturat («%s»)" % (v or {}).get("nota"))
            f = await pg.evaluate(FILA)
            ok(f and f[0] == "Llançament | 60%3 de 5 | 75%3 de 4" and f[1] == "Pèrdues | 17%1 de 6 | 20%1 de 5" and f[2] == "Porteria | 25%1 de 4 | 25%1 de 4", "«x de y» al costat del percentatge: %s" % f)
            # un toc obre el rival; en tornar a obrir el resum, continua obert
            await pg.evaluate(CLICK, "#ov details.bmore[data-k='riv'] > summary"); await pg.wait_for_timeout(250)
            riv = await pg.evaluate("() => { const d = document.querySelector(\"#ov details.bmore[data-k='riv']\"); return d && d.open ? [...d.querySelectorAll('h3')].map(h => h.textContent) : null; }")
            ok(riv and len(riv) == 4 and riv[0] == "Màxims golejadors del rival", "un toc obre el rival: %s" % riv)
            # tornar al partit: un toc, el rellotge igual
            await pg.evaluate(CLICK, "#ov .bfoot [data-act='close']") or await pg.evaluate(CLOSE); await pg.wait_for_timeout(300)
            st = await pg.evaluate("() => ({ obert: !document.getElementById('ov').hidden, start: window.__peli.m.clock.start, acc: window.__peli.m.clock.acc })")
            ok(not st["obert"] and st["start"] is None and abs(st["acc"] - t0) < 0.01, "un toc i tornes al partit; el rellotge, aturat a %s s (abans %s)" % (st["acc"], t0))
            await pg.evaluate(CLICK, "#board [data-act='menu']"); await pg.wait_for_timeout(250); await pg.evaluate(CLICK, "#ov [data-act='brief']"); await pg.wait_for_timeout(400)
            v2 = await pg.evaluate(VIST)
            ok(v2 and v2["plegats"] == [False, True], "en tornar-lo a obrir, el rival continua obert (%s)" % (v2 or {}).get("plegats"))
            # amb el rellotge en marxa, cap nota
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
            await pg.evaluate(CLICK, "[data-act='clock']"); await pg.wait_for_timeout(300)
            await pg.evaluate(CLICK, "#board [data-act='menu']"); await pg.wait_for_timeout(250); await pg.evaluate(CLICK, "#ov [data-act='brief']"); await pg.wait_for_timeout(400)
            v3 = await pg.evaluate(VIST)
            ok(v3 and not v3["nota"] and await pg.evaluate("() => !!window.__peli.m.clock.start"), "amb el rellotge en marxa, cap nota i continua en marxa")
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
