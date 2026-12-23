# El porter (des del 7/12/2026): la passada del contraatac (amb un sol toc) i el balanç del porter a tot arreu on surt
# 1) Al nivell Complet, el gol de contraatac directe pregunta qui ha fet l'assistència (des del 8/12/2026, «Assistència del contraatac»,
#    també a la 2a onada i al contragol); el botó «Passada del porter» la dona al porter.
# 2) Balanç del porter: des del 23/12/2026, només l'atac (la passada del contraatac, el camp a camp, els mals passes, el 2′ i la vermella hi
#    compten; les aturades i els gols rebuts, no; el detall, a test_balanc_porter.py). Surt a la taula dels porters, a la dels porters del rival, a les xifres clau del porter i a la fitxa.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

# ---- 1) la pregunta, a la pantalla del partit
ROSTER1 = [{"d": d, "n": "J" + str(d), "gk": d == 1} for d in (1, 2, 3, 5, 6, 7, 9)]
# ---- 2) un partit apuntat amb tot el que compta al balanç del porter
ROSTER = [{"d": 12, "n": "Porter Dotze", "gk": True}, {"d": 79, "n": "Porter Setanta", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9)]
acts = []; i = 0
def ac(**k):
    global i
    i += 1; a = {"i": i, "t": 20 * i, "p": 1 + (i > 70), "k": None, "z": None, "g": None, "s": None, "gk": 12, "rgk": 16}; a.update(k); acts.append(a)
for k in range(84): ac(e="R", d=6 + k % 5, a="G" if k % 3 == 0 else "A", z=["9C", "6C", "9E", "6D", "EE"][k % 5], g=1 + k % 9, gk=12 if k % 3 else 79)   # 12: 56 aturades · 79: 28 gols rebuts
for k in range(30): ac(e="N", d=[3, 5, 7, 9][k % 4], a="G" if k % 2 else "A", z="9C", g=1 + k % 9)                                                   # el 16 del rival: 15 aturades, 15 gols
ac(e="N", d=3, a="G", ty="CD", z="6C", g=5, s=12)      # passada del porter 12 en un contraatac directe: +1 per al 12
ac(e="N", d=12, a="G", ty="CC", g=2)                   # gol del porter 12 de camp a camp: +1
ac(e="N", d=12, a="F", ty="CC", fz="R3")               # llançament de camp a camp fora: −1
ac(e="N", d=12, a="PER", k="MP")                       # mal passe: −1
ac(e="N", d=12, a="2M")                                # exclusió de 2′: −1
ac(e="N", d=12, a="TV")                                # vermella: −1
ac(e="N", d=5, a="G", ty="CD", z="6C", g=4, s=79)      # passada del porter 79: +1 per al 79
ac(e="R", d=6, a="G", ty="CD", z="6C", g=5, s=16)      # passada del porter del rival en un contraatac: +1 per al 16 (i gol rebut pel 12, que no compta al balanç)
M = {"id": "P01", "rival": "CH Prova", "date": "2026-12-06", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 12, "rgk": 16, "rivals": [{"d": 16, "n": "Porter Rival", "gk": True}, {"d": 6, "n": "Rival Sis", "gk": False}], "acts": acts, "seq": i, "squad": [12, 79, 3, 5, 7, 9], "upd": 1}
def APP(lang): return {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {"P01": {"rival": "CH Prova", "n": i, "upd": 1, "sc": [19, 29], "date": "2026-12-06", "done": True}}, "guideV": 1, "lang": lang}
# 12: passada + gol − fora − mal passe − 2′ − vermella = −2 · 79: passada = +1 · 16: passada = +1 (les aturades i els gols rebuts no hi compten)
TAULA = """() => { const out = {}; document.querySelectorAll('#rep .repcard').forEach(c => { const h = ((c.querySelector('h3') || {}).textContent || '').trim(); if (!/^(Porters|Porteros|Goalkeepers)/.test(h)) return;
  const rows = [...c.querySelectorAll('tr')], hd = [...rows[0].children].map(x => x.textContent.trim());
  rows.slice(1).forEach(tr => { const td = [...tr.children].map(x => x.textContent.trim()), key = tr.children[0].colSpan > 1 ? td[0] : td.slice(0, 2).join(' ').trim(); const o = {}; let j = 0;
    [...tr.children].forEach(x => { for (let q = 0; q < (x.colSpan || 1); q++) { o[hd[j]] = x.textContent.trim(); j++; } }); out[h + '|' + key] = o; }); out[h + '|cap'] = hd; }); return out; }"""
