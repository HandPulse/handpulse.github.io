# Sense connexió (auditoria P1·13): l'inici ho diu (l'app funciona igual i ho desa tot a l'aparell; la federació i les actualitzacions
# arribaran quan torni) i l'avís marxa sol quan torna la connexió. Al partit no surt res: no hi ha de molestar.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
R = [{"d": 1, "n": "Porter U", "gk": True}] + [{"d": d, "n": "Jugador " + str(d)} for d in (3, 5, 7, 9)]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "index": {}, "diagQ": 0}
TXT = {"ca": "Sense connexió. L'app funciona igual", "es": "Sin conexión. La app funciona igual", "en": "No connection. The app works the same"}
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for lang, vp in (("ca", {"width": 390, "height": 664}), ("es", {"width": 1280, "height": 800}), ("en", {"width": 360, "height": 700})):
            print("%s, %dx%d:" % (lang, vp["width"], vp["height"]))
            ctx = await b.new_context(viewport=vp); app = dict(APP, lang=lang)
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); }")
            await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700)
            BAR = "() => { const e = document.querySelector('#home .offbar'); if (!e) return null; const r = e.getBoundingClientRect(); return { t: e.textContent, dins: r.width > 0 && r.left >= 0 && r.right <= innerWidth + 1 }; }"
            ok(await pg.evaluate(BAR) is None, "amb connexió, cap avís")
            await ctx.set_offline(True); await pg.wait_for_timeout(400)
            bar = await pg.evaluate(BAR)
            ok(bar is not None and bar["t"].startswith(TXT[lang]) and bar["dins"], "sense connexió, l'avís a l'inici, sencer a la pantalla: «%s…»" % (bar["t"][:60] if bar else None))
            ok(await pg.evaluate("() => document.scrollingElement.scrollWidth <= innerWidth + 1"), "la pàgina no es desplaça de costat")
            await ctx.set_offline(False); await pg.wait_for_timeout(400)
            ok(await pg.evaluate(BAR) is None, "torna la connexió: l'avís marxa sol")
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
