# La primera obertura i l'exemple (auditoria P1·12A): la benvinguda primer, amb «Prova-ho en un minut» al capdamunt; l'exemple ensenya
# tres passos (un gol, una correcció i una aturada) que es marquen sols en fer-los, i a dalt «Exemple 0/3»…«Exemple ✓» sempre a la
# vista; a l'inici, una barra diu que és un exemple. Res de l'exemple es barreja amb les dades de debò: un partit nou fet durant
# l'exemple no demana còpia i s'esborra en sortir-ne, l'assistència i el cos tècnic tornen com eren, i per posar l'equip de la
# federació (o recuperar una còpia) primer se surt de l'exemple.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
APP = {"v": 1, "durada": 30, "current": None, "roster": [], "seen": 1, "gkFixAt": "x", "index": {}, "lang": "ca", "diagQ": 0}
INIT = "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }"
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
MODAL = "() => { const o = document.getElementById('ov'); return o.hidden ? null : ((o.querySelector('h2') || {}).textContent || '?'); }"
XIP = "() => { const e = document.querySelector('#board .demochip'); if (!e) return null; const r = e.getBoundingClientRect(); return { t: e.textContent, vis: r.width > 0 && r.left >= 0 && r.right <= innerWidth + 1 && r.top >= 0 }; }"
TOAST = "() => document.getElementById('toast').textContent"
EQUIP = [("iPhone", {"viewport": {"width": 390, "height": 664}, "is_mobile": True, "has_touch": True}), ("Galaxy S23", {"viewport": {"width": 360, "height": 700}, "is_mobile": True, "has_touch": True}),
         ("Tauleta", {"viewport": {"width": 1280, "height": 800}, "has_touch": True})]