async def obre_porters(pg):
    await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
    await pg.evaluate("() => { const s = document.getElementById('repsel'); s.value = 'P01'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(500)
    await pg.evaluate("() => { const x = [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(e => e.getAttribute('data-v') === 'porters'); if (x) x.click(); }"); await pg.wait_for_timeout(400)
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, txt):
            nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
        # ---------------- 1) la pregunta
        for nom, dev in (("mòbil", p.devices["Pixel 7"]), ("tauleta", {"viewport": {"width": 1280, "height": 800}})):
            b = await p.chromium.launch(); ctx = await b.new_context(**dev)
            A1 = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER1, "seen": 1, "gkFixAt": "x", "index": {}}
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(A1)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(300)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c) c.click(); document.querySelector(\"#home [data-act='partits']\").click(); }"); await pg.wait_for_timeout(100)
            await pg.evaluate("() => document.querySelector(\"#ov [data-act='pnew']\").click()"); await pg.wait_for_timeout(150)
            await pg.evaluate("() => { const s = document.getElementById('nfix'); if (s) { s.value = ''; s.dispatchEvent(new Event('change', { bubbles: true })); } const set = (id, v) => { const e = document.getElementById(id); if (e) { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); } }; set('nriv', 'CH Prova'); set('nrivals', '4 R4\\n7 R7\\n11 R11'); }")
            await pg.evaluate("() => { document.querySelector(\"[data-act='sqall']\").click(); document.querySelector(\"[data-act='nstart']\").click(); }"); await pg.wait_for_timeout(350)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); window.__peli.m.det = 'com'; window.__peli.m.gk = 1; }")
            VIS = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
            tap = lambda s: pg.evaluate(VIS, s)
            st = lambda: pg.evaluate("() => window.__peli.step()")
            print(nom + ":")
            await tap("#qui [data-act='player'][data-v='5']"); await tap("#que [data-act='ptype'][data-v='CD']")
            if await st() == "zona": await tap("[data-act='zone'][data-v='6C']")
            await tap("#que [data-act='gres'][data-v='G:5']")
            s0 = await st()
            v = await pg.evaluate("() => { const h = document.querySelector('#on h2.step'), b = [...document.querySelectorAll(\"#on [data-act='assist']\")].filter(x => x.getBoundingClientRect().width); return { t: h ? h.textContent : '', b: b.map(x => [x.getAttribute('data-v'), x.textContent.trim(), x.classList.contains('strong')]), hint: (document.querySelector('#on .hint') || {}).textContent || '' }; }")
            ok(s0 == "assist" and "Assistència del contraatac" in v["t"], "gol de contraatac directe (Complet): pregunta «Assistència del contraatac» (%s · %s)" % (s0, v["t"].strip()[:40]))
            gkb = [x for x in v["b"] if x[0] == "1"]
            ok(bool(gkb) and "Passada del porter" in gkb[0][1] and gkb[0][2] and v["b"][0][0] == "1", "el primer botó és «Passada del porter · 1 J1» (%s)" % (gkb[0][1] if gkb else v["b"][:2]))
            ok(any(x[0] == "" and "Sense assistència" in x[1] for x in v["b"]) and "porter" in v["hint"], "hi ha «Sense assistència» i l'explicació (%s)" % v["hint"][:60])
            await tap("#on [data-act='assist'][data-v='1']"); await pg.wait_for_timeout(100)
            a = await pg.evaluate("() => window.__peli.m.acts.slice(-1)[0] || {}")
            ok(a.get("a") == "G" and a.get("ty") == "CD" and a.get("s") == 1 and a.get("d") == 5, "desat: gol de contraatac del 5 amb la passada del porter 1 (a=%s ty=%s s=%s)" % (a.get("a"), a.get("ty"), a.get("s")))
            # a Ràpid, cap pregunta més
            await pg.evaluate("() => { window.__peli.m.det = 'rap'; window.__peli.m.clock.acc = (window.__peli.m.clock.acc || 0) + 30; }")
            await tap("#qui [data-act='player'][data-v='6']"); await tap("#que [data-act='ptype'][data-v='CD']")
            if await st() == "zona": await tap("[data-act='zone'][data-v='6C']")
            await tap("#que [data-act='gres'][data-v='G:5']")
            ok(await st() in ("qui", "cap"), "a Ràpid, el gol de contraatac no pregunta la passada")
            print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
            await b.close()
        # ---------------- 2) el balanç del porter, a l'informe
        for lang in ("ca", "en"):
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1366, "height": 900})
            await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP(lang))) + "); localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(M)) + "); }")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600)
            await obre_porters(pg)
            t = await pg.evaluate(TAULA)
            print("informe (%s):" % lang)
            if lang == "ca":
                P = lambda k: t.get("Porters|" + k, {})
                ok([P("12 Porter Dotze").get(x) for x in ("Aturades", "Gols reb.", "Llanç. reb.", "% atur.", "Gols", "Llanç.", "Assist.", "Pèrd.", "2'", "Verm.", "Balanç")] == ["56", "1", "57", "98%", "1", "2", "1", "1", "1", "1", "-2"],
                   "porter 12: aturades 56, gols rebuts 1, llançaments rebuts 57, camp a camp 1 de 2, passada 1, mal passe, 2′ i vermella → balanç −2 (%s)" % P("12 Porter Dotze"))
                ok(P("79 Porter Setanta").get("Llanç. reb.") == "28" and P("79 Porter Setanta").get("Assist.") == "1" and P("79 Porter Setanta").get("Balanç") == "+1", "porter 79: 28 llançaments rebuts, la passada suma → +1 (%s)" % P("79 Porter Setanta").get("Balanç"))
                ok(P("Total").get("Balanç") == "-1" and P("0 Porteria buida").get("Balanç", "") == "", "total −1 i la porteria buida sense balanç (%s)" % P("Total").get("Balanç"))
                R = t.get("Porters del rival|16 Porter Rival", {})
                ok(R.get("Llanç. reb.") == "33" and R.get("Balanç en atac") == "+1", "porter del rival 16: 33 llançaments rebuts, balanç +1 amb la seva passada (%s)" % R)
                kp = await pg.evaluate("() => [...document.querySelectorAll('#rep .kpis .kpi')].map(k => [k.querySelector('span').textContent, k.querySelector('b').textContent])")
                ok(["balanç en atac", "-1"] in [[x[0], x[1]] for x in kp], "xifres clau del porter (tots): balanç en atac −1 (%s)" % [x for x in kp if "balanç" in x[0]])
                await pg.evaluate("() => { const x = [...document.querySelectorAll(\"#rep [data-act='repgk']\")].find(e => e.getAttribute('data-v') === '12'); if (x) x.click(); }"); await pg.wait_for_timeout(400)
                kp = await pg.evaluate("() => [...document.querySelectorAll('#rep .kpis .kpi')].map(k => [k.querySelector('span').textContent, k.querySelector('b').textContent])")
                ok(["balanç en atac", "-2"] in [[x[0], x[1]] for x in kp], "xifres clau del porter 12: balanç en atac −2 (%s)" % [x for x in kp if "balanç" in x[0]])
                nota = await pg.evaluate("() => [...document.querySelectorAll('#rep .gkcmp .note')].map(x => x.textContent).join(' ')")
                ok("contraatac que acaba en gol" in nota and "mals passes" in nota and "vermelles" in nota, "la nota explica què compta al balanç del porter")
                # la fitxa del porter
                await pg.evaluate("() => { const s = document.getElementById('repjug'); s.value = '12'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(600)
                fx = await pg.evaluate("() => { const c = [...document.querySelectorAll('#rep .repcard')]; const kp = (h) => { const x = c.find(e => (e.querySelector('h3') || {}).textContent && e.querySelector('h3').textContent.indexOf(h) === 0); return x ? [...x.querySelectorAll('.pkpis > div')].map(d => [d.querySelector('span').textContent, d.querySelector('b').textContent]) : []; }; return { top: kp('12 '), gk: kp('Com a porter'), nota: ((c.find(e => (e.querySelector('h3') || {}).textContent === 'Com a porter') || {}).textContent || '') }; }")
                ok(["Balanç", "-2"] in fx["top"], "fitxa del 12: el balanç és el del porter, −2 (%s)" % [x for x in fx["top"] if x[0] == "Balanç"])
                ok(["Llançaments rebuts", "57"] in fx["gk"] and "contraatac que acaba en gol" in fx["nota"], "fitxa del 12, «Com a porter»: 57 llançaments rebuts i l'explicació del balanç (%s)" % fx["gk"])
            else:
                hd = t.get("Goalkeepers|cap", [])
                ok("Shots faced" in hd and "Ast" in hd and "Pres." not in hd, "en anglès, la taula dels porters diu «Shots faced» i «Ast» (no «Pres.») (%s)" % hd)
            print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
