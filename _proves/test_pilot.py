# Mode pilot (index.html?pilot=1) per al pilot de validació en un partit real (auditoria, etapa D, pas 9; decidit el 21/12/2026).
# Sis persones apunten la mateixa part: P1–P3 a Ràpid i P4–P6 a Complet, amb la llista real dels jugadors que reben pel WhatsApp («Nosaltres»
# i un jugador per línia: dorsal, nom i cognoms, i «porter»; després «Rival»), o només amb dorsals («Nosaltres: 1p 4 7 …»). Comprova: les
# dades a part (les de debò no es toquen), la llista, el partit amb els noms i el rellotge aturat a l'inici de la part triada, el temps i els
# tocs de cada acció, «Acaba» amb dos tocs, el fitxer que s'envia o es desa (amb l'avís dels noms), «Descarta'l», que una recàrrega no surt
# del mode pilot, i que en castellà la finestra surt traduïda. Amb la versió 20261221 (1), falla (no hi ha mode pilot). Noms inventats.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
REAL = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca", "diagQ": 0, "fvM": 2, "fv": 2,
        "roster": [{"d": 7, "n": "Jugador de debò", "gk": False}, {"d": 1, "n": "Porter de debò", "gk": True}], "index": {}}
def INIT(real):
    return ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(real)) + "); } window.__sh = []; navigator.canShare = (d) => !!(d && d.files && d.files.length); " +
            "navigator.share = (d) => d.files[0].text().then(t => { window.__sh.push({ n: d.files[0].name, t: t }); });")
MSG = "Nosaltres: 1p 4 7 9 10 11 12p 14 15 18 21 23\nRival: 1p 3 5 8 13 16p 20 22 33"
LLISTA = ("Hola! La llista per al pilot de dissabte a les 12:00:\nNosaltres (Cadet A)\n1 Roc Mas porter\n4 Lluc Prat\n7 Eloi Bosch\n- 9 Quim Sala\n12 Dídac Coll p\n"
          "*Rival*\n1 Bru Valls porter\n3 Ot Rovira\n5. Iu Vila\n16 BOSCH SALA, HUG porter")
