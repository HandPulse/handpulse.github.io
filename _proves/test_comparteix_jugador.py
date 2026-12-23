# Amb un jugador triat a l'informe, «Comparteix» i «Excel (CSV)» són només d'aquell jugador, com el PDF (decisió del 22/12/2026).
# Comprova, en un partit, la temporada i un entrenament: «Comparteix» envia la seva fitxa (el mateix text que «Envia-la al jugador») i no el
# fitxer del partit; l'Excel porta totes les accions on surt i cap altra, amb els mateixos recomptes que la fitxa, i una columna al final que
# diu què hi fa. Els porters, amb les aturades. Un jugador del rival amb el mateix dorsal no s'hi barreja. A l'entrenament, l'equip de cada
# acció i, si hi ha un exercici triat, només les d'aquell. El partit en joc també hi surt. Amb «Tot l'equip», tot com sempre.
# Amb la versió 20261222 (1), falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, csv, io, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
SEL = "([i, v]) => { const s = document.getElementById(i); if (!s) return null; s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); return s.value; }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAP = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"
# el que l'app envia (navigator.share o el porta-retalls) i els fitxers que desa (nom i contingut)
HOOK = """(share) => { window.__sh = []; window.__cb = []; window.__dl = []; const bl = {}, o = URL.createObjectURL;
  URL.createObjectURL = function (b) { const u = o.call(URL, b); bl[u] = b; return u; };
  const k = HTMLAnchorElement.prototype.click; HTMLAnchorElement.prototype.click = function () { if (this.download) { const n = this.download; bl[this.href].text().then(t => window.__dl.push({ n: n, t: t })); return; } return k.call(this); };
  Object.defineProperty(navigator, 'share', { configurable: true, value: share ? (d) => { window.__raw = d; window.__sh.push({ title: d.title, text: d.text, f: (d.files || []).map(x => x.name) }); return Promise.resolve(); } : undefined });
  Object.defineProperty(navigator, 'canShare', { configurable: true, value: share ? () => true : undefined });
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: (t) => { window.__cb.push(t); return Promise.resolve(); } } }); }"""

ROSTER = [{"d": 1, "n": "Porter Un", "gk": True}, {"d": 12, "n": "Porter Dos", "gk": True}, {"d": 5, "n": "Nil Bosc", "gk": False}, {"d": 7, "n": "Pol Martí", "gk": False},
          {"d": 9, "n": "Àlex Roca", "gk": False}, {"d": 11, "n": "Jan Nou", "gk": False}]
def A(i, e, d, a, **kw):
    x = {"i": i, "t": 60 * i + 5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 1, "x": 0,
         "w": 1797000000000 + 1000 * i}
    x.update(kw); return x
def P(mid, dt, acts, **kw):
    x = {"id": mid, "uid": "u" + mid, "rival": "CH Prova", "date": dt, "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": 1,
         "rivals": [{"d": 1, "n": "Porter Rival", "gk": True}, {"d": 4, "n": "Rival Quatre"}, {"d": 7, "n": "Rival Set"}], "acts": acts, "seq": len(acts), "squad": [1, 12, 5, 7, 9], "comp": "Lliga", "jor": mid[1:], "lloc": "Casa",
         "upd": 5, "done": True, "fv": 2}
    x.update(kw); return x
# el rival també porta un 7, i el seu porter, l'1 (com el nostre)
P01 = P("P01", "2026-10-03", [
    A(1, "N", 7, "G", s=5), A(2, "N", 5, "G", s=7), A(3, "N", 9, "A", s=7), A(4, "N", 7, "F"), A(5, "N", 7, "PER", k="MP", od=7), A(6, "N", 7, "2M", od=4), A(7, "N", 5, "G"),
    A(8, "N", 9, "G", z="7M", pv=7), A(9, "R", 7, "G"), A(10, "R", 7, "A"), A(11, "R", 4, "PER", k="MP", od=7), A(12, "R", 4, "F"), A(13, "R", 4, "G", gk=12), A(14, "R", 7, "A", gk=12, rbe="N", rbd=7)],
    pn={"7": "Bona defensa"})
