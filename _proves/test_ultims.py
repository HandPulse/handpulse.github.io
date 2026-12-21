# Informe de la temporada: tota la temporada o els últims 10, 5 o 3 partits (el resum, la fitxa del jugador, el PDF, l'Excel i el text per al jugador)
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
HOOK = "window.__dl = []; (function () { var oc = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) { window.__dl.push(this.download); return; } return oc.apply(this, arguments); }; })();"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script(extra=HOOK))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        chips = "() => [...document.querySelectorAll('#rep .lastn .chip2')].map(x => x.textContent + (x.classList.contains('on') ? '*' : ''))"
        score = "() => { const c = document.querySelector('#rep .rs-score'); return c ? [c.querySelector('[data-k=\"score:N\"]').textContent, c.querySelector('[data-k=\"score:R\"]').textContent, c.querySelector('.repsub').textContent] : null; }"
        async def last(v):
            await pg.evaluate("(v) => document.querySelector('#rep [data-act=replast][data-v=\"' + v + '\"]').click()", str(v)); await pg.wait_for_timeout(400)
        # 1) 8 partits: «Tota la temporada», «Últims 5» i «Últims 3» (no «Últims 10»)
        c = await pg.evaluate(chips); sc = await pg.evaluate(score)
        ok(c == ["Tota la temporada*", "Últims 5", "Últims 3"], "botons: %s" % c)
        ok(sc == ["201", "190", "8 partits: 4 guanyats, 2 empatats, 2 perduts"], "tota la temporada: %s" % sc)
        # 2) els últims 5 i els últims 3
        await last(5); sc = await pg.evaluate(score); c = await pg.evaluate(chips)
        ok(sc == ["131", "121", "5 partits: 3 guanyats, 1 empatat, 1 perdut"] and c[1] == "Últims 5*", "últims 5: %s" % sc)
        await last(3); sc = await pg.evaluate(score)
        ok(sc == ["73", "72", "3 partits: 1 guanyat, 1 empatat, 1 perdut"], "últims 3: %s" % sc)
        # els botons hi són a totes les pestanyes de la temporada
        tabs = await pg.evaluate("() => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].map(x => x.getAttribute('data-v'))")
        sense = []
        for t in tabs:
            await pg.evaluate("(v) => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === v).click()", t); await pg.wait_for_timeout(150)
            if (await pg.evaluate(chips))[2:] != ["Últims 3*"]: sense.append(t)
        ok(not sense, "a totes les pestanyes (%s): %s" % (", ".join(tabs), "sí" if not sense else "falten " + str(sense)))
        await pg.evaluate("() => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === 'resum').click()"); await pg.wait_for_timeout(150)
        # 3) el PDF i l'Excel diuen que són els últims 3 partits
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(500)
        pn = await pg.evaluate("() => [...document.querySelectorAll('#print .pnote')].map(x => x.textContent)[0] || ''")
        ok(pn.startswith("Últims 3 partits"), "PDF: «%s»" % pn[:60])
        await pg.evaluate("() => { const x = document.querySelector(\"#print [data-act='pclose'], [data-act='endprint']\"); if (x) x.click(); }")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rcsv']\").click()"); await pg.wait_for_timeout(300)
        dl = await pg.evaluate("() => window.__dl.slice()")
        ok(dl and dl[-1] == "HandPulse_temporada_2026-27_ultims_3.csv", "Excel: %s" % dl)
        # 4) la fitxa del jugador 7: l'evolució, el radar i la comparació, dels últims 3; la progressió i els rècords, de tota la temporada
        await pg.evaluate("() => { const s = document.getElementById('repjug'); s.value = '7'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(400)
        await pg.evaluate("() => { const s = document.getElementById('pcmpsel'); s.value = '3'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(400)
        fx = await pg.evaluate("""() => { const cards = [...document.querySelectorAll('#rep .repcard')], h = (t) => cards.find(c => (c.querySelector('h3') || {}).textContent && c.querySelector('h3').textContent.startsWith(t));
          const ev = h('Evolució a la temporada'), pr = h('Progressió i rècords'), rd = h('Perfil del jugador'), cm = h('Compara amb altres jugadors');
          return { ev: ev ? [ev.querySelector('h3 small').textContent, ev.querySelectorAll('table.rt tr').length - 1] : null, pr: pr ? pr.querySelector('h3 small').textContent : null,
                   rd: rd ? rd.querySelector('h3 small').textContent : null, cm: cm ? [...cm.querySelectorAll('p.note')].map(x => x.textContent).join(' ') : null,
                   chips: [...document.querySelectorAll('#rep .lastn .chip2')].length }; }""")
        ok(fx["ev"] == ["3 partits", 3], "evolució: %s" % fx["ev"])
        ok(fx["pr"] == "Tota la temporada · 8 partits", "progressió i rècords: %s" % fx["pr"])
        ok(fx["rd"] == "Últims 3 partits.", "radar: %s" % fx["rd"])
        ok(fx["cm"] and "Últims 3 partits." in fx["cm"], "comparació: …%s" % (fx["cm"] or "")[-40:])
        ok(fx["chips"] == 3, "a la fitxa també es pot canviar (%d botons)" % fx["chips"])
        # el text per al jugador
        await pg.evaluate("() => { window.__sh = []; navigator.share = (d) => { window.__sh.push(d.text); return Promise.resolve(); }; document.querySelector(\"#rep [data-act='pshare']\").click(); }"); await pg.wait_for_timeout(200)
        sh = await pg.evaluate("() => window.__sh[0] || ''")
        g3 = goals_of(7, ["P06", "P07", "P08"])
        ok(("Últims 3 partits: %d gols en" % g3) in sh and "Temporada" not in sh, "text per al jugador: %s" % sh.replace("\n", " / ")[:120])
        # 5) tornar a tota la temporada
        await last(0)
        fx = await pg.evaluate("() => { const ev = [...document.querySelectorAll('#rep .repcard h3')].find(x => x.textContent.startsWith('Evolució')); return ev ? ev.querySelector('small').textContent : ''; }")
        ok(fx == "8 partits", "tota la temporada a la fitxa: %s" % fx)
        await pg.evaluate("() => { const s = document.getElementById('repjug'); s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        # 6) un partit sol no té els botons; en tornar a la temporada, el filtre continua; en tancar i tornar a obrir l'informe, tota la temporada
        await last(3)
        await pg.evaluate("() => { const s = document.getElementById('repsel'); s.value = 'P02'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate(chips) == [], "en un partit sol, no hi ha botons")
        await pg.evaluate("() => { const s = document.getElementById('repsel'); s.value = 'TEMP'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        ok((await pg.evaluate(chips))[2:] == ["Últims 3*"] and (await pg.evaluate(score))[0] == "73", "de tornada a la temporada, continuen els últims 3")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rclose']\").click()"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => document.querySelector(\"#home [data-act='seasonrep']\").click()"); await pg.wait_for_timeout(400)
        ok((await pg.evaluate(chips))[0] == "Tota la temporada*" and (await pg.evaluate(score))[0] == "201", "en tornar a obrir l'informe, tota la temporada")
        # 7) amb 3 partits o menys no hi ha botons
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900})
        idx3 = {k: v for k, v in IDX.items() if k in ("P01", "P02", "P03")}
        await ctx.add_init_script(init_script(index=idx3)); pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate(chips) == [] and (await pg.evaluate(score))[2].startswith("3 partits"), "amb 3 partits, sense botons")
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