async def accio(pg, *sels):
    for s in sels: await pg.evaluate(T, s); await pg.wait_for_timeout(180)
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for k, (nom, dev) in enumerate(EQUIP):
            print(nom + ":")
            ctx = await b.new_context(**dev); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.wait_for_timeout(700)
            # A) la benvinguda, primer, amb l'ordre nou
            acts = await pg.evaluate("() => [...document.querySelectorAll('#ov .list > button')].map(b => b.getAttribute('data-act'))")
            ok(await pg.evaluate(MODAL) == "Benvingut a HandPulse" and acts[:1] == ["demo"] and acts[-1:] == ["guide"] and "backup" in acts and ("team" in acts or "roster" in acts),
               "primera obertura: la benvinguda (%s)" % ", ".join(acts))
            # B) l'exemple i els tres passos
            await accio(pg, "#ov [data-act='demo']"); await pg.wait_for_timeout(300)
            pas = await pg.evaluate("() => [...document.querySelectorAll('#ov ol.dplist li')].map(l => l.className)")
            ok(await pg.evaluate(MODAL) == "Prova-ho en un minut" and pas == ["", "", ""], "«Prova-ho en un minut»: tres passos per fer")
            await accio(pg, "#ov [data-act='close']")
            x = await pg.evaluate(XIP)
            ok(x and x["t"] == "Exemple 0/3" and x["vis"], "a dalt, «%s», a la vista" % (x or {}).get("t"))
            await accio(pg, "#qui [data-act='player'][data-v='7']", "[data-act='ptype'][data-v='LL']", "[data-act='zone'][data-v='9C']", "[data-act='gres'][data-v='G:3']")
            ok((await pg.evaluate(XIP) or {}).get("t") == "Exemple 1/3" and "Gol apuntat" in await pg.evaluate(TOAST), "un gol: 1/3 i «%s»" % await pg.evaluate(TOAST))
            if k == 1:   # la correcció amb «Desfés»
                await accio(pg, "[data-act='undo']")
            else:        # amb «Corregeix»: el gol del 7 passa a ser del 9
                await accio(pg, "[data-act='fixlast']", "#ov [data-act='fixpart'][data-v='qui']", "#qui [data-act='player'][data-v='9']")
            c = await pg.evaluate("() => { const a = (window.__peli.m || { acts: [] }).acts; return a[a.length - 1] || {}; }")
            ok((await pg.evaluate(XIP) or {}).get("t") == "Exemple 2/3" and "Corregit" in await pg.evaluate(TOAST) and (k == 1 or (c["a"] == "G" and c["d"] == 9)),
               "una correcció (%s): 2/3" % ("Desfés" if k == 1 else "Corregeix, ara és del %s" % c.get("d")))
            await accio(pg, "#qui [data-act='player'][data-v='10']", "[data-act='ptype'][data-v='LL']", "[data-act='zone'][data-v='9C']", "[data-act='gres'][data-v='A:5']", "[data-act='rebot'][data-v='C']")
            await pg.wait_for_timeout(1500)
            ok((await pg.evaluate(XIP) or {}).get("t") == "Exemple ✓" and await pg.evaluate(MODAL) == "Ja ho tens!", "una aturada: «Exemple ✓» i «Ja ho tens!»")
            await accio(pg, "#ov [data-act='close']")
            # C) l'inici: la barra de l'exemple; un partit nou fet durant l'exemple és de l'exemple i no demana còpia
            await accio(pg, "[data-act='home']"); await pg.wait_for_timeout(300)
            ok(await pg.evaluate("() => !!document.querySelector('#home .demobar [data-act=demoexit]')"), "a l'inici, la barra de l'exemple amb «Surt de l'exemple»")
            await pg.evaluate("() => { window.__peli.app.att = { sessions: [{ date: '2026-12-14', pl: { 3: 'P' } }], calls: [] }; window.__peli.app.staff = [{ k: 'A', r: 'ENT', n: 'Entrenador exemple' }]; }")
            await accio(pg, "#home [data-act='partits']", "#ov [data-act='pnew']"); await pg.wait_for_timeout(300)
            await accio(pg, "#ov [data-act='sqall']", "#ov [data-act='nstart']"); await pg.wait_for_timeout(400)
            nou = await pg.evaluate("() => { const id = window.__peli.app.current; return { id: id, demo: ((window.__peli.app.index || {})[id] || {}).demo }; }")
            ok(nou["id"] != "EX" and nou["demo"] == 1, "un partit nou durant l'exemple (%s) queda marcat com a exemple" % nou["id"])
            await accio(pg, "[data-act='home']"); await pg.wait_for_timeout(300)
            ok(not await pg.evaluate("() => !!document.querySelector('#home .bkbar')"), "l'exemple no demana fer còpia de seguretat")
            # D) posar l'equip de debò amb l'exemple obert: primer se'n surt
            if k == 2:
                await accio(pg, "#home [data-act='demoexit']"); await pg.wait_for_timeout(300)
                ok(await pg.evaluate(MODAL) == "Benvingut a HandPulse", "«Surt de l'exemple» des de l'inici: torna la benvinguda")
            else:
                await pg.evaluate("() => { const H = document.createElement('button'); H.setAttribute('data-act', 'team'); H.id = 'provateam'; document.body.appendChild(H); H.click(); H.remove(); }"); await pg.wait_for_timeout(300)
                ok(await pg.evaluate(MODAL) == "Surt de l'exemple", "posar l'equip amb l'exemple obert: primer pregunta si se'n surt")
                await accio(pg, "#ov [data-act='demoout']"); await pg.wait_for_timeout(300)
                ok(await pg.evaluate(MODAL) not in (None, "Surt de l'exemple", "Benvingut a HandPulse"), "en sortir-ne, continua cap a l'equip («%s»)" % await pg.evaluate(MODAL))
            net = await pg.evaluate("() => { const a = window.__peli.app; return { demo: !!a.demo, ids: Object.keys(a.index), roster: a.roster.length, team: a.team, att: a.att ? a.att.sessions.length : 0, staff: (a.staff || []).length, cur: a.current }; }")
            ok(not net["demo"] and net["ids"] == [] and net["roster"] == 0 and not net["team"] and net["att"] == 0 and net["staff"] == 0 and not net["cur"],
               "de l'exemple no en queda res: %s" % net)
            ok(await pg.evaluate("() => !localStorage.getItem('peli-directe:m:EX')"), "el partit d'exemple, esborrat de l'aparell")
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
