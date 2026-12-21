# Partits sense acabar i la temporada (auditoria conjunta, pas 5; auditoria 2, F11). Decisió del 16/12/2026: un partit compta a la
# temporada només si s'ha acabat («Fi partit» o el rellotge al final de la 2a part), igual que a la llista de partits. Un partit d'un
# altre dia sense acabar no hi compta, i l'inici ho avisa per continuar-lo o tancar-lo (dos tocs). El cas de l'auditoria: un 2–0 de la
# 1a part, aturat al segon 46, que l'endemà ja sumava una victòria. També: el partit d'exemple que hagi quedat desat fora del mode
# d'exemple no hi compta. Amb la versió 20261216 (3) aquesta prova falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, datetime
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

AVUI = datetime.date.today().isoformat()
ROSTER = [{"d": 1, "n": "Porter", "gk": True}, {"d": 7, "n": "Pol Martí", "gk": False}, {"d": 9, "n": "Àlex Roca", "gk": False}]
def A(i, e, d, a):
    return {"i": i, "t": 20 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None,
            "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
def P(mid, date, acts, part, acc, done):
    x = {"id": mid, "uid": "u" + mid, "rival": "CH " + mid, "date": date, "durada": 30, "part": part, "clock": {"acc": acc, "start": None}, "gk": 1, "rgk": None,
         "rivals": [], "acts": acts, "seq": len(acts), "squad": [1, 7, 9], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 5, "fv": 2}
    if done: x["done"] = True
    return x
P01 = P("P01", "2026-12-14", [A(1, "N", 7, "G"), A(2, "N", 9, "G")], 1, 46, False)                       # el cas de l'auditoria: 2–0, 1a part, 0:46
P02 = P("P02", "2026-12-07", [A(1, "N", 7, "G"), A(2, "R", 4, "G")], 2, 3600, True)                      # acabat amb «Fi partit»: 1–1
P03 = P("P03", "2026-11-30", [A(1, "N", 7, "G"), A(2, "N", 7, "G"), A(3, "R", 4, "G")], 2, 3600, False)  # sense «Fi partit», però el rellotge al final: 2–1
P04 = P("P04", AVUI, [A(1, "N", 9, "G")], 1, 600, False)                                                  # el d'avui, en joc
def IX(mm, done=True):
    x = {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": "Lliga", "jor": "", "lloc": "Casa", "tr": 0,
         "sc": [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "N"), sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == "R")]}
    if done is not None: x["done"] = done
    return x
# el P03 sense «done» a l'índex (dades d'abans): l'app ho mira al partit
APP = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": "P04", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1,
       "index": {"P01": IX(P01, False), "P02": IX(P02, True), "P03": IX(P03, None), "P04": IX(P04, False)}}
