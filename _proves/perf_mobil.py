# Velocitat en un mòbil de gamma mitjana (processador 4 vegades més lent): obrir l'app, cada toc en un partit de 250 accions, informe i fitxa.
# Les dades porten la llista del rival en el format antic ([dorsal, nom]): l'app la converteix i els noms surten (auditoria 3·A6).
# Des del 16/12/2026 passa amb la resta de proves, amb límits amplis (per a l'ordinador de proves de GitHub): si un toc o l'informe
# es tornen molt més lents, surt en vermell.
import asyncio, json, random, sys, os
from playwright.async_api import async_playwright
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
random.seed(11)
DS = [1, 2, 3, 4, 6, 9, 12, 13, 15, 17, 21, 24, 28, 31, 32, 33]
ROSTER = [{"d": d, "n": "Jugador Número " + str(d), "gk": d in (1, 12)} for d in DS]
RIV = [[d, "Rival " + str(d)] for d in (3, 5, 7, 8, 10, 11, 14, 16, 18, 20, 22, 23, 25, 30)]
def acts(n):
    out = []
    for i in range(n):
        a = random.choice(["G", "G", "A", "F", "P", "PER", "BLQ", "2M", "G", "A", "TG"]); e = random.choice(["N", "N", "R"])
        d = random.choice(DS[1:]) if e == "N" else random.choice(RIV)[0]
        x = {"i": i + 1, "t": 13 * (i + 1), "p": 1 if i < n // 2 else 2, "e": e, "d": d, "a": a, "k": random.choice(["MP", "PS", "CM", "FA"]) if a == "PER" else None,
             "z": random.choice(["9C", "6C", "9D", "7M"]) if a in ("G", "A", "F", "P") else None, "g": random.randint(1, 9) if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
        if a == "PER" and x["k"] in ("MP", "CM", "FA"): x["od"] = random.choice(RIV)[0] if e == "N" else random.choice(DS[1:])
        if a == "2M": x["od"] = random.choice(RIV)[0] if e == "N" else random.choice(DS[1:])
        if a == "P": x["rbe"] = random.choice(["N", "R"]); x["rbd"] = 4
        if x["z"] == "7M": x["pv"] = random.choice(DS[1:]) if e == "N" else 7
        out.append(x)
    return out
MS = []
for k in range(16):
    mid = "P%02d" % (k + 1); n = 250 if k == 15 else 150
    MS.append({"id": mid, "rival": "Rival " + mid, "date": "2026-%02d-%02d" % (9 + k // 10, 1 + (k % 10) * 3), "durada": 30, "part": 2, "clock": {"acc": 3600 if k < 15 else 1700, "start": None},
               "gk": 1, "rgk": 16, "rivals": RIV, "acts": acts(n), "seq": n, "squad": DS, "upd": 1, "det": "com"})
IDX = {mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 1, "sc": [0, 0], "date": mm["date"], "comp": "Lliga", "jor": "", "lloc": "", "done": mm["id"] != "P16", "tr": 0} for mm in MS}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P16", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1, "index": IDX}
LIM = {"obrir": 15000, "toc90": 700, "informe": 9000, "fitxa": 9000}   # ms, amb el processador 4 vegades més lent
INIT = "window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); " + \
    "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in MS) + "}"