TAP = "(s) => { const e = Array.from(document.querySelectorAll(s)).filter(x => x.offsetParent !== null || x.closest('#ov'))[0] || document.querySelector(s); if (!e) return false; e.click(); return true; }"
OV = "() => { const o = document.getElementById('ov'); return o && !o.hidden ? o.innerText.replace(/\\s+/g, ' ') : ''; }"

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        ctx = await b.new_context(viewport={"width": 412, "height": 915})
        await ctx.add_init_script(INIT(REAL))
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        async def omple(txt):
            await pg.fill("#pilottxt", txt); await pg.wait_for_timeout(120)
            return (await pg.inner_text("#pilotprev")).replace("\n", " | ")

        print("A) S'obre en mode pilot: la seva finestra, sense benvinguda, i les dades de debò no es toquen")
        await pg.goto(HP_URL + "?pilot=1"); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
        ov = await pg.evaluate(OV)
        ok("Pilot de validació" in ov and "Participant" in ov, "surt la finestra del pilot (%s…)" % ov[:60])
        ok("Mode pilot" in await pg.evaluate("() => document.body.innerText"), "a l'inici, la barra «Mode pilot»")
        real = await pg.evaluate("() => JSON.parse(localStorage.getItem('peli-directe:app'))")
        ok(real["roster"][0]["n"] == "Jugador de debò" and not real.get("index"), "les dades de debò, intactes")

        print("B) La llista dels jugadors (o només dorsals)")
        r = await omple(MSG)
        r = await omple(LLISTA)
        ok(r == "Nosaltres: 5 jugadors · porters: 1, 12 | Rival: 4 jugadors · porters: 1, 16", "la llista de la guia (noms, «porter», «p», pics i negretes): %s" % r)
        r = await omple(MSG)
        ok(r == "Nosaltres: 12 jugadors · porters: 1, 12 | Rival: 9 jugadors · porters: 1, 16", "només dorsals: %s" % r)
        r = await omple("1p 4 7\n1p 3 5")
        ok(r == "Nosaltres: 3 jugadors · porters: 1 | Rival: 3 jugadors · porters: 1", "sense paraules, la 1a línia és la nostra: %s" % r)
        r = await omple("Rival: 1(p) 3, 5; 8\nNosaltres (Cadet 2): 1 p, 4, 7")
        ok(r == "Nosaltres: 3 jugadors · porters: 1 | Rival: 4 jugadors · porters: 1", "amb comes, «(p)» i un 2 al nom de l'equip: %s" % r)
        r = await omple("Nosaltres: 1p 4 7 Rival: 2p 3 5 7")
        ok(r == "Nosaltres: 3 jugadors · porters: 1 | Rival: 4 jugadors · porters: 2", "tot en una línia: %s" % r)
        r = await omple("Nosaltres: 4 7 9\nRival: 1p 3")
        await pg.evaluate(TAP, "#ov [data-act=pilotpick][data-v='p:P2']"); await pg.wait_for_timeout(150)
        await pg.evaluate(TAP, "#ov [data-act=pilotgo]"); await pg.wait_for_timeout(200)
        w = await pg.inner_text("#pilotwarn")
        ok("porter" in w and await pg.evaluate("() => !window.__peli.m"), "sense porter, avisa i no obre res (%s)" % w)
        await omple("Nosaltres: " + " ".join("%d%s" % (d, "p" if d == 1 else "") for d in range(1, 19)) + "\nRival: 1p")
        await pg.evaluate(TAP, "#ov [data-act=pilotgo]"); await pg.wait_for_timeout(200)
        w = await pg.inner_text("#pilotwarn")
        ok("16" in w and "2" in w, "més de 16, avisa (%s)" % w)

        print("C) P2 (Ràpid), 2a part, amb la llista: el partit amb els noms i el rellotge aturat a 30:00")
        lv = await pg.evaluate("() => { const b = document.querySelector(\"#ov [data-act=pilotpick][data-v='lv:rap']\"); return b && b.classList.contains('primary'); }")
        ok(lv, "P2 tria sol el nivell Ràpid")
        await pg.evaluate(TAP, "#ov [data-act=pilotpick][data-v='pt:2']"); await pg.wait_for_timeout(120)
        await omple(LLISTA)
        await pg.evaluate(TAP, "#ov [data-act=pilotgo]"); await pg.wait_for_timeout(500)
        st = await pg.evaluate("() => { const m = window.__peli.m, a = window.__peli.app; return { part: m.part, acc: m.clock.acc, run: !!m.clock.start, gk: m.gk, rgk: m.rgk, sq: m.squad, rv: m.rivals.map(x => x.d), det: m.det, pl: m.pilot, team: a.team, noms: a.roster.map(x => [x.d, x.n, !!x.gk]), rnoms: m.rivals.map(x => [x.d, x.n, !!x.gk]) } }")
        ok(st["part"] == 2 and st["acc"] == 1800 and not st["run"], "2a part, rellotge a 30:00 i aturat (%s, %s)" % (st["part"], st["acc"]))
        ok(st["sq"] == [1, 4, 7, 9, 12] and st["rv"] == [1, 3, 5, 16], "els dorsals dels dos equips (%s, %s)" % (st["sq"], st["rv"]))
        ok(st["noms"] == [[1, "Roc Mas", True], [4, "Lluc Prat", False], [7, "Eloi Bosch", False], [9, "Quim Sala", False], [12, "Dídac Coll", True]], "els nostres, amb nom i porters: %s" % st["noms"])
        ok(st["rnoms"] == [[1, "Bru Valls", True], [3, "Ot Rovira", False], [5, "Iu Vila", False], [16, "Hug Bosch Sala", True]], "els del rival, també: %s" % st["rnoms"])
        ok("Lluc Prat" in await pg.evaluate("() => document.getElementById('qui').innerText"), "els noms surten als botons dels jugadors")
        ok(st["gk"] == 1 and st["rgk"] == 1 and st["det"] == "rap" and st["pl"] == {"p": "P2", "lv": "rap", "pt": 2}, "porters i nivell (%s)" % st["pl"])
        ok("Pilot · P2" in await pg.evaluate("() => document.body.innerText"), "l'etiqueta «Pilot · P2» a la barra del partit")
        claus = await pg.evaluate("() => Object.keys(localStorage).filter(k => k.indexOf('peli-directe:') === 0)")
        ok(claus == ["peli-directe:app"], "res de nou a les dades de debò (%s)" % claus)

        print("D) Cada acció porta el temps i els tocs; i es compten els «Desfés»")
        await pg.evaluate("() => { const b = Array.from(document.querySelectorAll('[data-act=clock]')).filter(x => x.offsetParent !== null && !x.closest('#ov'))[0]; if (b) b.click(); }")
        await pg.wait_for_timeout(300)
        await pg.evaluate(TAP, "#qui [data-act='player'][data-v='4']"); await pg.wait_for_timeout(350)
        await pg.evaluate(TAP, "[data-act='action'][data-v='TG']"); await pg.wait_for_timeout(300)
        await pg.evaluate(TAP, "#qui [data-act='player'][data-v='7']"); await pg.wait_for_timeout(300)
        await pg.evaluate(TAP, "[data-act='action'][data-v='PER']"); await pg.wait_for_timeout(300)
        await pg.evaluate(TAP, "[data-act='tipus'][data-v='MP']"); await pg.wait_for_timeout(300)
        ac = await pg.evaluate("() => window.__peli.m.acts.map(a => [a.d, a.a, a.pms, a.ptp])")
        ok(len(ac) == 2 and ac[0][1] == "TG" and ac[0][3] == 2 and ac[1][1] == "PER" and ac[1][3] == 3 and all(a[2] and a[2] >= 300 for a in ac),
           "una groga (2 tocs) i una pèrdua (3 tocs), amb el temps en ms: %s" % ac)
        await pg.evaluate(TAP, "[data-act='undo']"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate("() => window.__peli.m.pundo") == 1 and await pg.evaluate("() => window.__peli.m.acts.length") == 1, "un «Desfés» comptat")

        print("E) Una recàrrega torna al partit del pilot (i una adreça amb ?v= no treu el mode pilot)")
        await pg.goto(HP_URL + "?pilot=1&v=20261221.2"); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
        ok(await pg.evaluate("() => location.search") == "?pilot=1", "l'adreça es queda amb ?pilot=1 (%s)" % await pg.evaluate("() => location.search"))
        ok(await pg.evaluate("() => window.__peli.m && window.__peli.m.pilot && window.__peli.m.acts.length") == 1, "el partit del pilot continua obert")
        src = open(os.path.join(DIR, "..", "index.html"), encoding="utf-8").read()
        ok('(PILOT ? "?pilot=1&v=" : "?v=")' in src, "l'actualització també es queda al mode pilot")

        print("F) «Acaba i desa el resultat»: dos tocs, i el fitxer per enviar")
        await pg.evaluate(TAP, "[data-act='pilot']"); await pg.wait_for_timeout(250)
        await pg.evaluate(TAP, "#ov [data-act=pilotend]"); await pg.wait_for_timeout(250)
        ov = await pg.evaluate(OV)
        ok("Toca un altre cop per acabar" in ov and not await pg.evaluate("() => window.__peli.m.done"), "el primer toc només avisa")
        await pg.evaluate(TAP, "#ov [data-act=pilotend]"); await pg.wait_for_timeout(600)
        sh = await pg.evaluate("() => window.__sh")
        ok(await pg.evaluate("() => !!window.__peli.m.done") and len(sh) == 1 and sh[0]["n"] == "pilot_P2_rap.json", "acabat i enviat: %s" % [x["n"] for x in sh])
        f = json.loads(sh[0]["t"]) if sh else {}
        ok(f.get("handpulse") == "pilot" and f.get("p") == "P2" and f.get("lv") == "rap" and f.get("pt") == 2 and f.get("ver") and f.get("dev"), "el fitxer: participant, nivell, part, versió i aparell")
        ok(len(f.get("match", {}).get("acts", [])) == 1 and f["match"]["acts"][0].get("pms") and f["match"].get("pundo") == 1, "i el partit, amb el temps de cada acció")
        ok(f.get("v") == 3 and f["match"].get("rivals", [{}])[0].get("n") == "Bru Valls", "porta els noms de la llista (v 3)")
        ov = await pg.evaluate(OV)
        ok("Partits del pilot acabats" in ov and "Envia el resultat" in ov and "Desa el fitxer" in ov and "porta els noms dels jugadors" in ov, "a la finestra: enviar-lo, desar-lo i l'avís dels noms")
        await pg.evaluate(TAP, "#ov [data-act=pilotsend]"); await pg.wait_for_timeout(500)
        ok(len(await pg.evaluate("() => window.__sh")) == 2, "es pot tornar a enviar")
        async with pg.expect_download() as dl:
            await pg.evaluate(TAP, "#ov [data-act=pilotsave]")
        d = await dl.value
        ok(d.suggested_filename == "pilot_P2_rap.json", "i desar a l'aparell, per a l'ordinador (%s)" % d.suggested_filename)

        print("G) Una pràctica es descarta amb dos tocs i no en queda res")
        await pg.evaluate(TAP, "#ov [data-act=pilotpick][data-v='p:P5']"); await pg.wait_for_timeout(120)
        await pg.evaluate(TAP, "#ov [data-act=pilotex]"); await pg.wait_for_timeout(150)
        await pg.evaluate(TAP, "#ov [data-act=pilotgo]"); await pg.wait_for_timeout(400)
        pid = await pg.evaluate("() => window.__peli.m.id")
        ok(await pg.evaluate("() => window.__peli.m.det") == "com" and pid != "P01", "P5 a Complet, amb els dorsals d'exemple (%s)" % pid)
        await pg.evaluate(TAP, "[data-act='pilot']"); await pg.wait_for_timeout(200)
        await pg.evaluate(TAP, "#ov [data-act=pilotdrop]"); await pg.wait_for_timeout(150)
        await pg.evaluate(TAP, "#ov [data-act=pilotdrop]"); await pg.wait_for_timeout(400)
        ix = await pg.evaluate("() => Object.keys(window.__peli.app.index)")
        ok(ix == ["P01"] and await pg.evaluate("() => !window.__peli.m"), "descartada: només queda el P01 (%s)" % ix)

        print("H) Sense ?pilot=1, l'HandPulse de debò, com sempre")
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
        t = await pg.evaluate("() => document.body.innerText")
        app = await pg.evaluate("() => window.__peli.app")
        ok("Mode pilot" not in t and "Pilot ·" not in t and app["roster"][0]["n"] == "Jugador de debò" and not app.get("index"), "ni rastre del pilot a les dades de debò")
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await ctx.close()

        print("I) En castellà (l'idioma de l'HandPulse de debò), la finestra del pilot també")
        es = dict(REAL); es["lang"] = "es"
        ctx = await b.new_context(viewport={"width": 412, "height": 915}); await ctx.add_init_script(INIT(es)); await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); await pg.goto(HP_URL + "?pilot=1"); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800)
        ov = await pg.evaluate(OV)
        ok("Piloto de validación" in ov and "Participante" in ov and "Abre el partido" in ov and "Tria" not in ov, "traduïda: %s…" % ov[:70])
        await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