P05 = P("P05", "2026-12-12", [A(1, "R", 4, "G")], 2, 1500, False)
APP2 = dict(APP, current=None, index={"P05": IX(P05, False)})
# un partit d'exemple (EX) que ha quedat desat fora del mode d'exemple: acabat (rellotge al final), 3–0
EX = P("EX", "2026-10-12", [A(1, "N", 7, "G"), A(2, "N", 9, "G"), A(3, "N", 7, "G")], 2, 3600, False)
APP3 = dict(APP, current=None, index={"EX": IX(EX, None), "P02": IX(P02, True)})
def init(app, ms):
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app)) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
SUB = "() => { const t = (document.getElementById('rep') || {}).textContent || ''; const m = t.match(/(\\d+) partits?: (\\d+) guanyats?, (\\d+) empatats?, (\\d+) perduts?/); return { sub: m ? m.slice(1).map(Number) : null, t: t }; }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(app, ms):
            ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init(app, ms)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
            return ctx, pg
        async def temporada(pg):
            await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; window.__peli.openReport(); }"); await pg.wait_for_timeout(800)
            r = await pg.evaluate(SUB)
            await pg.evaluate("() => { const b = document.querySelector('#rep [data-act=\"rclose\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(300)
            return r
        ctx, pg = await obre(APP, [P01, P02, P03, P04])

        print("A) La temporada compta els partits acabats, com la llista:")
        r = await temporada(pg)
        ok(r["sub"] == [2, 1, 1, 0], "2 partits: el P02 (1–1, «Fi partit») i el P03 (2–1, rellotge al final); ni el 2–0 aturat al segon 46 ni el d'avui (%s)" % r["sub"])
        ok("Un partit d'un altre dia està sense acabar i no hi compta" in r["t"] and "El partit en joc encara no hi compta" in r["t"], "la nota diu per què no hi són")
        await pg.evaluate("() => { const b = document.querySelector('#home [data-act=\"partits\"]'); if (b) b.click(); }"); await pg.wait_for_timeout(400)
        ls = await pg.evaluate("""() => { const o = document.getElementById('ov'), secs = [...o.querySelectorAll('.hsec, .mitem')], out = {}; let cur = '';
          secs.forEach(e => { if (e.classList.contains('hsec')) cur = e.textContent.trim(); else (out[cur] = out[cur] || []).push(e.dataset.v); }); return out; }""")
        ok("P01" in (ls.get("Sense acabar") or []) and "P03" not in (ls.get("Sense acabar") or []), "la llista coincideix: el P01 és «Sense acabar» i el P03, acabat (%s)" % ls)
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)

        print("B) L'avís de l'inici i la finestra:")
        bar = await pg.evaluate("() => { const b = document.querySelector('#home .unfbar'); return b ? b.textContent.replace(/\\s+/g, ' ').trim() : ''; }")
        ok("P01 contra CH P01 (14/12) està sense acabar" in bar and "Revisa'l" in bar, "a l'inici: «%s»" % bar)
        await pg.evaluate("() => document.querySelector('#home [data-act=\"unfrev\"]').click()"); await pg.wait_for_timeout(400)
        c = await pg.evaluate("() => ({ h: (document.querySelector('#ov h2') || {}).textContent || '', cards: [...document.querySelectorAll('#ov .vercard')].map(x => x.textContent.replace(/\\s+/g, ' ')) })")
        ok(c["h"] == "Partits sense acabar" and len(c["cards"]) == 1 and "2–0" in c["cards"][0] and "1a part" in c["cards"][0] and "00:46" in c["cards"][0], "la finestra ensenya el P01: %s" % c["cards"][:1])
        await pg.evaluate("() => document.querySelector('#ov [data-act=\"unfclose\"][data-v=\"P01\"]').click()"); await pg.wait_for_timeout(300)
        t1 = await pg.evaluate("() => (document.querySelector('#ov [data-act=\"unfclose\"][data-v=\"P01\"]') || {}).textContent || ''")
        e1 = await pg.evaluate("() => !!window.__peli.matchOf('P01').done")
        ok("Toca un altre cop: compta amb 2–0" in t1 and not e1, "el primer toc només demana confirmació (%s)" % t1)
        await pg.evaluate("() => document.querySelector('#ov [data-act=\"unfclose\"][data-v=\"P01\"]').click()"); await pg.wait_for_timeout(500)
        e2 = await pg.evaluate("() => ({ done: !!window.__peli.matchOf('P01').done, ix: !!window.__peli.app.index.P01.done, ov: !document.getElementById('ov').hidden, toast: (document.getElementById('toast') || {}).textContent || '', bar: !!document.querySelector('#home .unfbar') })")
        ok(e2["done"] and e2["ix"] and "P01 tancat: ja compta a la temporada" in e2["toast"], "el segon toc el tanca (%s)" % e2["toast"][:60])
        ok(not e2["ov"] and not e2["bar"], "la finestra es tanca i l'avís de l'inici ja no hi és")
        r = await temporada(pg)
        ok(r["sub"] == [3, 2, 1, 0], "ara la temporada compta 3 partits, amb el 2–0 (%s)" % r["sub"])
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("C) «Continua'l»:")
        ctx, pg = await obre(APP2, [P05])
        await pg.evaluate("() => document.querySelector('#home [data-act=\"unfrev\"]').click()"); await pg.wait_for_timeout(400)
        await pg.evaluate("() => document.querySelector('#ov [data-act=\"open\"][data-v=\"P05\"]').click()"); await pg.wait_for_timeout(600)
        r = await pg.evaluate("() => ({ m: window.__peli.m ? window.__peli.m.id : null, qui: document.querySelectorAll(\"#qui [data-act='player']\").length })")
        ok(r["m"] == "P05" and r["qui"] > 0, "obre el partit per continuar apuntant (%s)" % r)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()

        print("D) Un partit d'exemple que ha quedat desat fora del mode d'exemple:")
        ctx, pg = await obre(APP3, [EX, P02])
        r = await temporada(pg)
        ok(r["sub"] == [1, 0, 1, 0], "la temporada només compta el P02, no el 3–0 de l'exemple (%s)" % r["sub"])
        await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; window.__peli.openReport(); }"); await pg.wait_for_timeout(600)
        o = await pg.evaluate("() => [...document.querySelectorAll('#repsel option')].map(x => x.value)")
        bar = await pg.evaluate("() => !!document.querySelector('#home .unfbar')")
        ok("EX" not in o and "P02" in o and not bar, "ni surt al selector de l'informe ni a l'avís de l'inici (%s)" % o)
        ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
