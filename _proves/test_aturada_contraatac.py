# Des del 8/12/2026, al nivell Complet:
# 1) Després d'una aturada, què passa amb la pilota: «Controlada pel porter», «Ha sortit fora», rebot de l'atac (rebot ofensiu,
#    la mateixa possessió) o rebot d'un defensor (recuperació). El porter que ha aturat no surt a la llista de la defensa.
# 2) L'assistència de tots els contraatacs (directe, 2a onada i contragol): «Assistència del contraatac», amb la passada del porter
#    en un toc (destacada al directe) i «Sense assistència».
# A Ràpid no es pregunta res de tot això. Es prova a la tauleta i al mòbil, i els textos en castellà.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
ROSTER = [{"d": 1, "n": "Porter", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (2, 3, 4, 5, 6, 7, 9)]
RIVALS = [{"d": 6, "n": "Rival Sis"}, {"d": 9, "n": "Rival Nou"}, {"d": 11, "n": "Rival Onze"}, {"d": 16, "n": "Porter Rival", "gk": True}]
def init(lang):
    M = {"id": "P01", "rival": "CH Prova", "date": "2026-12-08", "durada": 30, "part": 1, "clock": {"acc": 300, "start": None}, "gk": 1, "rgk": 16, "rivals": RIVALS, "acts": [], "seq": 0,
         "squad": [1, 2, 3, 4, 5, 6, 7, 9], "upd": 1, "det": "com"}
    APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {"P01": {"rival": "CH Prova", "n": 0, "upd": 1, "sc": [0, 0], "date": "2026-12-08"}}, "guideV": 1, "lang": lang}
    return "window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); const M = " + json.dumps(M) + "; M.clock.start = Date.now() - 1000; localStorage.setItem('peli-directe:m:P01', JSON.stringify(M)); }"
VIS = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
PANEL = """() => { const h = document.querySelector('#on h2.step'), hint = [...document.querySelectorAll('#on .hint')].map(x => x.textContent.trim());
  const row = [...document.querySelectorAll('#on .oppx button, #on > button.wide')].filter(x => x.getBoundingClientRect().width).map(x => [x.getAttribute('data-v'), x.textContent.trim(), x.classList.contains('strong')]);
  const pl = [...document.querySelectorAll('#on .roster [data-v]')].filter(x => x.getBoundingClientRect().width).map(x => +x.getAttribute('data-v'));
  return { t: h ? h.textContent.replace(/\\s+/g, ' ').trim() : '', hint, row, pl }; }"""
