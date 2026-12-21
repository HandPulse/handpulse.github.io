# Fitxa del jugador: comparar-lo amb un o dos jugadors més (taula, resum, radar dels perfils i mapes), també al PDF
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
CARD = """() => { const c = [...document.querySelectorAll('#rep .repcard.pcmp')][0]; if (!c) return null;
  const t = c.querySelector('table.cmpt'), rows = t ? [...t.querySelectorAll('tr')].map(r => [...r.children].map(x => (x.classList.contains('pos') ? '*' : '') + x.textContent.replace(/\\s+/g, ' ').trim())) : [];
  const s2 = document.getElementById('pcmpsel2');
  return { head: rows[0], rows: rows.slice(1), c3: !!(t && t.classList.contains('c3')), sel2: s2 ? [...s2.options].map(o => o.value + (o.selected ? '*' : '')) : null,
    sum: [...c.querySelectorAll('.pcsum tr')].map(r => [...r.children].map(x => x.textContent.replace(/\\s+/g, ' ').trim()).join(' | ')), fr: (c.querySelector('.pcfr') || {}).textContent || '',
    poly: [...c.querySelectorAll('svg.rdc polygon.rdq')].map(x => x.getAttribute('data-d')), leg: [...c.querySelectorAll('.rdleg span')].map(x => x.textContent),
    note: [...c.querySelectorAll('p.note')].map(x => x.textContent).join(' '),
    maps: (() => { const m = [...document.querySelectorAll('#rep .pcmaps')][0]; return m ? [m.classList.contains('n3'), [...m.querySelectorAll(':scope > div > h4')].map(h => h.textContent)] : null; })() }; }"""
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
    async with async_playwright() as p:
        for W, H, nom in ((1280, 900, "ordinador"), (390, 844, "mòbil")):
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2 if W < 500 else 1); await ctx.add_init_script(init_script())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
            async def setsel(i, v):
                await pg.evaluate("([i, v]) => { const s = document.getElementById(i); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", [i, v]); await pg.wait_for_timeout(350)
            await setsel("repjug", "7")
            print("== %s (%dx%d)" % (nom, W, H))
            # 1) amb un altre jugador: com sempre (amb la diferència) i el radar dels dos
            await setsel("pcmpsel", "3"); r = await pg.evaluate(CARD)
            ok(r["head"] == ["", "7 Jugador 7", "3 Jugador 3", "Diferència"] and not r["c3"], "dos jugadors: %s" % r["head"])
            ok(r["sel2"] == ["*", "1", "5", "9", "11"], "el tercer jugador es tria entre els altres: %s" % r["sel2"])
            ok(r["poly"] == ["7", "3"] and r["leg"] == ["7 Jugador 7", "3 Jugador 3"], "radar dels dos: %s" % r["poly"])
            # 2) amb tres: una columna per jugador i, en verd, el millor de cada fila
            await setsel("pcmpsel2", "5"); r = await pg.evaluate(CARD)
            ok(r["head"] == ["", "7 Jugador 7", "3 Jugador 3", "5 Jugador 5"] and r["c3"], "tres jugadors: %s" % r["head"])
            gl = {d: goals_of(d) for d in (7, 3, 5)}; pe = {d: per_of(d) for d in (7, 3, 5)}
            rg = [x for x in r["rows"] if x[0] == "Gols"][0]; rp = [x for x in r["rows"] if x[0] == "Pèrdues"][0]
            bg = [d for d in (7, 3, 5) if gl[d] == max(gl.values())]; bp = [d for d in (7, 3, 5) if pe[d] == min(pe.values())]
            exp_g = ["Gols"] + [("*" if d in bg and len(bg) < 3 else "") + str(gl[d]) for d in (7, 3, 5)]
            exp_p = ["Pèrdues"] + [("*" if d in bp and len(bp) < 3 else "") + str(pe[d]) for d in (7, 3, 5)]
            ok(rg == exp_g, "gols (en verd, el que més): %s" % rg)
            ok(rp == exp_p, "pèrdues (en verd, el que menys): %s" % rp)
            ok(not any(x[0] == "Partits" and "*" in "".join(x) for x in r["rows"]), "els partits no es marquen")
            ok(len(r["sum"]) == 5 and r["sum"][0] == " | Jugador 7 | Jugador 3 | Jugador 5" and r["fr"], "resum: %s · «%s»" % (r["sum"][0], r["fr"]))
            ok(r["poly"] == ["7", "3", "5"] and len(r["leg"]) == 3, "radar dels tres: %s" % r["poly"])
            ok(r["maps"] == [True, ["7 Jugador 7", "3 Jugador 3", "5 Jugador 5"]], "mapes dels tres: %s" % r["maps"])
            ok("En verd, el millor de cada fila." in r["note"], "la nota ho explica")
            # que no surti de la pantalla
            ov = await pg.evaluate("() => { const c = document.querySelector('#rep .repcard.pcmp'), b = c.getBoundingClientRect(); return [Math.round(b.width), Math.round(Math.max(...[...c.querySelectorAll('table, svg')].map(x => x.getBoundingClientRect().right)) - b.right), [...c.querySelectorAll('.tw')].filter(x => x.scrollWidth > x.clientWidth + 1).length]; }")
            ok(ov[1] <= 1 and ov[2] == 0, "cap taula ni gràfic surt de la targeta ni s'ha de lliscar (amplada %d, sobra %d, taules que llisquen: %d)" % tuple(ov))
            if W < 500:
                await pg.set_viewport_size({"width": W, "height": 3600}); await pg.wait_for_timeout(300)
            await (await pg.query_selector("#rep .repcard.pcmp")).screenshot(path="/tmp/compara3_%s.png" % ("pc" if W > 500 else "mobil"))
            if W < 500:
                await b.close(); continue
            # 3) si el segon passa a ser el tercer, el tercer es treu
            await setsel("pcmpsel", "5"); r = await pg.evaluate(CARD)
            ok(r["head"] == ["", "7 Jugador 7", "5 Jugador 5", "Diferència"] and r["sel2"][0] == "*" and "5" not in [x.strip("*") for x in r["sel2"]], "el segon és el que era el tercer: torna a dos (%s)" % r["head"])
            # 4) amb el porter: la fila d'aturades; al radar, només els jugadors de camp
            await setsel("pcmpsel2", "1"); r = await pg.evaluate(CARD)
            ok(any(x[0] == "Aturades (porter)" for x in r["rows"]) and r["poly"] == ["7", "5"] and "Els porters no hi surten." in r["note"], "amb el porter: %s" % r["poly"])
            # 5) el PDF de la fitxa: la pàgina de la comparació amb els mapes dels tres
            await setsel("pcmpsel2", "9")
            await pg.evaluate("() => { window.print = () => {}; document.querySelector(\"#rep [data-act='pprint']\").click(); }"); await pg.wait_for_timeout(900)
            pp = await pg.evaluate("() => { const s = [...document.querySelectorAll('#print section.pp')].find(x => /Comparació/.test((x.querySelector('.ptitle') || {}).textContent || '')); return s ? [s.querySelector('.ptitle').textContent, s.querySelectorAll('.pcmaps.n3 > div').length] : null; }")
            ok(pp == ["Comparació: 7 Jugador 7 · 5 Jugador 5 · 9 Jugador 9", 3], "PDF: %s" % pp)
            await pg.pdf(path="/tmp/compara3.pdf", format="A4", print_background=True)
            ok(not errs, "errors: %s" % (errs or "cap"))
            await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