P02 = P("P02", "2026-10-10", [A(1, "N", 7, "G"), A(2, "R", 4, "A"), A(3, "R", 4, "A"), A(4, "R", 7, "G"), A(5, "N", 5, "G", s=7)], squad=[], rival="BM Costa Nova")   # sense convocatòria
P03 = P("P03", "2026-10-17", [A(1, "N", 7, "G"), A(2, "N", 7, "G"), A(3, "N", 7, "A"), A(4, "R", 4, "A")], part=1, clock={"acc": 1200, "start": None}, done=False, rival="CH La Plana")   # a mitja 1a part
# un entrenament amb tres equips que roden i dos exercicis. Al tercer partidet, l'equip B juga a l'altre costat
def E(i, e, d, a, gi, ei, gk, rgk, **kw): return A(i, e, d, a, gi=gi, ei=ei, gk=gk, rgk=rgk, **kw)
E01 = P("E01", "2026-10-06", [
    E(1, "N", 5, "G", 0, 0, 1, 12), E(2, "R", 7, "G", 0, 0, 1, 12), E(3, "R", 7, "A", 0, 0, 1, 12), E(4, "N", 11, "G", 1, 0, 0, 12), E(5, "R", 9, "G", 1, 0, 0, 12, s=7),
    E(6, "N", 7, "G", 2, 1, 12, 1), E(7, "R", 5, "A", 2, 1, 12, 1)], tr=1, rival="Equip A", squad=[1, 12, 5, 7, 9, 11], gk=12, rgk=1, comp="", jor="", lloc="", ex="Partidet",
    rivals=[{"d": x["d"], "n": x["n"], "gk": x["gk"]} for x in ROSTER], exs=[{"n": "Partidet"}, {"n": "Contraatac"}], exi=1, gmi=2, on=[1, 0],
    teams=[{"n": "Equip A", "ps": [1, 5], "gk": 1, "c": 0}, {"n": "Equip B", "ps": [12, 7, 9], "gk": 12, "c": 1}, {"n": "Equip C", "ps": [11], "gk": 0, "c": 2}],
    gms=[{"ex": 0, "a": 0, "b": 1}, {"ex": 0, "a": 2, "b": 1}, {"ex": 1, "a": 1, "b": 0}])
MS = [P01, P02, P03, E01]
def ix(mm): return {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 5, "date": mm["date"], "comp": mm["comp"], "jor": mm["jor"], "lloc": mm["lloc"], "done": mm["done"], "tr": mm.get("tr", 0),
                    "sc": [sum(1 for a in mm["acts"] if a["a"] == "G" and a["e"] == e) for e in "NR"]}