LAST = "() => { const l = window.__peli.m.acts; const a = l[l.length - 1] || {}; return { e: a.e, d: a.d, a: a.a, ty: a.ty || null, s: a.s, rbe: a.rbe, rbd: a.rbd, rbx: a.rbx || null, n: l.length }; }"
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, txt):
            nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt))
        for nom, dev in (("tauleta", {"viewport": {"width": 1280, "height": 800}}), ("mòbil", p.devices["Pixel 7"])):
            b = await p.chromium.launch(); ctx = await b.new_context(**dev); await ctx.add_init_script(init("ca"))
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            tap = lambda s: pg.evaluate(VIS, s)
            st = lambda: pg.evaluate("() => window.__peli.pending ? window.__peli.step() : 'fet'")
            async def apunta(eq, d, ty, z, res):
                await pg.evaluate("() => { window.__peli.m.clock.acc = (window.__peli.m.clock.acc || 0) + 40; }")
                if eq == "N": await tap("#qui [data-act='player'][data-v='%d']" % d)
                elif nom == "tauleta": await tap("[data-act='rplayer'][data-v='%d']" % d)
                else:
                    await tap("#qui [data-act='rival']"); await pg.wait_for_timeout(80)
                    if not await tap("[data-act='rplayer'][data-v='%d']" % d):
                        for ch in str(d): await tap("[data-act='digit'][data-v='%s']" % ch)
                        await tap("[data-act='padok']")
                await pg.wait_for_timeout(80)
                await tap("#que [data-act='ptype'][data-v='%s']" % ty); await pg.wait_for_timeout(80)
                for _ in range(3):
                    s0 = await st()
                    if s0 == "zona": await tap("[data-act='zone'][data-v='%s']" % z)
                    elif s0 == "resultat": await tap("#que [data-act='gres'][data-v='%s']" % res)
                    else: break
                    await pg.wait_for_timeout(80)
                return await st()
            print(nom + ":")
            # ---- 1) el rebot després d'una aturada
            s0 = await apunta("N", 3, "LL", "9C", "A:5"); v = await pg.evaluate(PANEL)
            ok(s0 == "rebot" and "Rebot" in v["t"] and "Després de l'aturada, qui té la pilota?" in v["hint"], "aturada del porter rival: pregunta què passa amb la pilota (%s · %s)" % (s0, v["hint"][:1]))
            ok([x[0] for x in v["row"]] == ["C", "A", ""] and v["row"][0][1] == "Controlada pel porter" and v["row"][0][2] and not v["row"][1][2] and "L'atac" in v["row"][1][1] and v["row"][2][1] == "Ha sortit fora",
               "botons: «Controlada pel porter» (destacat), «L'atac · UE Sarrià» i «Ha sortit fora» (%s)" % [x[1] for x in v["row"]])
            ok(sorted(v["pl"]) == [6, 9, 11], "a la defensa hi ha els jugadors del rival sense el porter que ha aturat, el 16 (%s)" % v["pl"])
            await tap("#on [data-act='rebot'][data-v='C']"); a = await pg.evaluate(LAST)
            ok(a["a"] == "A" and a["rbx"] == "C" and a["rbe"] is None and await st() in ("qui", "fet"), "«Controlada pel porter»: aturada desada amb rbx=C, sense rebot (%s)" % a)
            await apunta("N", 5, "LL", "9E", "A:2"); await tap("#on [data-act='rebot'][data-v='']"); a = await pg.evaluate(LAST)
            ok(a["rbx"] == "F" and a["rbe"] is None, "«Ha sortit fora»: rbx=F (%s)" % a)
            await apunta("N", 6, "LL", "6C", "A:7"); await tap("#on [data-act='rebot'][data-v='A']"); a = await pg.evaluate(LAST)
            ok(a["rbe"] == "N" and a["rbx"] is None, "rebot de l'atac: rbe=N, rebot ofensiu (%s)" % a)
            await apunta("N", 7, "LL", "9C", "A:8"); await tap("#on [data-act='rebot'][data-v='9']"); a = await pg.evaluate(LAST)
            ok(a["rbe"] == "R" and a["rbd"] == 9, "rebot d'un defensor (el 9 del rival): recuperació (%s)" % a)
            # el rival llança i l'atura el nostre porter: a la defensa, els nostres sense el porter
            s0 = await apunta("R", 6, "LL", "9C", "A:4"); v = await pg.evaluate(PANEL)
            ok(s0 == "rebot" and 1 not in v["pl"] and 3 in v["pl"] and "CH Prova" in v["row"][1][1], "aturada del nostre porter: a la defensa, els nostres sense l'1; «L'atac · CH Prova» (%s · %s)" % (v["pl"], v["row"][1][1] if len(v["row"]) > 1 else v["row"]))
            await tap("#on [data-act='rebot'][data-v='3']"); a = await pg.evaluate(LAST)
            ok(a["e"] == "R" and a["rbe"] == "N" and a["rbd"] == 3, "rebot del nostre 3 després de l'aturada: rbe=N, rbd=3 (%s)" % a)
            # Enrere torna al resultat
            s0 = await apunta("N", 9, "LL", "9C", "A:5"); await tap("#on [data-act='back']"); s1 = await st()
            await tap("#que [data-act='gres'][data-v='G:5']"); a = await pg.evaluate(LAST)
            ok(s0 == "rebot" and s1 == "resultat" and a["a"] == "G" and a["d"] == 9 and a["rbe"] is None, "«Enrere» des del rebot torna al resultat (%s → %s → %s)" % (s0, s1, a["a"]))
            # les accions que se'n deriven: les recuperacions (al full) i el rebot ofensiu (a l'informe)
            rec = await pg.evaluate("() => window.__peli.tsv(window.__peli.m.acts, window.__peli.m).split('\\n').map(r => r.split('\\t')).filter(r => r[2] === 'REC').map(r => r[0] + r[1])")
            ok(sorted(rec) == ["N3", "R9"], "recuperacions per rebot: el 9 del rival i el nostre 3 (%s)" % rec)
            # a «Totes les accions»
            await pg.evaluate("() => { const b = document.createElement('button'); b.setAttribute('data-act', 'all'); document.body.appendChild(b); b.click(); b.remove(); }"); await pg.wait_for_timeout(200)
            tx = await pg.evaluate("() => (document.querySelector('#ov table.all') || {}).textContent || ''")
            ok("controlada pel porter" in tx and "ha sortit fora" in tx and "rebot de l'atac" in tx and "rebot 9" in tx, "«Totes les accions» ho diu: controlada pel porter, ha sortit fora, rebot de l'atac, rebot 9")
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c) c.click(); }")
            # ---- 2) l'assistència dels contraatacs
            s0 = await apunta("N", 5, "C2", "6C", "G:5"); v = await pg.evaluate(PANEL)
            gk = [x for x in v["row"] if x[0] == "1"]; sa = [x for x in v["row"] if x[0] == ""]
            ok(s0 == "assist" and "Assistència del contraatac" in v["t"] and any("l'assistència del contraatac" in h for h in v["hint"]), "gol de 2a onada: «Assistència del contraatac» (%s · %s)" % (s0, v["t"]))
            ok(bool(gk) and not gk[0][2] and bool(sa) and sa[0][2] and sa[0][1] == "Sense assistència", "2a onada: «Passada del porter · 1» sense destacar i «Sense assistència» destacat (%s)" % [x[1] for x in v["row"]])
            await tap("#on [data-act='assist'][data-v='3']"); a = await pg.evaluate(LAST)
            ok(a["a"] == "G" and a["ty"] == "C2" and a["s"] == 3, "desat: gol de 2a onada del 5 amb l'assistència del 3 (%s)" % a)
            s0 = await apunta("N", 6, "CG", "6C", "G:2"); await tap("#on [data-act='assist'][data-v='1']"); a = await pg.evaluate(LAST)
            ok(s0 == "assist" and a["ty"] == "CG" and a["s"] == 1, "gol de contragol amb la passada del porter (%s)" % a)
            s0 = await apunta("N", 7, "CD", "6C", "G:4"); v = await pg.evaluate(PANEL)
            gk = [x for x in v["row"] if x[0] == "1"]
            ok(s0 == "assist" and bool(gk) and gk[0][2], "contraatac directe: la passada del porter, destacada (%s)" % [x[1] for x in v["row"]])
            await tap("#on [data-act='assist'][data-v='']"); a = await pg.evaluate(LAST)
            ok(a["ty"] == "CD" and a["s"] is None, "«Sense assistència» (%s)" % a)
            s0 = await apunta("R", 11, "C2", "6C", "G:3"); v = await pg.evaluate(PANEL)
            ok(s0 == "assist" and 11 not in v["pl"] and 6 in v["pl"] and any(x[0] == "16" for x in v["row"]), "gol de 2a onada del rival: els seus jugadors (sense el 11) i el porter 16 (%s · %s)" % (v["pl"], [x[1] for x in v["row"]]))
            await tap("#on [data-act='assist'][data-v='6']"); a = await pg.evaluate(LAST)
            ok(a["e"] == "R" and a["s"] == 6, "desat: l'assistència del 6 del rival (%s)" % a)
            # ---- 3) a Ràpid, cap pregunta d'aquestes
            await pg.evaluate("() => { window.__peli.m.det = 'rap'; }")
            s0 = await apunta("N", 3, "LL", "9C", "A:5"); s1 = await apunta("N", 5, "C2", "6C", "G:5")
            ok(s0 in ("qui", "fet") and s1 in ("qui", "fet"), "a Ràpid, ni el rebot de l'aturada ni l'assistència del contraatac (%s, %s)" % (s0, s1))
            # el rebot ofensiu, a les xifres de l'informe del partit
            await pg.evaluate("() => { const b = document.querySelector(\"[data-act='report']\"); if (b) b.click(); }"); await pg.wait_for_timeout(500)
            ro = await pg.evaluate("() => { const e = [...document.querySelectorAll('#rep *')].find(x => x.children.length === 0 && x.textContent.trim() === 'Rebots ofensius'); return e ? e.parentElement.textContent.replace(/\\s+/g, ' ').trim() : null; }")
            ok(bool(ro) and ro.startswith("Rebots ofensius1"), "informe: «Rebots ofensius» 1 (%s)" % ro)
            print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
            await b.close()
        # ---- 4) els textos nous, en castellà
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 800}); await ctx.add_init_script(init("es"))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
        tap = lambda s: pg.evaluate(VIS, s)
        await tap("#qui [data-act='player'][data-v='3']"); await tap("#que [data-act='ptype'][data-v='LL']"); await tap("[data-act='zone'][data-v='9C']"); await tap("#que [data-act='gres'][data-v='A:5']")
        v1 = await pg.evaluate(PANEL); await tap("#on [data-act='rebot'][data-v='C']")
        await tap("#qui [data-act='player'][data-v='5']"); await tap("#que [data-act='ptype'][data-v='CG']"); await tap("[data-act='zone'][data-v='6C']"); await tap("#que [data-act='gres'][data-v='G:5']")
        v2 = await pg.evaluate(PANEL)
        print("castellà:")
        ok("Después de la parada, ¿quién tiene el balón?" in v1["hint"] and v1["row"][0][1] == "Controlada por el portero" and v1["row"][2][1] == "Ha salido fuera", "rebot: %s · %s" % (v1["hint"][:1], [x[1] for x in v1["row"]]))
        ok("Asistencia del contraataque" in v2["t"] and any("asistencia del contraataque" in h for h in v2["hint"]) and any(x[1] == "Sin asistencia" for x in v2["row"]), "contraatac: %s · %s" % (v2["t"], [x[1] for x in v2["row"]]))
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
