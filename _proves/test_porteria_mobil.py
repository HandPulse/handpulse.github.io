# La porteria (auditoria P1·10, P1·11 i P1·09): als mòbils de l'equip en vertical, els 46 resultats es veuen i es poden tocar sense
# desplaçar la pantalla, al nivell Complet (amb la tècnica a dalt) i a l'Essencial. Cada botó té un nom amb la posició per al lector
# de pantalla, i el que es veu no canvia (Gol, Aturada, Rebot i Fora). I la porteria respecta els botons amagats a «Botons d'acció».
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, copy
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
def P01(det): return {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "2026-12-14", "durada": 30, "part": 1, "clock": {"acc": 400, "start": None}, "gk": 1, "rgk": None, "rivals": [],
                      "acts": [], "seq": 0, "squad": [q["d"] for q in R], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 1, "det": det}
def APP(**x):
    a = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
         "index": {"P01": {"rival": "CH Rival", "n": 0, "upd": 1, "date": "2026-12-14", "done": False, "tr": 0}}}
    a.update(x); return a
def INIT(app, det): return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
                            "localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(P01(det))) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
# un botó es pot tocar si el seu centre és dins la pantalla i no el tapa res
MIRA = """() => { const H = innerHeight, W = innerWidth, q = document.getElementById('que');
  const reach = x => { const r = x.getBoundingClientRect(); const cx = r.left + r.width / 2, cy = r.top + r.height / 2; if (!r.width || cy < 0 || cy > H || cx < 0 || cx > W) return false;
    const t = document.elementFromPoint(cx, cy); return !!t && (t === x || x.contains(t)); };
  const g = [...document.querySelectorAll("[data-act='gres']")], tc = document.querySelector('.gptec button');
  return { n: g.length, ok: g.filter(reach).length, despl: q ? q.scrollHeight - q.clientHeight : 0, tec: tc ? reach(tc) : null }; }"""
NOMS = {"G:3": "Gol, dalt a la dreta", "A:5": "Aturada, a mitja alçada al centre", "P:TL:R": "Pal (Rebot), dalt a l'esquerra",
        "P:R2:F": "Pal (Fora), a la dreta, a mitja alçada", "F:L3": "Fora, a l'esquerra, baix", "F:T": "Fora, dalt al centre"}
async def obre(b, dev, app, det, errs):
    ctx = await b.new_context(**dev); await ctx.add_init_script(INIT(app, det)); await ctx.route("https://**/*", lambda r: r.abort())
    pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
    await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
    await pg.evaluate(TAP, "#home [data-act='partits']"); await pg.wait_for_timeout(250)
    await pg.evaluate(TAP, "#ov [data-act='gomatch'], #ov [data-act='open'][data-v='P01']"); await pg.wait_for_timeout(400)
    return ctx, pg
async def porteria(pg, det):
    await pg.evaluate(TAP, "#qui [data-act='player'][data-v='7']"); await pg.wait_for_timeout(200)
    await pg.evaluate(TAP, "[data-act='ptype'][data-v='LL']"); await pg.wait_for_timeout(250)
    if det != "ess": await pg.evaluate(TAP, "[data-act='zone'][data-v='9C']"); await pg.wait_for_timeout(250)
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        print("A) Els 46 resultats a la vista, sense desplaçar:")
        for det in ("com", "ess"):
            for nom, dev in MOBILS:
                errs = []; ctx, pg = await obre(b, dev, APP(), det, errs)
                await porteria(pg, det)
                r = await pg.evaluate(MIRA)
                ok(r["n"] == 46 and r["ok"] == 46 and r["despl"] <= 1 and (det != "com" or r["tec"]) and not errs,
                   "%s, %s: %d de %d resultats a la vista%s, %d px per desplaçar%s" % (nom, "Complet" if det == "com" else "Essencial", r["ok"], r["n"],
                   (", la tècnica també" if r["tec"] else ", sense la tècnica") if det == "com" else "", r["despl"], (" · errors: %s" % errs) if errs else ""))
                if nom == "iPhone" and det == "com":
                    # B) el nom de cada botó, amb la posició; el que es veu, igual
                    nm = await pg.evaluate("(vs) => vs.map(v => { const e = document.querySelector(\"[data-act='gres'][data-v='\" + v + \"']\"); return e ? [e.getAttribute('aria-label') || '', (e.querySelector('span') || {}).textContent || ''] : null; })", list(NOMS))
                    bons = [v for v, x in zip(NOMS, nm) if x and x[0] == NOMS[v]]
                    vis = sorted(set(x[1] for x in nm if x))
                    ok(len(bons) == len(NOMS), "els botons tenen el nom amb la posició (%d de %d): %s" % (len(bons), len(NOMS), [x[0] for x in nm if x][:3]))
                    ok(vis == ["Aturada", "Fora", "Gol", "Rebot"], "el que es veu no canvia: %s" % vis)
                await ctx.close()
        print("C) Botons amagats:")
        errs = []; ctx, pg = await obre(b, {"viewport": {"width": 1280, "height": 860}}, APP(), "com", errs)
        await pg.evaluate(TAP, "#board [data-act='menu']"); await pg.wait_for_timeout(250); await pg.evaluate(TAP, "#ov [data-act='botons']"); await pg.wait_for_timeout(250)
        tg = await pg.evaluate("() => [...document.querySelectorAll(\"#ov [data-act='acttog']\")].map(x => [x.dataset.v, x.getAttribute('aria-pressed')])")
        ok([x[0] for x in tg] == ["A", "F", "P", "B", "PER"] and all(x[1] == "true" for x in tg), "«Botons d'acció» només té els que fan alguna cosa, tots a la vista: %s" % tg)
        for v in ("A", "P"): await pg.evaluate("(v) => document.querySelector(\"#ov [data-act='acttog'][data-v='\" + v + \"']\").click()", v); await pg.wait_for_timeout(150)
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        await porteria(pg, "com")
        vs = await pg.evaluate("() => [...document.querySelectorAll(\"[data-act='gres']\")].map(x => x.dataset.v)")
        ok(not [v for v in vs if v.startswith("A:") or v.startswith("P:")] and len([v for v in vs if v.startswith("G:")]) == 9 and "B" in vs and "F:T" in vs,
           "amagades l'aturada i el pal: la porteria té %d gols, %d aturades, %d pals, %d fores i %s blocat" % (len([v for v in vs if v.startswith("G:")]), len([v for v in vs if v.startswith("A:")]),
           len([v for v in vs if v.startswith("P:")]), len([v for v in vs if v.startswith("F:")]), "el" if "B" in vs else "sense"))
        await pg.evaluate(TAP, "[data-act='gres'][data-v='G:5']"); await pg.wait_for_timeout(300)
        n = await pg.evaluate("() => window.__peli.m.acts.filter(a => a.a === 'G').length")
        ok(n == 1 and not errs, "es pot apuntar el gol igualment, sense errors (%s)" % (errs or "cap"))
        await ctx.close()
        # D) qui havia tocat «Blocat» quan sortia sempre «amagat» no el perd de la porteria
        errs = []; ctx, pg = await obre(b, {"viewport": {"width": 1280, "height": 860}}, APP(hideActs=["B", "REC"]), "com", errs)
        await porteria(pg, "com")
        ok(await pg.evaluate("() => !!document.querySelector(\"[data-act='gres'][data-v='B']\")") and not errs, "el blocat de la porteria es manté per a qui l'havia tocat abans")
        await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
