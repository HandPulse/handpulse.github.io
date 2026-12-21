# El comptador dels 2 minuts d'una exclusió no passa mai de 2:00 (els delegats van veure 2:04, 21/12/2026).
# L'app atura el rellotge en apuntar un 2'. Abans: l'hora de l'acció s'arrodonia cap amunt (2:01 quiet fins que es tornava a engegar) i, si
# després el rellotge es posava enrere per igualar-lo amb el marcador, l'exclusió quedava més tard que el rellotge (2:04, 2:10…).
# Ara: l'hora mai no és més tard que el rellotge; posar-lo enrere porta les accions de la part a l'hora nova; i el compte enrere mai no passa
# de 2:00 per exclusió, tampoc en partits apuntats abans. Un −1′ tocat per error i un +1′ ho deixen tot com era. Amb la versió 20261218 (1), falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
ROSTER = [{"d": d, "n": "Jugador %d" % d, "gk": d in (1, 12)} for d in range(1, 17)]
def A(i, t, e, d, a):
    return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": None, "g": None, "s": None, "gk": 1, "rgk": 16, "x": 0}
def partit(acc, acts):
    return {"id": "P01", "uid": "uexcl1", "rival": "CH Rival", "date": "2026-12-21", "durada": 30, "part": 1, "clock": {"acc": acc, "start": None}, "gk": 1, "rgk": 16,
            "rivals": [{"d": d} for d in range(1, 17)], "acts": acts, "seq": len(acts), "squad": list(range(1, 17)), "comp": "Lliga"}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "diagQ": 0, "fvM": 2, "fv": 2,
       "roster": ROSTER, "index": {"P01": {"rival": "CH Rival", "n": 0, "upd": 0, "date": "2026-12-21"}}}
def INIT(mm):
    return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) +
            "); localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(mm)) + "); }")
