# Els nivells de detall (auditoria P1·09): el text de cada nivell diu els tocs que costa de veritat un gol (comptats apuntant-lo:
# Essencial 3, Ràpid 4 i Complet 4) i el peu del Ràpid ja no diu «sense porteria». La benvinguda, traduïda (abans sortia en català).
import os, re
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
R = [{"d": 1, "n": "Porter U", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9, 11)]
def P01(det): return {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "2026-12-14", "durada": 30, "part": 1, "clock": {"acc": 400, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
                      "acts": [], "seq": 0, "squad": [q["d"] for q in R], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 1, "det": det}
def APP(lang="ca"): return {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": lang,
                            "index": {"P01": {"rival": "CH Rival", "n": 0, "upd": 1, "date": "2026-12-14", "done": False, "tr": 0}}}
def INIT(app, mm=None): return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
                                ("localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(mm)) + "); " if mm else "") + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
NOM = {"ess": "Essencial", "rap": "Ràpid", "com": "Complet"}
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for det in ("ess", "rap", "com"):
            ctx = await b.new_context(viewport={"width": 390, "height": 664}, device_scale_factor=2, is_mobile=True, has_touch=True); await ctx.add_init_script(INIT(APP(), P01(det)))
            await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
            await pg.evaluate(TAP, "#home [data-act='partits']"); await pg.wait_for_timeout(250)
            await pg.evaluate(TAP, "#ov [data-act='gomatch'], #ov [data-act='open'][data-v='P01']"); await pg.wait_for_timeout(400)
            # el que diu el nivell
            await pg.evaluate(TAP, "[data-act='detall']"); await pg.wait_for_timeout(250)
            info = await pg.evaluate("() => (document.querySelector('#ov .detinfo') || {}).textContent || ''")
            await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
            dit = re.match(r"(\d+) tocs", info)
            # el que costa: un gol del 7 (jugador, «Llançament», la zona si n'hi ha i el gol a la porteria)
            tocs = 0
            for s in ["#qui [data-act='player'][data-v='7']", "[data-act='ptype'][data-v='LL']", "[data-act='zone'][data-v='9C']", "[data-act='gres'][data-v='G:5']"]:
                if await pg.evaluate("() => window.__peli.m.acts.filter(a => a.a === 'G').length") > 0: break
                if await pg.evaluate(TAP, s): tocs += 1
                await pg.wait_for_timeout(250)
            gols = await pg.evaluate("() => window.__peli.m.acts.filter(a => a.a === 'G').length")
            ok(gols == 1 and dit and int(dit.group(1)) == tocs, "%s: el text diu «%s» i el gol ha costat %d tocs" % (NOM[det], info[:60] + "…", tocs))
            if det == "rap":
                peu = await pg.evaluate("() => (document.querySelector('.fastnote') || {}).textContent || ''")
                ok(peu == "Ràpid: sense preguntes de detall", "el peu del Ràpid diu «%s»" % peu)
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        # la benvinguda, en castellà (abans sortia en català a tots els idiomes)
        ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT({"v": 1, "roster": [], "durada": 30, "current": None, "index": {}, "lang": "es"}))
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); await pg.goto(HP_URL); await pg.wait_for_timeout(600)
        await pg.evaluate("() => { const e = document.querySelector(\"#ov [data-act='gend']\"); if (e) e.click(); }"); await pg.wait_for_timeout(300)
        t = await pg.evaluate("() => (document.querySelector('#ov h2 + p') || document.querySelector('#ov p') || {}).textContent || ''")
        ok(t.startswith("Registra el partido en directo con pocos toques (tres o cuatro"), "benvinguda en castellà: «%s»" % t[:70])
        await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