def init(lang="ca"):
    ap = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 99, "diagQ": 0, "lang": lang, "index": {mm["id"]: ix(mm) for mm in MS}}
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(ap)) + "); " +
            "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in MS) + "}")

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        async def obre(share=True, lang="ca", **opt):
            opt.setdefault("viewport", {"width": 390, "height": 844})
            ctx = await b.new_context(**opt); await ctx.add_init_script(init(lang)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(HOOK, share); await pg.evaluate(CLOSE); return ctx, pg
        async def informe(pg, sel, pj=""):
            await pg.evaluate("(s) => { window.__peli.rep.sel = s; window.__peli.openReport(); }", sel); await pg.wait_for_timeout(450)
            await pg.evaluate(SEL, ["repjug", pj]); await pg.wait_for_timeout(300)
        async def envia(pg, act="rshare"):   # el que surt en tocar «Comparteix»: el text i els fitxers
            await pg.evaluate("() => { window.__sh = []; window.__cb = []; window.__dl = []; }"); await pg.evaluate(TAP, "#rep [data-act='%s']" % act); await pg.wait_for_timeout(350)
            return await pg.evaluate("() => ({ sh: window.__sh, cb: window.__cb, dl: window.__dl.map(x => x.n), toast: (() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent : ''; })() })")
        async def excel(pg):   # el fitxer: nom, capçalera i files
            await pg.evaluate("() => { window.__dl = []; }"); await pg.evaluate(TAP, "#rep [data-act='rcsv']"); await pg.wait_for_timeout(350)
            r = await pg.evaluate("() => window.__dl"); t = await pg.evaluate("() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent : ''; }")
            if not r: return "", [], [], t
            f = list(csv.reader(io.StringIO(r[0]["t"].lstrip("\ufeff")), delimiter=";")); return r[0]["n"], f[0], f[1:], t
        text = lambda r: r["sh"][0]["text"] if r["sh"] and not r["sh"][0]["f"] else ""
        kp = "() => Object.fromEntries([...document.querySelectorAll('#rep .pkpis > div')].map(x => [x.querySelector('span').textContent.trim(), x.querySelector('b').textContent.trim()]).reverse())"   # les xifres de la fitxa
        paper = lambda f, p, a=None: sum(1 for x in f if len(x) > 21 and x[21] == p and (a is None or x[7] == a))

        print("A) Un partit, amb un jugador de camp triat (el rival també porta un 7)")
        ctx, pg = await obre()
        await informe(pg, "P01"); n0, h0, f0, _ = await excel(pg); r = await envia(pg)
        ok(n0 == "HandPulse_2026-10-03_CH_Prova.csv" and len(h0) == 21 and len(f0) == 14 + 5 and r["sh"] and r["sh"][0]["f"] == ["HandPulse_UE_Sarria_P01_CH_Prova.json"],
           "amb «Tot l'equip», com sempre: el fitxer del partit (%s) i l'Excel de tothom (%d accions)" % (r["sh"][:1] and r["sh"][0]["f"], len(f0)))
        pv0 = await pg.evaluate("() => (document.querySelector('#rep .rpriv') || {}).textContent || ''")
        await pg.evaluate(SEL, ["repjug", "7"]); await pg.wait_for_timeout(300)
        k = await pg.evaluate(kp); r = await envia(pg); t = text(r)
        ok(t == "7 Pol Martí · UE Sarrià\nPartit contra CH Prova (03/10): 1 gol en 2 llançaments (50%), 1 assistència, balanç +2.\nNota de l'entrenador: Bona defensa\nTemporada (1 partit): 1 gol en 2 llançaments (50%), 1 assistència, balanç +2.",
           "«Comparteix» envia la seva fitxa: %s" % (t.replace("\n", " / ") or r["sh"]))
        ok(not r["dl"] and r["sh"] and not r["sh"][0]["f"] and "Nil" not in t and "Àlex" not in t, "no envia el fitxer del partit ni el nom de cap company")
        ok(text(await envia(pg, "pshare")) == t and t, "«Envia-la al jugador» envia el mateix")
        n, h, f, _ = await excel(pg)
        ok(n == "HandPulse_2026-10-03_CH_Prova_7_Pol_Martí.csv" and h[:21] == h0 and h[21:] == ["Participació"], "Excel: %s, amb les columnes de sempre i «Participació» al final" % (n or "cap"))
        ok(sorted((x[7], x[21]) for x in f if len(x) > 21) == sorted([("Gol", "Llançament"), ("Fora", "Llançament"), ("Gol", "Assistència"), ("Aturada", "Passada"), ("Pèrdua", "Acció pròpia"), ("2 minuts", "Acció pròpia"),
           ("7 m provocat", "Acció pròpia"), ("Recuperació", "Acció pròpia"), ("Recuperació", "Acció pròpia")]), "hi ha les seves 9 accions: %s" % [(x[7], x[21:]) for x in f])
        ok(f and all(x[4] == "UE Sarrià" for x in f) and all(x[:21] in f0 for x in f), "cap acció del 7 del rival, i cada fila és igual que a l'Excel de tothom")
        ok([paper(f, "Llançament", "Gol"), paper(f, "Llançament"), paper(f, "Assistència")] == [int(k["Gols"]), int(k["Llançaments"]), int(k["Assistències"])] == [1, 2, 1], "els mateixos recomptes que la fitxa: %s" % {x: k[x] for x in ("Gols", "Llançaments", "Assistències")})
        pv = await pg.evaluate("() => { const e = document.querySelector('#rep .rpriv'), r = e.getBoundingClientRect(); return [e.textContent, r.left >= 0 && r.right <= innerWidth && r.height < 40]; }")
        ok("noms de jugadors" in pv0 and pv == ["Comparteix, Excel i PDF porten només les dades d'aquest jugador: envia-ho només a l'equip.", True], "sota els botons ho diu: «%s»" % pv[0])

        print("B) Els porters (el del rival també porta l'1)")
        await informe(pg, "P01", "1"); k = await pg.evaluate(kp); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok(t.split("\n")[1:2] == ["Partit contra CH Prova (03/10): 1 aturada de 2 (50%), balanç en atac 0."], "«Comparteix», amb les aturades: %s" % (t.replace("\n", " / ") or "res"))
        ok([(x[7], x[4], x[12], x[21]) for x in f if len(x) > 21] == [("Gol", "CH Prova", "1", "Porter"), ("Aturada", "CH Prova", "1", "Porter"), ("Fora", "CH Prova", "1", "Porter")], "Excel: els 3 llançaments que ha tingut (%s)" % [(x[7], x[4]) for x in f])
        ok(paper(f, "Porter", "Aturada") == int(k.get("Aturades", -1)) and paper(f, "Porter", "Gol") == int(k.get("Gols rebuts", -1)), "els mateixos recomptes que la fitxa: %s aturades i %s gols rebuts" % (k.get("Aturades"), k.get("Gols rebuts")))
        await informe(pg, "P01", "12"); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("1 aturada de 2 (50%)" in t and len(f) == 2, "l'altre porter, els seus 2 (%s)" % (t.replace("\n", " / ") or "res"))
        await informe(pg, "P02", "1"); t = text(await envia(pg))
        ok("Partit contra BM Costa Nova (10/10): 2 aturades de 3 (67%), balanç en atac 0." in t and "Temporada (2 partits): 3 aturades de 5 (60%), balanç en atac 0." in t, "en un partit sense convocatòria, també (%s)" % (t.replace("\n", " / ") or "res"))

        print("C) La temporada")
        await informe(pg, "TEMP", "7"); k = await pg.evaluate(kp); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok(t == "7 Pol Martí · UE Sarrià\nTemporada (2 partits): 2 gols en 3 llançaments (67%), 2 assistències, balanç +4.", "«Comparteix»: %s" % (t.replace("\n", " / ") or "res"))
        ok(n == "HandPulse_temporada_2026-27_7_Pol_Martí.csv" and len(f) == 9 + 2 and {x[20] for x in f} == {"P01", "P02"} and paper(f, "Llançament", "Gol") == int(k["Gols"]) == 2, "Excel: %s, %d accions dels 2 partits acabats" % (n or "cap", len(f)))
        await informe(pg, "TEMP", "1"); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("Temporada (2 partits): 3 aturades de 5 (60%), balanç en atac 0." in t and paper(f, "Porter", "Aturada") == 3 and paper(f, "Porter", "Gol") == 2, "el porter: %s" % (t.replace("\n", " / ") or "res"))

        print("D) Un partit en joc i un jugador sense cap acció")
        await informe(pg, "P03", "7"); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("Partit contra CH La Plana (17/10): 2 gols en 3 llançaments (67%), 0 assistències, balanç +1." in t and "Temporada (2 partits)" in t and len(f) == 3, "el partit que es mira hi surt encara que no s'hagi acabat (%s)" % (t.replace("\n", " / ") or "res"))
        await informe(pg, "P01", "11"); r = await envia(pg); n, h, f, tx = await excel(pg)
        ok(not r["sh"] and not r["dl"] and "no hi té cap acció" in r["toast"] and not n and "no hi té cap acció" in tx, "sense cap acció, ho diu i no envia ni desa res («%s»)" % r["toast"])

        print("E) Un entrenament amb tres equips i dos exercicis")
        await informe(pg, "E01"); n, h, f, _ = await excel(pg); r = await envia(pg)
        ok(n == "HandPulse_2026-10-06_entrenament.csv" and [x[4] for x in f] == ["Equip A", "Equip B", "Equip B", "Equip C", "Equip B", "Equip B", "Equip A"] and r["sh"] and r["sh"][0]["f"], "«Tot l'equip»: el fitxer sencer, i a l'Excel l'equip de cada acció (%s)" % [x[4] for x in f])
        await pg.evaluate(SEL, ["repjug", "7"]); await pg.wait_for_timeout(300); k = await pg.evaluate(kp); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok(t == "7 Pol Martí · UE Sarrià\nEntrenament (06/10): 2 gols en 3 llançaments (67%), 1 assistència, balanç +2.", "el 7: %s" % (t.replace("\n", " / ") or "res"))
        ok(n == "HandPulse_2026-10-06_entrenament_7_Pol_Martí.csv" and [(x[4], x[5], x[7], x[21]) for x in f if len(x) > 21] == [("Equip B", "7", "Gol", "Llançament"), ("Equip B", "7", "Aturada", "Llançament"), ("Equip B", "9", "Gol", "Assistència"), ("Equip B", "7", "Gol", "Llançament")]
           and paper(f, "Llançament", "Gol") == int(k["Gols"]), "Excel: les seves 4 accions, dels dos costats de la pista (%s)" % [(x[4], x[7]) for x in f])
        await pg.evaluate(SEL, ["repjug", "12"]); await pg.wait_for_timeout(300); k = await pg.evaluate(kp); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("Entrenament (06/10): 1 aturada de 3 (33%), balanç en atac 0." in t and [(x[4], x[7], x[21]) for x in f if len(x) > 21] == [("Equip A", "Gol", "Porter"), ("Equip C", "Gol", "Porter"), ("Equip A", "Aturada", "Porter")] and k["Aturades"] == "1" and k["Gols rebuts"] == "2",
           "el porter 12: %s · %s" % (t.replace("\n", " / ") or "res", [(x[4], x[7]) for x in f]))
        await pg.evaluate(SEL, ["repjug", "7"]); await pg.wait_for_timeout(300); await pg.evaluate(TAP, "#rep [data-act='repex'][data-v='1']"); await pg.wait_for_timeout(300); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("Entrenament (06/10) · 2. Contraatac: 1 gol en 1 llançament (100%), 0 assistències, balanç +1." in t and n == "HandPulse_2026-10-06_entrenament_2_Contraatac_7_Pol_Martí.csv" and len(f) == 1, "amb un exercici triat, només el que hi ha fet (%s · %s)" % (t.replace("\n", " / ") or "res", n))
        await pg.evaluate(SEL, ["repjug", ""]); await pg.wait_for_timeout(300); n, h, f, _ = await excel(pg)
        ok(n == "HandPulse_2026-10-06_entrenament_2_Contraatac.csv" and len(f) == 2 and len(h) == 21, "i l'Excel de tothom, només aquell exercici (%s, %d accions)" % (n, len(f)))
        await informe(pg, "TRAIN", "7"); t = text(await envia(pg)); n, h, f, _ = await excel(pg)
        ok("Entrenaments (1): 2 gols en 3 llançaments (67%)" in t and n == "HandPulse_entrenaments_2026-27_7_Pol_Martí.csv" and len(f) == 4, "tots els entrenaments: %s · %s" % (t.replace("\n", " / ") or "res", n))
        # un partit que ha enviat un altre aparell (només lectura): no hi ha «Comparteix», i l'Excel també és només del jugador triat
        await informe(pg, "P01"); await envia(pg)
        fx = await pg.evaluate("async () => await window.__raw.files[0].text()")
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rclose']\").click()"); await pg.evaluate("(t) => window.__peli.openShared(JSON.parse(t))", fx); await pg.wait_for_timeout(600)
        await pg.evaluate(SEL, ["repjug", "7"]); await pg.wait_for_timeout(300); n, h, f, _ = await excel(pg)
        ok(await pg.evaluate("() => window.__peli.isView() && !document.querySelector(\"#rep [data-act='rshare']\")") and n == "HandPulse_2026-10-03_CH_Prova_7_Pol_Martí.csv" and len(f) == 9, "un partit compartit per un altre aparell: l'Excel, només del 7 (%d accions)" % len(f))
        await ctx.close()

        print("F) En un ordinador (sense «Comparteix» del sistema), la fitxa es copia; i en un altre idioma")
        ctx, pg = await obre(share=False, lang="es", viewport={"width": 1280, "height": 900}); await informe(pg, "P01", "1"); r = await envia(pg); n, h, f, _ = await excel(pg)
        ok(len(r["cb"]) == 1 and "Partido contra CH Prova (03/10): 1 parada de 2 (50%), balance en ataque 0." in r["cb"][0] and not r["dl"] and "Ficha copiada" in r["toast"], "copiada per enganxar-la: %s" % ((r["cb"] or ["res"])[0].replace("\n", " / ")))
        ok(h[21:] == ["Participación"] and [x[21] for x in f if len(x) > 21] == ["Portero"] * 3, "l'Excel, també en castellà (%s)" % h[21:])
        await ctx.close()

        print("G) La nota acabada d'escriure i «Comparteix», amb tocs de debò")
        for nom, opt in (("ordinador", {"viewport": {"width": 1280, "height": 900}}), ("mòbil", {"viewport": {"width": 390, "height": 844}, "has_touch": True, "is_mobile": True})):
            ctx, pg = await obre(**opt); await informe(pg, "P02", "7"); await pg.evaluate("() => { window.__sh = []; }")
            await pg.click("#fxnote"); await pg.keyboard.type("Millora el retorn"); await pg.wait_for_timeout(60)
            bt = pg.locator("#rep [data-act='rshare']").first; await bt.scroll_into_view_if_needed(); bx = await bt.bounding_box(); x, y = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
            await (pg.touchscreen.tap(x, y) if nom == "mòbil" else pg.mouse.click(x, y)); await pg.wait_for_timeout(900)
            sh = await pg.evaluate("() => window.__sh")
            ok(len(sh) == 1 and "Nota de l'entrenador: Millora el retorn" in (sh[0]["text"] or ""), "%s: al primer toc, amb la nota (%s)" % (nom, (sh[0]["text"] or "").replace("\n", " / ") if sh else "res"))
            await ctx.close()
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
