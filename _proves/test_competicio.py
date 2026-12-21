# Informe de la temporada: filtre per competició (lliga, copa, sense competició), sol i amb els últims partits, a totes les pestanyes, al PDF, a l'Excel, a la fitxa, al text i a la imatge
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
# 5 partits de lliga (P01-P05), 2 de copa (P06 i P08) i 1 sense competició (P07)
COMP = ["Lliga Catalana"] * 5 + ["Copa Catalunya", "", "Copa Catalunya"]
for k, mm in enumerate(MS): mm["comp"] = COMP[k]; IDX[mm["id"]]["comp"] = COMP[k]
HOOK = ("window.__ft = []; (function () { var of = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (t) { window.__ft.push(String(t)); return of.apply(this, arguments); }; "
        "window.__dl = []; var oc = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) { window.__dl.push(this.download); return; } return oc.apply(this, arguments); }; })();")
def suma(ids):
    ks = [k for k, mm in enumerate(MS) if mm["id"] in ids]
    return [str(sum(GN[k] for k in ks)), str(sum(GR[k] for k in ks))]
LLIGA = ["P01", "P02", "P03", "P04", "P05"]
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script(extra=HOOK))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        comps = "() => [...document.querySelectorAll('#rep .compf .chip2')].map(x => x.textContent.replace(/\\s+/g, ' ').trim() + (x.classList.contains('on') ? '*' : ''))"
        lasts = "() => [...document.querySelectorAll('#rep .lastn .chip2')].map(x => x.textContent + (x.classList.contains('on') ? '*' : ''))"
        score = "() => { const c = document.querySelector('#rep .rs-score'); return c ? [c.querySelector('[data-k=\"score:N\"]').textContent, c.querySelector('[data-k=\"score:R\"]').textContent, c.querySelector('.repsub').textContent] : null; }"
        async def comp(v):
            await pg.evaluate("(v) => [...document.querySelectorAll('#rep [data-act=repcomp]')].find(x => x.getAttribute('data-v') === v).click()", v); await pg.wait_for_timeout(400)
        async def last(v):
            await pg.evaluate("(v) => document.querySelector('#rep [data-act=replast][data-v=\"' + v + '\"]').click()", str(v)); await pg.wait_for_timeout(400)
        # 1) tres grups de partits: els botons de la competició (amb quants partits) i els de tota la temporada
        c = await pg.evaluate(comps); l = await pg.evaluate(lasts); sc = await pg.evaluate(score)
        ok(c == ["Totes les competicions*", "Lliga Catalana 5", "Copa Catalunya 2", "Sense competició 1"], "competicions: %s" % c)
        ok(l == ["Tota la temporada*", "Últims 5", "Últims 3"] and sc[:2] == ["201", "190"], "tota la temporada: %s, %s" % (l, sc[:2]))
        # 2) la lliga: 5 partits; dins seu, «Tots els partits» i «Últims 3»
        await comp("lliga catalana"); sc = await pg.evaluate(score); c = await pg.evaluate(comps); l = await pg.evaluate(lasts)
        ok(sc[:2] == suma(LLIGA) and sc[2].startswith("5 partits") and c[1] == "Lliga Catalana 5*", "lliga: %s" % sc)
        ok(l == ["Tots els partits*", "Últims 3"], "dins de la lliga: %s" % l)
        await last(3); sc = await pg.evaluate(score)
        ok(sc[:2] == suma(["P03", "P04", "P05"]) and sc[2].startswith("3 partits"), "lliga, últims 3: %s" % sc)
        # a totes les pestanyes de la temporada
        tabs = await pg.evaluate("() => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].map(x => x.getAttribute('data-v'))")
        sense = []
        for t in tabs:
            await pg.evaluate("(v) => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === v).click()", t); await pg.wait_for_timeout(150)
            if "Lliga Catalana 5*" not in await pg.evaluate(comps) or "Últims 3*" not in await pg.evaluate(lasts): sense.append(t)
        ok(not sense, "a totes les pestanyes (%s): %s" % (", ".join(tabs), "sí" if not sense else "falten " + str(sense)))
        await pg.evaluate("() => [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(x => x.getAttribute('data-v') === 'resum').click()"); await pg.wait_for_timeout(150)
        # 3) el PDF i l'Excel diuen quins partits són
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(500)
        pn = await pg.evaluate("() => [...document.querySelectorAll('#print .pnote')].map(x => x.textContent)[0] || ''")
        ok(pn.startswith("Lliga Catalana · Últims 3 partits"), "PDF: «%s»" % pn[:70])
        await pg.evaluate("() => { const x = document.querySelector(\"#print [data-act='pclose'], [data-act='endprint']\"); if (x) x.click(); }")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rcsv']\").click()"); await pg.wait_for_timeout(300)
        dl = await pg.evaluate("() => window.__dl.slice()")
        ok(dl and dl[-1] == "HandPulse_temporada_2026-27_Lliga_Catalana_ultims_3.csv", "Excel: %s" % dl[-1:])
        # 4) la fitxa del jugador 7: l'evolució i el radar, de la lliga; la progressió i els rècords, de tota la temporada
        await pg.evaluate("() => { const s = document.getElementById('repjug'); s.value = '7'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(400)
        fx = await pg.evaluate("""() => { const cards = [...document.querySelectorAll('#rep .repcard')], h = (t) => cards.find(c => (c.querySelector('h3') || {}).textContent && c.querySelector('h3').textContent.startsWith(t));
          const ev = h('Evolució a la temporada'), pr = h('Progressió i rècords'), rd = h('Perfil del jugador');
          return { ev: ev ? ev.querySelector('h3 small').textContent : null, pr: pr ? pr.querySelector('h3 small').textContent : null, rd: rd ? rd.querySelector('h3 small').textContent : null,
                   chips: document.querySelectorAll('#rep .compf .chip2').length }; }""")
        ok(fx["ev"] == "3 partits" and fx["rd"] == "Lliga Catalana · Últims 3 partits." and fx["pr"] == "Tota la temporada · 8 partits", "fitxa: %s" % fx)
        ok(fx["chips"] == 4, "a la fitxa també es pot canviar (%d botons)" % fx["chips"])
        await pg.evaluate("() => { window.__sh = []; navigator.share = (d) => { window.__sh.push(d.text); return Promise.resolve(); }; document.querySelector(\"#rep [data-act='pshare']\").click(); }"); await pg.wait_for_timeout(200)
        sh = await pg.evaluate("() => window.__sh[0] || ''")
        ok(("Lliga Catalana · Últims 3 partits: %d gols en" % goals_of(7, ["P03", "P04", "P05"])) in sh, "text per al jugador: %s" % sh.replace("\n", " / ")[:120])
        await last(0)
        await pg.evaluate("() => { window.__sh = []; document.querySelector(\"#rep [data-act='pshare']\").click(); }"); await pg.wait_for_timeout(200)
        sh = await pg.evaluate("() => window.__sh[0] || ''")
        ok(("Lliga Catalana (5 partits): %d gols en" % goals_of(7, LLIGA)) in sh, "text per al jugador, tota la lliga: %s" % sh.replace("\n", " / ")[-80:])
        await pg.evaluate("() => { const s = document.getElementById('repjug'); s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        # 5) la imatge de la temporada porta el nom de la competició
        await pg.evaluate("() => { window.__ft = []; }")
        for _ in range(60):
            r = await pg.evaluate("() => { const i = document.getElementById('soimg'); return i && !i.hidden && i.complete && i.naturalWidth ? 1 : 0; }")
            if r: break
            await pg.wait_for_timeout(150)
        await pg.evaluate("() => { window.__ft = []; document.querySelector('#rep [data-act=sofmt][data-v=st]').click(); }"); await pg.wait_for_timeout(200)
        for _ in range(60):
            if "LLIGA CATALANA" in await pg.evaluate("() => window.__ft.slice()"): break
            await pg.wait_for_timeout(150)
        ft = await pg.evaluate("() => window.__ft.slice()")
        ok("LLIGA CATALANA" in ft and suma(LLIGA)[0] in ft, "imatge: %s" % [t for t in ft if "LLIGA" in t or "TEMPORADA" in t][:3])
        await pg.evaluate("() => { window.__dl = []; document.querySelector('#rep [data-act=sosave]').click(); }"); await pg.wait_for_timeout(200)
        dl = await pg.evaluate("() => window.__dl.slice()")
        ok(dl == ["HandPulse_UE_Sarria_Temporada_Lliga_Catalana_st.png"], "nom de la imatge: %s" % dl)
        # 6) la copa (2 partits, sense els botons dels últims) i els partits sense competició
        await comp("copa catalunya"); sc = await pg.evaluate(score)
        ok(sc[:2] == suma(["P06", "P08"]) and sc[2].startswith("2 partits") and await pg.evaluate(lasts) == [], "copa: %s" % sc)
        await comp("-"); sc = await pg.evaluate(score)
        ok(sc[:2] == suma(["P07"]) and sc[2].startswith("1 partit"), "sense competició: %s" % sc)
        await comp(""); sc = await pg.evaluate(score)
        ok(sc[:2] == ["201", "190"] and (await pg.evaluate(comps))[0] == "Totes les competicions*", "totes les competicions: %s" % sc[:2])
        # 7) en un partit sol no hi ha botons; en tancar i tornar a obrir l'informe, totes les competicions
        await comp("lliga catalana")
        await pg.evaluate("() => { const s = document.getElementById('repsel'); s.value = 'P02'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate(comps) == [], "en un partit sol, no hi ha botons")
        await pg.evaluate("() => { const s = document.getElementById('repsel'); s.value = 'TEMP'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(300)
        ok((await pg.evaluate(comps))[1] == "Lliga Catalana 5*" and (await pg.evaluate(score))[:2] == suma(LLIGA), "de tornada a la temporada, continua la lliga")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rclose']\").click()"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => document.querySelector(\"#home [data-act='seasonrep']\").click()"); await pg.wait_for_timeout(400)
        ok((await pg.evaluate(comps))[0] == "Totes les competicions*" and (await pg.evaluate(score))[0] == "201", "en tornar a obrir l'informe, totes les competicions")
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        # 8) en anglès; i amb una sola competició, sense botons
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script("en"))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        c = await pg.evaluate(comps)
        ok(c == ["All competitions*", "Lliga Catalana 5", "Copa Catalunya 2", "No competition 1"], "en anglès: %s" % c)
        await comp("lliga catalana")
        ok((await pg.evaluate(lasts))[0] == "All matches*", "en anglès, dins de la lliga: %s" % await pg.evaluate(lasts))
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        for mm in MS: mm["comp"] = "Lliga Catalana"; IDX[mm["id"]]["comp"] = "Lliga Catalana"
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate(comps) == [] and (await pg.evaluate(lasts))[0] == "Tota la temporada*", "una sola competició: sense botons de competició")
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
