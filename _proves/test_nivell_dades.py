# El nivell de detall a les dades (auditoria P2·16A): cada acció desa el nivell amb què s'ha apuntat; al Complet, el «Directe» que no
# s'ha triat es desa com a tal i a «Per tècnica» surt a part («Sense indicar»); l'informe diu quan el partit s'ha apuntat a Ràpid o
# Essencial i què no s'hi pregunta, i no dona per zero el que no s'ha preguntat (recuperacions i blocatges de cada jugador: «–»).
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
R = [{"d": 1, "n": "Porter U", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9, 11)]
def A(i, t, e, d, a, **x):
    r = {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    r.update(x); return r
def P01(det, acts=None): return {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "__AVUI__", "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
                                 "acts": acts or [], "seq": len(acts or []), "squad": [q["d"] for q in R], "comp": "Lliga", "jor": "", "upd": 1, "det": det}
def APP(): return {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": R, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
                   "index": {"P01": {"rival": "CH Rival", "n": 0, "upd": 1, "date": "__AVUI__", "done": False, "tr": 0}}}
def INIT(mm): return ("window.__hpTest = true; const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + js(APP()) + "); " +
                      "localStorage.setItem('peli-directe:m:P01', " + js(mm) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
KEY = "(lab) => { const k = [...document.querySelectorAll('#rep .rs-claus .key')].find(x => (x.querySelector('span') || {}).textContent === lab); return k ? k.querySelector('i').textContent : null; }"
NOTA = "() => [...document.querySelectorAll('#rep .lvnote')].map(x => x.textContent)"
async def gol(pg, d, sec, tec=None, zona=True):
    await pg.evaluate(TAP, "#qui [data-act='player'][data-v='%d']" % d); await pg.wait_for_timeout(150)
    await pg.evaluate(TAP, "[data-act='ptype'][data-v='LL']"); await pg.wait_for_timeout(200)
    if zona: await pg.evaluate(TAP, "[data-act='zone'][data-v='9C']"); await pg.wait_for_timeout(200)
    if tec: await pg.evaluate(TAP, "[data-act='tech'][data-v='%s']" % tec); await pg.wait_for_timeout(120)
    await pg.evaluate(TAP, "[data-act='gres'][data-v='G:%d']" % sec); await pg.wait_for_timeout(250)
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(mm):
            ctx = await b.new_context(viewport={"width": 1280, "height": 860}); await ctx.add_init_script(INIT(mm)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
            await pg.evaluate(TAP, "#home [data-act='partits']"); await pg.wait_for_timeout(200)
            await pg.evaluate(TAP, "#ov [data-act='gomatch'], #ov [data-act='open'][data-v='P01']"); await pg.wait_for_timeout(350)
            return ctx, pg, errs
        async def informe(pg):
            await pg.evaluate("() => { window.__peli.rep.sel = 'P01'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
        print("A) Apuntant: el nivell i la tècnica de cada acció")
        ctx, pg, errs = await obre(P01("com"))
        await gol(pg, 7, 5); await gol(pg, 9, 3, "ROS")
        await pg.evaluate(TAP, "[data-act='detall']"); await pg.wait_for_timeout(200); await pg.evaluate(TAP, "#ov [data-act='detset'][data-v='rap']"); await pg.wait_for_timeout(200); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
        await gol(pg, 7, 1)
        ac = await pg.evaluate("() => window.__peli.m.acts.filter(a => a.a === 'G').map(a => [a.d, a.lv || null, a.tc || null, a.tcd || null])")
        ok(ac == [[7, "com", "DIR", 1], [9, "com", "ROS", None], [7, "rap", None, None]], "desat: %s" % ac)
        await informe(pg)
        tec = await pg.evaluate("() => [...document.querySelectorAll('#rep .repcard.tec tr')].slice(1).map(r => [...r.cells].map(c => c.textContent).join(' | '))")
        ok(tec == ["Nosaltres · Rosca | 1 | 1 | 100%", "Nosaltres · Sense indicar | 1 | 1 | 100%"], "«Per tècnica»: %s" % tec)
        nt = await pg.evaluate(NOTA)
        ok(len(nt) == 1 and nt[0].startswith("Part del partit s'ha apuntat al nivell Ràpid."), "resum: «%s»" % (nt[0][:70] + "…" if nt else "cap nota"))
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        print("B) Un partit apuntat a Ràpid")
        ctx, pg, errs = await obre(P01("rap", [A(1, 60, "N", 7, "G", lv="rap"), A(2, 120, "N", 9, "PER", k="MP", z=None, g=None, lv="rap"), A(3, 200, "R", 4, "G", lv="rap")]))
        await informe(pg)
        nt = await pg.evaluate(NOTA); rec = await pg.evaluate(KEY, "Pèrdues")
        ok(len(nt) == 1 and nt[0].startswith("Partit apuntat al nivell Ràpid. A Ràpid i Essencial no es pregunta la tècnica") and rec is not None and rec.startswith("recuperacions –"),
           "resum: nota «%s» · pèrdues: «%s»" % (nt[0][:45] + "…" if nt else "cap", rec))
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='jugadors']"); await pg.wait_for_timeout(400)
        cel = await pg.evaluate("() => ['jug:7:REC', 'jug:7:BLQ', 'jug:9:PER'].map(k => (document.querySelector('#rep [data-k=\"' + k + '\"]') || {}).textContent)")
        nj = await pg.evaluate(NOTA)
        ok(cel == ["–", "–", "1"] and len(nj) >= 1, "jugadors: recuperacions i blocatges «–» (no preguntats), pèrdues %s; nota a dalt de la taula: %s" % (cel, "sí" if nj else "no"))
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        print("C) Un partit d'abans, apuntat a Complet")
        ctx, pg, errs = await obre(P01("com", [A(1, 60, "N", 7, "G"), A(2, 120, "N", 9, "PER", k="MP", z=None, g=None), A(3, 200, "R", 4, "G")]))
        await informe(pg)
        nt = await pg.evaluate(NOTA); rec = await pg.evaluate(KEY, "Pèrdues")
        await pg.evaluate(TAP, "#rep [data-act='rtab'][data-v='jugadors']"); await pg.wait_for_timeout(400)
        cel = await pg.evaluate("() => (document.querySelector('#rep [data-k=\"jug:7:REC\"]') || {}).textContent")
        ok(not nt and rec is not None and rec.startswith("recuperacions 0") and cel == "0", "cap nota, i els zeros són zeros: «%s» · %s" % (rec, cel))
        ok(not errs, "sense errors (%s)" % (errs or "cap")); await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
