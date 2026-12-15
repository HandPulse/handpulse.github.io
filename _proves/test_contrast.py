# Contrast dels botons amb text blanc (auditoria P1·11): «Llançament», «Pèrdua», «2 minuts» i el «Rebot» de la porteria han d'arribar
# a 4,5 a 1 (WCAG 2.2 AA, text de mida normal) al tema clar, al fosc i a l'alt contrast. També el verd dels quatre factors (lletra verda
# quan anem millor) s'ha de llegir al tema fosc. Els colors es mesuren tal com els pinta el navegador.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, t, e, d, a, z="9C"): return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": "MP" if a == "PER" else None, "z": z if a != "PER" else None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16, "lv": "com"}
ACTS = [A(1, 60, "N", 7, "G"), A(2, 100, "R", 4, "G"), A(3, 150, "N", 9, "A"), A(4, 200, "R", 8, "G", "6E"), A(5, 260, "N", 7, "PER"), A(6, 300, "R", 4, "A"),
        A(7, 340, "N", 11, "G", "6D"), A(8, 400, "R", 8, "G", "6E"), A(9, 460, "N", 5, "F"), A(10, 520, "R", 10, "PER"), A(11, 580, "N", 9, "G")]
P09 = {"id": "P09", "uid": "uprova9", "rival": "CH Avui", "date": "2026-12-13", "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": ACTS, "seq": len(ACTS), "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "upd": 1, "det": "com"}
def init(hc):
    app = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P09", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "diagQ": 0,
           "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)],
           "index": {"P09": {"rival": "CH Avui", "n": len(ACTS), "upd": 1, "date": "2026-12-13", "comp": "Lliga Catalana", "jor": "9", "done": False, "tr": 0}}}
    if hc: app["hc"] = True
    return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
            "localStorage.setItem('peli-directe:m:P09', " + json.dumps(json.dumps(P09)) + "); }")
# el contrast entre el color de la lletra i el del fons de sota (el primer que no és transparent), amb la fórmula de les WCAG
MESURA = """(s) => { const lin = c => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  const rgb = x => (x.match(/[\\d.]+/g) || []).map(Number), L = c => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const fons = e => { for (let n = e; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor); if (c.length >= 3 && (c.length < 4 || c[3] > 0.5)) return c; } return [255, 255, 255]; };
  return [...document.querySelectorAll(s)].filter(e => e.getBoundingClientRect().width).map(e => { const a = L(rgb(getComputedStyle(e).color)), b = L(fons(e));
    return Math.round(100 * (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)) / 100; }); }"""
CLICK = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
# entra a la pantalla del partit (si l'app s'obre a l'inici)
ENTRA = """async () => { const h = document.querySelector("#home [data-act='partits']"); if (h && h.getBoundingClientRect().width) { h.click(); await new Promise(r => setTimeout(r, 300));
  const g = document.querySelector("#ov [data-act='gomatch']"); if (g) g.click(); await new Promise(r => setTimeout(r, 300)); }
  const c = document.querySelector("#ov [data-act='close']"); if (c && !document.getElementById('ov').hidden) c.click(); await new Promise(r => setTimeout(r, 150));
  const q = document.querySelector('#que'); return !!q && q.getBoundingClientRect().width > 0 && !document.querySelector('#home') || !!q && document.elementFromPoint(q.getBoundingClientRect().left + 5, q.getBoundingClientRect().top + 5) !== null; }"""
UA_IPAD = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
EQUIP = [("tauleta", {"viewport": {"width": 1280, "height": 800}}),
         ("mòbil", {"viewport": {"width": 390, "height": 664}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True})]
TEMES = [("clar", "light", False), ("fosc", "dark", False), ("alt contrast", "light", True)]
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for tnom, scheme, hc in TEMES:
            for nom, dev in EQUIP:
                print("%s · %s:" % (nom, tnom))
                ctx = await b.new_context(color_scheme=scheme, **dev); await ctx.add_init_script(init(hc)); await ctx.route("https://**/*", lambda r: r.abort())
                pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
                await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
                await pg.evaluate(ENTRA)
                vis = await pg.evaluate("() => { const q = document.querySelector('#qui'); if (!q) return false; const r = q.getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + 40); return !!e && q.contains(e); }")
                ok(vis, "la pantalla del partit, a la vista")
                # resum ràpid (temps mort): la lletra verda dels factors en què anem millor
                await pg.evaluate(CLICK, "[data-act='tm'][data-v='N']"); await pg.wait_for_timeout(500)
                pos = await pg.evaluate(MESURA, "#ov .fft td.pos")
                ok(pos and min(pos) >= 4.5, "quatre factors, la lletra verda: %s" % pos)
                await pg.evaluate(CLOSE); await pg.wait_for_timeout(250)
                # els botons de l'acció: «Llançament», «Pèrdua» i «2 minuts»
                await pg.evaluate(CLICK, "[data-act='player'][data-v='3']"); await pg.wait_for_timeout(300)
                for txt, sel in (("Llançament", "#que .ac.qc-LL"), ("Pèrdua", "#que .ac.qc-PER"), ("2 minuts", "#que .ac.qc-2M")):
                    v = await pg.evaluate(MESURA, sel)
                    ok(v and min(v) >= 4.5, "«%s»: %s a 1" % (txt, v))
                # la porteria: el «Rebot» del pal
                await pg.evaluate(CLICK, "#que [data-act='ptype'][data-v='LL']"); await pg.wait_for_timeout(250)
                await pg.evaluate(CLICK, "[data-act='zone'][data-v='9C']"); await pg.wait_for_timeout(300)
                v = await pg.evaluate(MESURA, ".gpz .gpr")
                ok(v and min(v) >= 4.5, "porteria, «Rebot» del pal (%d botons): %s a 1" % (len(v or []), sorted(set(v or []))))
                print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
                await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