CLICK = "(s) => { const e = [...document.querySelectorAll(s)].find(x => x.getBoundingClientRect().width); if (!e) return -1; const t0 = performance.now(); e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return performance.now() - t0; }"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(**p.devices["Pixel 7"]); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(800)   # primera càrrega: es desen les dades
        cdp = await ctx.new_cdp_session(pg); await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        t0 = await pg.evaluate("() => performance.now()")
        await pg.reload(); await pg.wait_for_selector("#qui [data-act='player']", timeout=20000)
        obrir = await pg.evaluate("() => performance.now()")
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"); await pg.wait_for_timeout(200)
        ts = []
        async def tap(sel):
            ts.append(await pg.evaluate(CLICK, sel)); await pg.wait_for_timeout(30)
        # la manera d'apuntar d'ara (des del novembre): jugador, «Llançament», zona i la porteria (resultat i on ha anat); o una pèrdua
        for k in range(24):
            await tap("#qui [data-act='player'][data-v='%d']" % DS[1 + k % 14])
            await tap("#que [data-act='action'][data-v='PER']" if k % 4 == 3 else "#que [data-act='ptype'][data-v='LL']")
            for _ in range(8):
                st = await pg.evaluate("() => window.__peli.step()")
                if st == "zona": await tap("[data-act='zone'][data-v='9C']")
                elif st == "resultat": await tap("#que [data-act='gres'][data-v='%s']" % ["G:5", "A:5", "G:3"][k % 3])
                elif st == "porteria": await tap("[data-act='goal'][data-v='5']")
                elif st == "tipus": await tap("[data-act='tipus'][data-v='MP']")
                elif st == "opp": await tap("#on [data-act='opp']")
                elif st in ("qui", "cap"): break
                else:   # una pregunta que aquest guió no fa: es cancel·la l'acció perquè no bloquegi les següents
                    await pg.evaluate("() => { const c = document.querySelector('[data-act=\"cancel\"]'); if (c) c.click(); }"); await pg.wait_for_timeout(30); break
        ts = [x for x in ts if x >= 0]; ts.sort()
        # al mòbil, «Informe» és dins de «Més» (des del 17/12/2026)
        await pg.evaluate(CLICK, "#foot [data-act='fmes']"); await pg.wait_for_timeout(200)
        rep = await pg.evaluate(CLICK, "#ov [data-act='report']"); await pg.wait_for_timeout(300)
        tabs = []
        for t in ("jugadors", "parcials", "rival", "compara"):
            tabs.append((t, round(await pg.evaluate("(v) => { const e = [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === v); if (!e) return -1; const t0 = performance.now(); e.click(); return performance.now() - t0; }", t))))
            await pg.wait_for_timeout(100)
        await pg.evaluate("(v) => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === v).click()", "jugadors"); await pg.wait_for_timeout(150)
        fx = await pg.evaluate(CLICK, "#rep table.rt [data-act='pfitxa']")
        print("Mòbil de gamma mitjana (processador ×4 més lent) · partit en curs de 250 accions · temporada de 16 partits")
        print("  obrir l'app: %d ms" % round(obrir))
        print("  cada toc: mitjana %d ms · el 90%% per sota de %d ms · el més lent %d ms (%d tocs)" % (round(sum(ts) / len(ts)), round(ts[int(len(ts) * 0.9)]), round(ts[-1]), len(ts)))
        print("  obrir l'informe: %d ms · pestanyes: %s · fitxa d'un jugador: %d ms" % (round(rep), ", ".join("%s %d ms" % x for x in tabs), round(fx)))
        print("  mida de l'app: %d kB · errors: %s" % (os.path.getsize(FITX) // 1024, errs or "cap"))
        # la llista del rival (format antic a les dades): noms, mai «undefined»
        riv = await pg.evaluate("() => ({ r: (window.__peli.m && window.__peli.m.rivals || []).filter(x => x && typeof x === 'object' && !Array.isArray(x) && x.n).length, u: document.body.innerText.indexOf('undefined') })")
        mal = 0
        def ok(c, txt):
            nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
        ok(riv["r"] == len(RIV) and riv["u"] < 0, "la llista del rival en format antic es converteix (%d noms) i no surt «undefined»" % riv["r"])
        ok(obrir < LIM["obrir"], "obrir l'app per sota de %d ms (%d)" % (LIM["obrir"], obrir))
        ok(len(ts) >= 60 and ts[int(len(ts) * 0.9)] < LIM["toc90"], "el 90%% dels tocs per sota de %d ms (%d)" % (LIM["toc90"], ts[int(len(ts) * 0.9)] if ts else -1))
        ok(0 <= rep < LIM["informe"] and all(0 <= x[1] < LIM["informe"] for x in tabs), "l'informe i les pestanyes per sota de %d ms" % LIM["informe"])
        ok(0 <= fx < LIM["fitxa"], "la fitxa d'un jugador per sota de %d ms (%d)" % (LIM["fitxa"], fx))
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
