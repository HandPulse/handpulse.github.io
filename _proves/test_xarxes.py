# Imatge per a les xarxes: la del partit i la de la temporada, en tres formats, amb el resultat i les xifres de l'equip i sense cap nom de jugador
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, base64
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
HOOK = ("window.__ft = []; (function () { var of = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (t) { window.__ft.push(String(t)); return of.apply(this, arguments); }; "
        "window.__dl = []; var oc = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) { window.__dl.push(this.download); return; } return oc.apply(this, arguments); }; })();")
NOMS = [p["n"] for p in ROSTER]
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script(extra=HOOK))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        async def sel(v):
            await pg.evaluate("(v) => { window.__ft = []; const s = document.getElementById('repsel'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", v); await pg.wait_for_timeout(300)
        async def click(sel_):
            await pg.evaluate("(q) => { window.__ft = []; document.querySelector(q).click(); }", sel_); await pg.wait_for_timeout(200)
        async def img():   # espera la vista prèvia i en torna la mida i els textos dibuixats
            for _ in range(60):
                r = await pg.evaluate("() => { const i = document.getElementById('soimg'); return i && !i.hidden && i.complete && i.naturalWidth ? [i.naturalWidth, i.naturalHeight, i.src.slice(0, 5)] : null; }")
                if r: return r, await pg.evaluate("() => window.__ft.slice()")
                await pg.wait_for_timeout(150)
            return None, []
        async def save(nom):
            d = await pg.evaluate("() => { const i = document.getElementById('soimg'), c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/png').split(',')[1]; }")
            open("/tmp/xarxes_%s.png" % nom, "wb").write(base64.b64decode(d))
        # 1) partit P07, a casa, 30-21: la targeta és al resum i la imatge quadrada té el resultat i les xifres
        await sel("P07")
        card = await pg.evaluate("() => { const c = document.querySelector('#rep .socard'); return c ? { fmts: [...c.querySelectorAll('[data-act=sofmt]')].map(x => x.textContent + (x.classList.contains('on') ? '*' : '')), btn: [...c.querySelectorAll('.btn')].map(x => x.textContent) } : null; }")
        ok(card and card["fmts"] == ["Quadrada*", "Vertical", "Horitzontal"] and len(card["btn"]) == 2, "la targeta és al resum del partit: %s" % card)
        r, ft = await img(); await save("partit_sq")
        tx = " | ".join(ft)
        ok(r and r[:2] == [1080, 1080] and r[2] == "blob:", "imatge quadrada: %s" % r)
        ok("RESULTAT FINAL" in ft and "30" in ft and "21" in ft and "UE Sarrià" in tx and "AE Les Franqueses" in tx and any(t.startswith("Descans ") for t in ft), "resultat, equips i descans: %s" % tx[:160])
        ok("XIFRES DEL PARTIT" in ft and "Eficàcia" in ft and "Aturades" in ft and "Fet amb HandPulse" in ft, "les xifres de l'equip i la marca")
        ok(not any(n in tx for n in NOMS), "cap nom de jugador a la imatge (%d textos)" % len(ft))
        # 2) els altres formats
        await click("#rep [data-act=sofmt][data-v=st]"); r, ft = await img(); await save("partit_st")
        ok(r and r[:2] == [1080, 1920] and "Exclusions de 2′" in ft, "vertical: %s, amb %d barres" % (r, sum(1 for t in ft if t in ("Eficàcia", "Aturades", "Pèrdues", "Recuperacions", "Exclusions de 2′"))))
        await click("#rep [data-act=sofmt][data-v=ls]"); r, ft = await img(); await save("partit_ls")
        ok(r and r[:2] == [1920, 1080], "horitzontal: %s" % r)
        # 3) compartir (amb el menú del sistema) i desar
        await pg.evaluate("() => { window.__sh = []; navigator.canShare = (d) => !!(d && d.files && d.files.length); navigator.share = (d) => { window.__sh.push({ n: d.files[0].name, t: d.files[0].type, s: d.files[0].size }); return Promise.resolve(); }; }")
        await pg.evaluate("() => document.querySelector('#rep [data-act=soshare]').click()"); await pg.wait_for_timeout(200)
        sh = await pg.evaluate("() => window.__sh")
        ok(len(sh) == 1 and sh[0]["n"] == "HandPulse_UE_Sarria_2026_10_18_AE_Les_Franqueses_ls.png" and sh[0]["t"] == "image/png" and sh[0]["s"] > 20000, "comparteix: %s" % sh)
        await pg.evaluate("() => document.querySelector('#rep [data-act=sosave]').click()"); await pg.wait_for_timeout(200)
        dl = await pg.evaluate("() => window.__dl")
        ok(dl == ["HandPulse_UE_Sarria_2026_10_18_AE_Les_Franqueses_ls.png"], "descarrega: %s" % dl)
        # sense el menú del sistema (ordinador): es descarrega
        await pg.evaluate("() => { delete navigator.canShare; delete navigator.share; window.__dl = []; document.querySelector('#rep [data-act=soshare]').click(); }"); await pg.wait_for_timeout(200)
        ok(await pg.evaluate("() => window.__dl.length") == 1, "sense compartir al sistema, es descarrega")
        # 4) partit a fora (P08, 18-26): el rival va a l'esquerra; el nostre equip, en groc, a la dreta
        await click("#rep [data-act=sofmt][data-v=sq]"); await sel("P08"); r, ft = await img(); await save("partit_fora")
        names = [t for t in ft if t in ("UE Sarrià", "CH Palautordera")]
        ok(r and "18" in ft and "26" in ft and names[:2] == ["CH Palautordera", "UE Sarrià"], "a fora: rival a l'esquerra (%s)" % names[:2])
        # 5) temporada: 8 partits, 4 victòries, 2 empats, 2 derrotes; 201 gols a favor i 190 en contra
        await sel("TEMP"); r, ft = await img(); await save("temporada_sq")
        ok(r and r[:2] == [1080, 1080] and "TEMPORADA 2026-27" in ft and "UE Sarrià · Infantil Masculí" in ft, "temporada: títol i equip (%s)" % [t for t in ft if "TEMPORADA" in t or "Infantil" in t])
        ok(["4", "2", "2"] == [t for t in ft if t in ("4", "2")][:3] and "201" in ft and "190" in ft and "VICTÒRIES" in ft and "ÚLTIMS RESULTATS" in ft, "rècord, gols i últims resultats")
        ok(not any(n in " | ".join(ft) for n in NOMS), "cap nom de jugador a la imatge de la temporada")
        await click("#rep [data-act=sofmt][data-v=st]"); r, ft = await img(); await save("temporada_st")
        ok(r and r[:2] == [1080, 1920], "temporada vertical: %s" % r)
        await click("#rep [data-act=sofmt][data-v=ls]"); r, ft = await img(); await save("temporada_ls")
        ok(r and r[:2] == [1920, 1080] and "ÚLTIMS RESULTATS" in ft, "temporada horitzontal: %s" % r)
        # 6) amb el filtre dels últims 3 partits: 1-1-1 i 73-72
        await click("#rep [data-act=sofmt][data-v=sq]")
        await pg.evaluate("() => { window.__ft = []; document.querySelector('#rep [data-act=replast][data-v=\"3\"]').click(); }"); await pg.wait_for_timeout(400)
        r, ft = await img(); await save("ultims3")
        ok("ÚLTIMS 3 PARTITS" in ft and "73" in ft and "72" in ft, "últims 3 partits: %s" % [t for t in ft if t in ("ÚLTIMS 3 PARTITS", "73", "72")])
        # 7) no surt a les altres pestanyes, ni al PDF
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rtab'][data-v='jugadors']\").click()"); await pg.wait_for_timeout(200)
        ok(not await pg.evaluate("() => !!document.querySelector('#rep .socard')"), "no surt a la pestanya Jugadors")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rtab'][data-v='resum']\").click()"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("() => document.querySelectorAll('#print section').length > 0 && !document.querySelector('#print .socard')"), "no surt al PDF")
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
        # 8) en anglès
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(init_script("en", extra=HOOK))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        await sel("P07"); r, ft = await img(); await save("partit_en")
        card = await pg.evaluate("() => { const c = document.querySelector('#rep .socard'); return c ? c.querySelector('h3').textContent + ' / ' + [...c.querySelectorAll('.chip2,.btn')].map(x => x.textContent).join(', ') : ''; }")
        ok("FINAL SCORE" in ft and "MATCH STATS" in ft and "Made with HandPulse" in ft and "Efficiency" in ft, "en anglès: %s" % [t for t in ft if t.isupper()][:3])
        ok(card == "Image for social media / Square, Vertical, Landscape, Share the image, Download it", "targeta en anglès: %s" % card)
        ok(not errs, "errors: %s" % (errs or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
