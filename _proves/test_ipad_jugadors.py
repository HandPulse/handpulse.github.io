# Apuntar jugadors a mà a l'iPad, a l'iPhone i al Mac (Safari) — des del 8/12/2026
# Al Safari, tocar un botó no treu el focus del camp on s'escrivia, i una finestra no es torna a dibuixar mentre s'hi escriu.
# Abans, a l'iPad, «+ Afegeix un jugador» no afegia la fila, el × no treia el jugador de la pantalla i el que s'escrivia anava
# a parar a una altra fila: en desar, la plantilla quedava malament («s'encalla»). Aquí es toca com ho fa el Safari (el camp
# queda enfocat i el clic arriba al botó sense moure el focus) i, al Pixel, amb clics de veritat (com Chrome).
# Es prova: la plantilla des de zero (afegir, treure, cos tècnic i desar), el jugador afegit a «Partit nou» i els jugadors del rival.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": [], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1}
INIT = "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }"
# el toc del Safari: el clic arriba al botó i el focus es queda on era
SAFARI = "(sel) => { const b = [...document.querySelectorAll(sel)].pop(); if (!b) return false; b.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
ACT = "(a) => { const b = document.createElement('button'); b.setAttribute('data-act', a); document.body.appendChild(b); b.click(); b.remove(); }"
ROWS = "(id) => [...document.querySelectorAll('#' + id + ' .rrow')].map(r => (r.querySelector('.rd').value + ' ' + r.querySelector('.rn').value).trim())"
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, txt):
            nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
        for nom, dev, safari in (("iPad (6a gen.)", p.devices["iPad (gen 6)"], True), ("iPad horitzontal", p.devices["iPad (gen 6) landscape"], True),
                                 ("iPhone", p.devices["iPhone 13"], True), ("Pixel (Chrome)", p.devices["Pixel 7"], False)):
            b = await p.chromium.launch(); ctx = await b.new_context(**dev); await ctx.add_init_script(INIT)
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
            async def tap(sel):
                if safari: r = await pg.evaluate(SAFARI, sel)
                else:
                    loc = pg.locator(sel).last; r = await loc.count() > 0
                    if r: await loc.click()
                await pg.wait_for_timeout(120); return r
            async def escriu(sel, txt):
                await pg.locator(sel).last.focus(); await pg.keyboard.press("End"); await pg.keyboard.type(txt); await pg.wait_for_timeout(40)
            print(nom + ":")
            # ---- 1) la plantilla des de zero
            await pg.evaluate("() => { const ov = document.getElementById('ov'), c = ov.querySelector(\"[data-act='close']\"); if (!ov.hidden && c) c.click(); }")
            await pg.evaluate(ACT, "roster"); await pg.wait_for_timeout(200)
            JUG = [("1", "Pol", "POR"), ("7", "Eric", ""), ("9", "Lluc", ""), ("10", "Joan", "")]
            for d, n, pos in JUG:
                await tap("#ov [data-act='radd']")
                foc = await pg.evaluate("() => { const r = [...document.querySelectorAll('#rrows .rrow')].pop(); return !!r && document.activeElement === r.querySelector('.rd'); }")
                if foc: await pg.keyboard.type(d)
                else: await escriu("#rrows .rrow .rd", d)
                await escriu("#rrows .rrow .rn", n)
                if pos:
                    await pg.locator("#rrows .rrow .rp").last.select_option(pos); await escriu("#rrows .rrow .rn", "")
            f1 = await pg.evaluate(ROWS, "rrows")
            ok(f1 == ["1 Pol", "7 Eric", "9 Lluc", "10 Joan"], "«+ Afegeix un jugador» (amb el camp encara enfocat) afegeix una fila cada vegada: %s" % f1)
            # treure el 9 amb el × mentre s'escriu a la fila del 10
            await pg.locator("#rrows .rrow .rn").last.focus()
            await tap("#rrows .rrow:nth-child(3) [data-act='rdel']")
            f2 = await pg.evaluate(ROWS, "rrows")
            ok(f2 == ["1 Pol", "7 Eric", "10 Joan"], "el × treu el jugador de la pantalla: %s" % f2)
            await escriu("#rrows .rrow .rn", " B")
            f3 = await pg.evaluate(ROWS, "rrows")
            ok(f3 == ["1 Pol", "7 Eric", "10 Joan B"], "el que s'escriu després va a la fila que toca: %s" % f3)
            # el cos tècnic: «+ Afegeix entrenador…» amb el camp del jugador enfocat
            await pg.locator("#rrows .rrow .rn").last.focus()
            await tap("#ov [data-act='sadd']")
            ns = await pg.evaluate("() => document.querySelectorAll('#srows .srow').length")
            ok(ns == 1, "«+ Afegeix entrenador, delegat o oficial» afegeix la fila (%d)" % ns)
            if ns: await escriu("#srows .srow input", "Marta")
            # Desa la plantilla, amb el camp encara enfocat
            await tap("#ov [data-act='rsave']"); await pg.wait_for_timeout(250)
            st = await pg.evaluate("() => { const ov = document.getElementById('ov'), a = window.__peli.app; return { ov: ov.hidden ? '(tancada)' : ((ov.querySelector('h2') || {}).textContent || '').trim(), roster: a.roster.map(q => q.d + ' ' + q.n + (q.gk ? ' (porter)' : '')), staff: (a.staff || []).map(x => x.n), sy: scrollY, msg: ((document.getElementById('rmsg') || {}).textContent || '') }; }")
            ok(st["roster"] == ["1 Pol (porter)", "7 Eric", "10 Joan B"] and st["staff"] == ["Marta"], "Desa: la plantilla queda bé %s · cos tècnic %s %s" % (st["roster"], st["staff"], st["msg"]))
            ok(st["ov"] == "Partit nou" and st["sy"] == 0, "després de desar, va a «Partit nou» i la pàgina no queda desplaçada (%s · %s px)" % (st["ov"], st["sy"]))
            # ---- 2) «Partit nou»: un jugador afegit a mà (dorsal i nom) i començar
            await pg.evaluate("() => { const s = document.getElementById('nfix'); if (s) { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } }")
            await escriu("#nriv", "CH Prova")
            await tap("#ov [data-act='sqall']")
            await escriu("#sqd", "15"); await escriu("#sqn", "Nou")
            await tap("#ov [data-act='sqadd']")
            sq = await pg.evaluate("() => ({ on: [...document.querySelectorAll('#sqgrid .sq.on')].map(x => +x.getAttribute('data-v')), roster: window.__peli.app.roster.map(q => q.d), camp: document.getElementById('sqd').value })")
            ok(15 in sq["roster"] and 15 in sq["on"] and sq["camp"] == "", "«Afegeix» a Partit nou: el 15 entra a la plantilla i queda convocat (%s)" % sq)
            await escriu("#sqn", "")
            await tap("#ov [data-act='nstart']"); await pg.wait_for_timeout(300)
            mm = await pg.evaluate("() => { const m = window.__peli.m; return m ? { squad: m.squad, rival: m.rival } : null; }")
            ok(bool(mm) and mm["squad"] == [1, 7, 10, 15] and mm["rival"] == "CH Prova", "«Comença el partit» amb el camp enfocat: %s" % mm)
            # ---- 3) els jugadors del rival
            await pg.evaluate("() => { const ov = document.getElementById('ov'), c = ov.querySelector(\"[data-act='close']\"); if (!ov.hidden && c) c.click(); }")
            await pg.evaluate(ACT, "rivals"); await pg.wait_for_timeout(200)
            for d, n in (("1", "Porter Rival"), ("5", "Rival Cinc"), ("8", "Rival Vuit")):
                await tap("#ov [data-act='vadd']")
                foc = await pg.evaluate("() => { const r = [...document.querySelectorAll('#vrows .rrow')].pop(); return !!r && document.activeElement === r.querySelector('.rd'); }")
                if foc: await pg.keyboard.type(d)
                else: await escriu("#vrows .rrow .rd", d)
                await escriu("#vrows .rrow .rn", n)
            v1 = await pg.evaluate(ROWS, "vrows")
            await tap("#vrows .rrow:nth-child(2) [data-act='vdel']")
            v2 = await pg.evaluate(ROWS, "vrows")
            ok(v1 == ["1 Porter Rival", "5 Rival Cinc", "8 Rival Vuit"] and v2 == ["1 Porter Rival", "8 Rival Vuit"], "jugadors del rival: afegir %s i treure %s" % (v1, v2))
            await escriu("#vrows .rrow .rn", " B")
            await tap("#ov [data-act='rvsave']"); await pg.wait_for_timeout(250)
            rv = await pg.evaluate("() => ({ rivals: window.__peli.m.rivals.map(q => q.d + ' ' + q.n), ov: document.getElementById('ov').hidden, sy: scrollY })")
            ok(rv["rivals"] == ["1 Porter Rival", "8 Rival Vuit B"] and rv["ov"] and rv["sy"] == 0, "Desa els jugadors del rival: %s" % rv)
            print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
