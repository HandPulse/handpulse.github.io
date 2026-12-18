# Privacitat dels fitxers que surten de l'app (auditoria conjunta, etapa C; auditoria 3·S4, auditoria 2·F09; decidit el 17/12/2026).
# 1) L'avís, sempre visible al costat de cada botó de compartir: menú del partit, capçalera de l'informe (no en un partit compartit),
#    finestra de la còpia, de tancar una temporada i de Privacitat.
# 2) La còpia amb contrasenya (opcional, amb una casella): el fitxer no deixa llegir res sense la contrasenya (cap nom, cap dada), la
#    contrasenya no es desa enlloc, la casella sí; si les dues no coincideixen o és curta, no es desa; «Comprova la còpia», «Importa la
#    còpia» i el fitxer de la temporada demanen la contrasenya a la mateixa finestra; amb una d'equivocada, o un fitxer tocat, no s'obre
#    res; un fitxer amb una forma estranya ni la demana; «Envia la còpia» l'envia protegida, i si el navegador ja no deixa obrir el menú
#    de compartir, un segon toc envia la mateixa sense tornar-la a xifrar. Sense la casella, tot com abans.
# Amb la versió 20261217 (4), falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, re
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, e, d, a, **x):
    r = {"i": i, "t": 60 * i, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    r.update(x); return r
ROSTER = [{"d": d, "n": "Jugador Prova %d" % d, "gk": d in (1, 12)} for d in range(1, 17)]
def partit(pid, uid, rival, date, n):
    return {"id": pid, "uid": uid, "rival": rival, "date": date, "durada": 30, "part": 2, "clock": {"acc": 1800, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
            "done": True, "squad": [1, 3, 5, 7, 9], "noms": {str(d): "Jugador Prova %d" % d for d in (1, 3, 5, 7, 9)},
            "acts": [A(i, "N" if i % 2 else "R", (3, 5, 7, 9)[i % 4] if i % 2 else 4, "G") for i in range(1, n + 1)], "seq": n, "comp": "Lliga", "jor": "1" + pid[-1], "upd": n}
MS = [partit("P01", "uprovaC1", "CH Rival Oest", "2025-10-12", 5), partit("P02", "uprovaC2", "CH Rival Mar", "2026-03-08", 3), partit("P03", "uprovaC3", "CH Rival Muntanya", "2026-12-06", 4)]
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "season": "2026-27", "durada": 30, "current": None, "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "diagQ": 0, "fvM": 2, "fv": 2, "roster": ROSTER,
       "index": {mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": mm["upd"], "date": mm["date"], "comp": "Lliga", "jor": mm["jor"], "done": True, "tr": 0} for mm in MS}}
NOU = {"v": 1, "team": "", "durada": 30, "current": None, "roster": [], "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 1, "diagQ": 0, "fvM": 2, "fv": 2, "lang": "ca"}
PW = "Clau-de-Prova-2026"
def INIT(ap, ms):
    s = ("window.__hpTest = true; window.print = () => {}; window.__dl = []; window.__bl = {}; window.__sd = []; window.__shareFail = 0; "
         "(function () { var o = URL.createObjectURL; URL.createObjectURL = function (b) { var u = o.call(URL, b); window.__bl[u] = b; return u; }; })(); "
         "HTMLAnchorElement.prototype.click = function () { if (this.download) window.__dl.push({ name: this.download, url: this.href }); }; "
         "navigator.canShare = () => true; navigator.share = (sd) => { window.__sd.push(sd); if (window.__shareFail > 0) { window.__shareFail--; "
         "const e = new Error('activació'); e.name = 'NotAllowedError'; return Promise.reject(e); } return Promise.resolve(); }; "
         "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(ap)) + "); ")
    for mm in ms: s += "localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); "
    return s + "}"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
L1 = "Porta els noms dels jugadors: envia'l només a l'equip."
L2 = "El que comparteixes porta noms de jugadors: envia-ho només a l'equip."
L3 = "La còpia porta els noms i les dades dels jugadors"

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        errs = []
        async def obre(ap, ms, mida=(412, 900)):
            ctx = await b.new_context(viewport={"width": mida[0], "height": mida[1]}); await ctx.add_init_script(INIT(ap, ms))
            await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(800); await pg.evaluate(CLOSE)
            return ctx, pg
        async def txt(pg, sel):
            return await pg.evaluate("(s) => { const e = document.querySelector(s); return e && !e.hidden && e.getClientRects().length ? e.textContent : ''; }", sel)
        async def espera(pg, cond, ms=15000):
            for _ in range(ms // 100):
                if await pg.evaluate(cond): return True
                await pg.wait_for_timeout(100)
            return False
        async def baixat(pg, n):   # el fitxer que l'app ha desat (nom i contingut)
            if not await espera(pg, "() => window.__dl.length >= %d" % n): return {"name": "", "text": ""}
            return await pg.evaluate("async (n) => { const d = window.__dl[n - 1]; return { name: d.name, text: await window.__bl[d.url].text() }; }", n)
        async def finestra_copia(pg):
            if not await pg.evaluate("() => !!document.querySelector('#home [data-act=backup]') && document.querySelector('#home').offsetParent !== null"):
                await pg.evaluate("() => { const h = document.querySelector('[data-act=home]'); if (h) h.click(); }"); await pg.wait_for_timeout(300); await pg.evaluate(CLOSE)
            await pg.click("#home [data-act=backup]"); await pg.wait_for_timeout(400)
        async def contrasenyes(pg, a, c):
            await pg.fill("#bkpwa", a); await pg.fill("#bkpwb", c)
        def tancada(t):   # el fitxer protegit: cap dada llegible
            try: o = json.loads(t)
            except Exception: return False
            return (o.get("handpulse") == "copia-xifrada" and o.get("v") == 1 and o.get("kdf") == "PBKDF2-SHA256" and o.get("alg") == "AES-GCM-256" and o.get("it") >= 600000
                    and len(o.get("salt", "")) == 24 and len(o.get("iv", "")) == 16 and len(o.get("ct", "")) > 100
                    and not any(x in t for x in ("Jugador", "Sarri", "CH Rival", "peligrograma", "matches", "roster")))

        print("A) L'avís, al costat de cada botó de compartir:")
        # un partit a mig apuntar (P03), per veure el menú del partit
        p3 = dict(MS[2], done=False, clock={"acc": 1500, "start": None}); ix = dict(APP["index"]); ix["P03"] = dict(ix["P03"], done=False)
        ctx, pg = await obre(dict(APP, current="P03", index=ix), [MS[0], MS[1], p3])
        await pg.click("#home [data-act=partits]"); await pg.wait_for_timeout(300)
        await pg.click("#ov [data-act=gomatch]"); await pg.wait_for_timeout(500); await pg.evaluate(CLOSE)
        await pg.click("#board .match"); await pg.wait_for_timeout(300)
        ok(L1 in await txt(pg, "#ov [data-act=mshare]"), "al menú del partit, «Comparteix el partit» porta l'avís")
        await pg.evaluate(CLOSE)
        await pg.evaluate("() => { window.__peli.rep.sel = 'P01'; window.__peli.openReport(); }"); await pg.wait_for_timeout(600)
        ok(L2 in await txt(pg, "#rep .rpriv"), "a l'informe, sota «Comparteix», Excel i PDF")
        await pg.evaluate("() => window.__peli.shareIds(['P02'])"); await pg.wait_for_timeout(300)
        sh = await pg.evaluate("async () => window.__sd.length ? await window.__sd[window.__sd.length - 1].files[0].text() : ''")
        await pg.click("#rep [data-act=rclose]"); await pg.wait_for_timeout(300)
        await pg.evaluate("(t) => window.__peli.openShared(JSON.parse(t))", sh); await pg.wait_for_timeout(600)
        ok(await pg.evaluate("() => window.__peli.isView() && !document.querySelector('#rep .rpriv')"), "en un partit compartit (només lectura, sense «Comparteix»), no hi surt")
        await pg.click("#rep [data-act=rclose]"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => document.querySelector('[data-act=home]') && document.querySelector('[data-act=home]').click()"); await pg.wait_for_timeout(300)
        await pg.evaluate(CLOSE)
        await finestra_copia(pg)
        ok(L3 in await txt(pg, "#ov .privn"), "a la finestra de la còpia")
        await pg.evaluate("() => { const b = document.querySelector('#ov [data-act=close]'); if (b) b.click(); }"); await pg.wait_for_timeout(200)
        await pg.click("#home [data-act=privacitat]"); await pg.wait_for_timeout(300)
        ok("protegir amb contrasenya" in await txt(pg, "#ov .privn"), "i a Privacitat")
        await pg.evaluate("() => { const b = document.querySelector('#ov [data-act=privback]'); if (b) b.click(); }"); await pg.wait_for_timeout(200); await pg.evaluate(CLOSE)

        print("B) Desar la còpia amb contrasenya:")
        await finestra_copia(pg)
        ok(await pg.evaluate("() => { const c = document.getElementById('bkpwon'); return !!c && !c.checked && !document.getElementById('bkpwa'); }"), "la casella hi és, sense marcar")
        await pg.click("#bkpwon"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate("() => !!document.getElementById('bkpwa') && !!document.getElementById('bkpwb') && window.__peli.app.bkLock === true"), "en marcar-la, surten els dos camps")
        await pg.click("#ov [data-act=bkexport]"); await pg.wait_for_timeout(400)
        e1 = await txt(pg, "#ov .pwbox .note.due")
        await contrasenyes(pg, PW, PW + "x"); await pg.click("#ov [data-act=bkexport]"); await pg.wait_for_timeout(400)
        e2 = await txt(pg, "#ov .pwbox .note.due")
        ok("8 caràcters" in e1 and "no coincideixen" in e2 and await pg.evaluate("() => window.__dl.length") == 0, "curta o diferent: ho diu i no desa res (%s · %s)" % (e1, e2))
        await contrasenyes(pg, PW, PW); await pg.click("#ov [data-act=bkexport]")
        f1 = await baixat(pg, 1)
        ok(f1["name"].startswith("handpulse_copia_") and f1["name"].endswith("_protegida.json") and tancada(f1["text"]),
           "es desa protegida: el fitxer no deixa llegir cap nom ni cap dada (%s, %d kB)" % (f1["name"], len(f1["text"]) // 1024))
        guardat = await pg.evaluate("(pw) => { const t = []; for (let i = 0; i < localStorage.length; i++) t.push(localStorage.getItem(localStorage.key(i))); for (let i = 0; i < sessionStorage.length; i++) t.push(sessionStorage.getItem(sessionStorage.key(i))); return t.join('|').indexOf(pw) >= 0; }", PW)
        ok(not guardat, "la contrasenya no queda desada enlloc de l'aparell")
        await finestra_copia(pg)
        ok(await pg.evaluate("() => document.getElementById('bkpwon').checked && document.getElementById('bkpwa').value === ''"), "en tornar-hi, la casella continua marcada i la contrasenya s'ha d'escriure de nou")

        print("C) Comprovar-la al mateix aparell:")
        await pg.set_input_files("#bkfile", files=[{"name": f1["name"], "mimeType": "application/json", "buffer": f1["text"].encode()}])
        await pg.click("#ov [data-act=bkcheck]"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("() => !!document.getElementById('bkpwin')") and "protegida amb contrasenya" in await txt(pg, "#ov .bkask"), "demana la contrasenya a la mateixa finestra")
        await pg.fill("#bkpwin", "Una-Altra-Clau"); await pg.click("#ov [data-act=bkunlock]")
        await espera(pg, "() => /no és correcta/.test((document.querySelector('#ov .bkask') || {}).textContent || '')")
        ok("no és correcta" in await txt(pg, "#ov .bkask") and not await pg.evaluate("() => /Còpia comprovada/.test(document.getElementById('bkmsg').textContent)"), "amb una d'equivocada no s'obre")
        bk0 = await pg.evaluate("() => window.__peli.app.bkOk || 0")
        await pg.fill("#bkpwin", PW); await pg.press("#bkpwin", "Enter")
        await espera(pg, "() => /Còpia comprovada/.test((document.getElementById('bkmsg') || {}).textContent || '')")
        ok("Còpia comprovada" in await txt(pg, "#bkmsg") and await pg.evaluate("(b) => (window.__peli.app.bkOk || 0) > b", bk0) and not await pg.evaluate("() => !!document.getElementById('bkpwin')"),
           "amb la bona (i la tecla Retorn), «Còpia comprovada» (%s)" % (await txt(pg, "#bkmsg"))[:60])

        print("D) Enviar-la protegida:")
        await contrasenyes(pg, PW, PW)
        await espera(pg, "() => { const b = document.querySelector('#ov [data-act=bkshare]'); return !!b && !b.disabled; }")
        await pg.evaluate("() => { window.__shareFail = 1; }")
        await pg.click("#ov [data-act=bkshare]")
        await espera(pg, "() => window.__sd.length >= 2")
        await pg.wait_for_timeout(300)
        t1 = await txt(pg, "#toast")
        s1 = await pg.evaluate("async () => { const f = window.__sd[window.__sd.length - 1].files[0]; return { name: f.name, type: f.type, text: await f.text() }; }")
        await pg.click("#ov [data-act=bkshare]"); await espera(pg, "() => window.__sd.length >= 3")
        s2 = await pg.evaluate("async () => { const f = window.__sd[window.__sd.length - 1].files[0]; return { name: f.name, text: await f.text() }; }")
        ok(s1["name"].endswith("_protegida.txt") and s1["type"] == "text/plain" and tancada(s1["text"]), "«Envia la còpia» l'envia protegida (%s)" % s1["name"])
        ok("torna a tocar" in t1 and s2["text"] == s1["text"], "si el navegador ja no deixa obrir el menú, un segon toc envia la mateixa, sense tornar-la a xifrar")
        await ctx.close()

        print("E) Recuperar-la en un aparell nou:")
        ctx, pg = await obre(NOU, [])
        await finestra_copia(pg)
        await pg.set_input_files("#bkfile", files=[{"name": f1["name"], "mimeType": "application/json", "buffer": f1["text"].encode()}])
        await pg.click("#ov [data-act=bkimport]"); await pg.wait_for_timeout(500)
        await pg.click("#ov [data-act=bkunno]"); await pg.wait_for_timeout(300)
        ok(not await pg.evaluate("() => !!document.getElementById('bkpwin')") and await pg.evaluate("() => Object.keys(window.__peli.app.index).length") == 0, "«Cancel·la»: no s'importa res")
        await pg.set_input_files("#bkfile", files=[{"name": f1["name"], "mimeType": "application/json", "buffer": f1["text"].encode()}])
        await pg.click("#ov [data-act=bkimport]"); await pg.wait_for_timeout(500)
        await pg.fill("#bkpwin", PW); await pg.click("#ov [data-act=bkunlock]")
        await espera(pg, "() => Object.keys(window.__peli.app.index).length >= 3")
        r = await pg.evaluate("() => ({ ids: Object.keys(window.__peli.app.index).sort(), n: window.__peli.app.roster.length, a: (window.__peli.matchOf('P01') || {acts: []}).acts.length, team: window.__peli.app.team })")
        ok(r["ids"] == ["P01", "P02", "P03"] and r["n"] == 16 and r["a"] == 5 and r["team"] == "UE Sarrià", "amb la contrasenya, es recupera tot: partits, accions i plantilla (%s)" % r)
        print("F) Fitxers tocats o amb una forma estranya:")
        o = json.loads(f1["text"]); ct = o["ct"]; o["ct"] = ("B" if ct[40] != "B" else "C").join([ct[:40], ct[41:]])
        tocat = json.dumps(o)
        await finestra_copia(pg)
        await pg.set_input_files("#bkfile", files=[{"name": "tocada.json", "mimeType": "application/json", "buffer": tocat.encode()}])
        await pg.click("#ov [data-act=bkcheck]"); await pg.wait_for_timeout(400)
        await pg.fill("#bkpwin", PW); await pg.click("#ov [data-act=bkunlock]")
        await espera(pg, "() => /malmès/.test((document.querySelector('#ov .bkask') || {}).textContent || '')")
        ok("malmès" in await txt(pg, "#ov .bkask"), "un fitxer tocat no s'obre ni amb la bona contrasenya")
        await pg.click("#ov [data-act=bkunno]"); await pg.wait_for_timeout(200)
        o = json.loads(f1["text"]); o["it"] = 99999999
        await pg.set_input_files("#bkfile", files=[{"name": "estranya.json", "mimeType": "application/json", "buffer": json.dumps(o).encode()}])
        await pg.click("#ov [data-act=bkcheck]"); await pg.wait_for_timeout(500)
        ok(not await pg.evaluate("() => !!document.getElementById('bkpwin')") and "no és una còpia de HandPulse" in await txt(pg, "#bkmsg"),
           "una forma estranya (milions de voltes) ni demana la contrasenya (%s)" % (await txt(pg, "#bkmsg")).replace("\u2717", "").strip()[:60])
        await ctx.close()

        print("G) La còpia de la temporada, protegida:")
        ctx, pg = await obre(APP, MS)
        await finestra_copia(pg)
        await pg.click("#bkpwon"); await pg.wait_for_timeout(300)
        await pg.click("#ov [data-act=tanca]"); await pg.wait_for_timeout(400)
        ok(L3 in await txt(pg, "#ov .privn") and await pg.evaluate("() => document.getElementById('bkpwon').checked"), "a «Tanca una temporada», l'avís i la casella")
        await contrasenyes(pg, PW, PW); await pg.click("#ov [data-act=tcsave]")
        f2 = await baixat(pg, 1)
        ok(f2["name"] == "HandPulse_temporada_2025-26_protegida.json" and tancada(f2["text"]), "es desa protegida (%s)" % f2["name"])
        await pg.set_input_files("#tcfile", files=[{"name": f2["name"], "mimeType": "application/json", "buffer": f2["text"].encode()}])
        await pg.click("#ov [data-act=tccheck]"); await pg.wait_for_timeout(500)
        await pg.fill("#bkpwin", PW); await pg.click("#ov [data-act=bkunlock]")
        await espera(pg, "() => { const b = document.querySelector('#ov [data-act=tcgo]'); return !!b && !b.disabled; }")
        ok(await pg.evaluate("() => { const b = document.querySelector('#ov [data-act=tcgo]'); return !!b && !b.disabled; }") and "comprovada" in await txt(pg, "#ov"),
           "es comprova amb la contrasenya i deixa tancar la temporada")
        await ctx.close()

        print("H) Sense la casella, com abans:")
        ctx, pg = await obre(APP, MS)
        await finestra_copia(pg)
        await pg.click("#ov [data-act=bkexport]")
        f3 = await baixat(pg, 1)
        o3 = json.loads(f3["text"]) if f3["text"] else {}
        ok(f3["name"].endswith(".json") and "_protegida" not in f3["name"] and o3.get("peligrograma") == 1 and len(o3.get("matches", {})) == 3, "la còpia de sempre (%s)" % f3["name"])
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