TAP = "(s) => { const e = document.querySelector(s); if (!e) return false; e.click(); return true; }"
BADGE = "(d) => { const b = document.querySelector(\"#qui [data-act='player'][data-v='\" + d + \"'] .sanc .x\"); return b ? b.textContent.replace(/\\u2715/g, '').trim() : ''; }"

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        async def obre(mm, mida=(412, 915)):
            ctx = await b.new_context(viewport={"width": mida[0], "height": mida[1]}); await ctx.add_init_script(INIT(mm))
            await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            await pg.evaluate("() => { const h = document.querySelector('#home [data-act=partits]'); if (h && document.getElementById('home').offsetParent !== null) h.click(); }"); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const g = document.querySelector('#ov [data-act=gomatch]'); if (g) g.click(); }"); await pg.wait_for_timeout(400)
            return ctx, pg
        async def dos_minuts(pg, d):   # jugador › «2 minuts» › (Complet) «No ho sé»
            await pg.evaluate(TAP, "#qui [data-act='player'][data-v='%d']" % d); await pg.wait_for_timeout(120)
            await pg.evaluate(TAP, "[data-act='action'][data-v='2M']"); await pg.wait_for_timeout(120)
            await pg.evaluate("() => { const b = Array.from(document.querySelectorAll('button[data-act=opp]')).filter(x => x.offsetParent !== null && !x.getAttribute('data-v'))[0]; if (b) b.click(); }")
            await pg.wait_for_timeout(250)
        async def enrere10(pg):   # menú del rellotge › «−10″»
            await pg.evaluate(TAP, "[data-act='clockmenu']"); await pg.wait_for_timeout(200)
            await pg.evaluate(TAP, "#ov [data-act='adj'][data-v='-10']"); await pg.wait_for_timeout(200)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"); await pg.wait_for_timeout(200)
        estat = "() => ({ acc: window.__peli.m.clock.acc, run: !!window.__peli.m.clock.start, acts: window.__peli.m.acts.map(a => [a.d, a.a, a.t, a.e]) })"

        print("A) S'apunta un 2' amb el rellotge a 10:00,07 (aturat): el comptador marca 2:00, no 2:01")
        ctx, pg = await obre(partit(600.07, []))
        await dos_minuts(pg, 6)
        e = await pg.evaluate(estat)
        x = [a for a in e["acts"] if a[1] == "2M"]
        ok(x and x[0][2] <= e["acc"] and await pg.evaluate(BADGE, 6) == "2:00", "hora de l'exclusió %s, rellotge %s, comptador %s" % (x and x[0][2], e["acc"], await pg.evaluate(BADGE, 6)))

        print("B) Després es posa el rellotge 10 segons enrere (a l'hora del marcador): continua a 2:00, no 2:10")
        await enrere10(pg)
        e = await pg.evaluate(estat)
        x = [a for a in e["acts"] if a[1] == "2M"]
        ok(await pg.evaluate(BADGE, 6) == "2:00" and -0.11 < x[0][2] - e["acc"] <= 0, "rellotge %s, exclusió passada a %s, comptador %s" % (round(e["acc"], 2), x[0][2], await pg.evaluate(BADGE, 6)))
        await pg.evaluate("() => { const b = Array.from(document.querySelectorAll('[data-act=clock]')).filter(x => x.offsetParent !== null && !x.closest('#ov'))[0]; if (b) b.click(); }")
        await pg.wait_for_timeout(1600)
        t1 = await pg.evaluate(BADGE, 6)
        ok(t1 in ("1:59", "1:58"), "en engegar el rellotge, compta enrere des de 2:00 (%s)" % t1)
        await pg.evaluate(TAP, "#qui [data-act='player'][data-v='7']"); await pg.wait_for_timeout(120)
        await pg.evaluate(TAP, "[data-act='action'][data-v='TG']"); await pg.wait_for_timeout(300)
        e = await pg.evaluate(estat)
        x = [a for a in e["acts"] if a[1] == "2M"][0]; post = [a for a in e["acts"] if a[0] == 7]
        ok(not post or post[0][2] >= x[2], "el que s'apunta després queda després de l'exclusió (%s ≥ %s), com als informes" % (post and post[0][2], x[2]))
        await ctx.close()

        print("C) Un partit apuntat abans d'aquesta versió, amb l'exclusió 4 segons més tard que el rellotge:")
        ctx, pg = await obre(partit(600, [A(1, 604, "N", 6, "2M"), A(2, 604, "R", 9, "2M")]))
        ok(await pg.evaluate(BADGE, 6) == "2:00", "el comptador marca 2:00, no 2:04 (%s)" % await pg.evaluate(BADGE, 6))
        await pg.evaluate(TAP, "#qui [data-act='player'][data-v='6']"); await pg.wait_for_timeout(250)
        tst = await pg.evaluate("() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent : ''; }")
        ok("(2:00)" in tst and "exclòs" in tst, "si es toca el jugador, l'avís també diu 2:00: %s" % tst[:90])
        await pg.evaluate("() => { const b = Array.from(document.querySelectorAll('[data-act=rival]')).filter(x => x.offsetParent !== null)[0]; if (b) b.click(); }"); await pg.wait_for_timeout(300)
        rv = await pg.evaluate("() => { const b = document.querySelector(\"[data-act='rplayer'][data-v='9'] .sanc .x\"); return b ? b.textContent.replace(/\\u2715/g, '').trim() : '(no hi és)'; }")
        ok(rv == "2:00", "al rival, el mateix: 2:00 (%s)" % rv)
        await ctx.close()

        print("D) Al menú del rellotge, −1′ tocat per error i després +1′: tot torna com era")
        ctx, pg = await obre(partit(600, [A(1, 590, "N", 6, "2M"), A(2, 595, "N", 7, "TG")]))
        abans = await pg.evaluate(BADGE, 6)
        await pg.evaluate(TAP, "[data-act='clockmenu']"); await pg.wait_for_timeout(200)
        await pg.evaluate(TAP, "#ov [data-act='adj'][data-v='-60']"); await pg.wait_for_timeout(200)
        mig = await pg.evaluate(estat)
        await pg.evaluate(TAP, "#ov [data-act='adj'][data-v='60']"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"); await pg.wait_for_timeout(200)
        e = await pg.evaluate(estat)
        ok([a[2] for a in mig["acts"]] == [540, 540], "amb el −1′, les dues accions passen a 9:00 (%s)" % [a[2] for a in mig["acts"]])
        ok([a[2] for a in e["acts"]] == [590, 595] and e["acc"] == 600, "amb el +1′, tornen a la seva hora (%s, rellotge %s)" % ([a[2] for a in e["acts"]], e["acc"]))
        ok(abans == "1:50" and await pg.evaluate(BADGE, 6) == "1:50", "el comptador torna a marcar el que marcava (%s → %s)" % (abans, await pg.evaluate(BADGE, 6)))
        await ctx.close()

        print("E) Exclusió i vermella del mateix jugador alhora: 4:00, no més")
        ctx, pg = await obre(partit(600, [A(1, 600, "N", 6, "2M"), A(2, 600, "N", 6, "TV"), A(3, 602, "N", 8, "2M"), A(4, 602, "N", 8, "TV")]), (1280, 800))
        ok(await pg.evaluate(BADGE, 8) in ("", "4:00") and await pg.evaluate("() => window.__peli.m.acts.length") == 4, "les sancions hi són")
        r = await pg.evaluate("() => { const b = document.querySelectorAll('#qui .sanc .x'); return Array.from(b).map(x => x.textContent.replace(/\\u2715/g, '').trim()); }")
        ok(all(v in ("", "4:00") for v in r), "cap comptador passa de 4:00 (%s)" % r)
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
