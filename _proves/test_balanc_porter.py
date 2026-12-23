# El balanç del porter només compta l'atac (decisió del 23/12/2026): suma gols, assistències i recuperacions; resta llançaments fallats, pèrdues,
# grogues, exclusions i vermelles. No hi compten les aturades, els gols rebuts, els 7 m i 2′ provocats ni els blocatges. La groga dels jugadors de camp
# continua sense comptar. Comprova que cada acció compta com toca i que surt el mateix número a tot arreu: la taula i les xifres clau dels porters, la
# fitxa, l'evolució, la comparació, la fitxa per enviar, el total de l'equip, les dues taules del rival, un entrenament i el PDF.
# Amb la versió 20261222 (2), que sumava les aturades i restava els gols rebuts, falla.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
SEL = "([i, v]) => { const s = document.getElementById(i); if (!s) return null; s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); return s.value; }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
TAB = "(t) => { const x = [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(e => e.getAttribute('data-v') === t); if (x) x.click(); return !!x; }"
ROSTER = [{"d": 12, "n": "Porter Dotze", "gk": True}, {"d": 79, "n": "Porter Setanta", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9)]
# les accions d'un porter i el que han de fer al seu balanç: (nom, equip que l'apunta, camps, efecte). «D» és el dorsal del porter
CASOS = [
    ("gol de camp a camp", {"d": "D", "a": "G", "ty": "CC", "g": 5}, 1), ("assistència (passada d'un contraatac que acaba en gol)", {"d": 3, "a": "G", "ty": "CD", "z": "6C", "g": 5, "s": "D"}, 1),
    ("passada que no acaba en gol", {"d": 3, "a": "A", "ty": "CD", "z": "6C", "g": 5, "s": "D"}, 0), ("llançament fora", {"d": "D", "a": "F", "ty": "CC", "fz": "R3"}, -1),
    ("llançament aturat", {"d": "D", "a": "A", "ty": "CC", "g": 5}, -1), ("llançament al pal", {"d": "D", "a": "P", "ty": "CC"}, -1), ("llançament blocat", {"d": "D", "a": "B", "z": "9C"}, -1),
    ("pèrdua (mal passe)", {"d": "D", "a": "PER", "k": "MP"}, -1), ("groga", {"d": "D", "a": "TG"}, -1), ("2 minuts", {"d": "D", "a": "2M", "od": 6}, -1), ("vermella", {"d": "D", "a": "TV"}, -1),
    ("recuperació (mal passe de l'altre equip)", {"X": 1, "d": 6, "a": "PER", "k": "MP", "od": "D"}, 1), ("7 m provocat", {"d": 3, "a": "G", "z": "7M", "g": 5, "pv": "D"}, 0),
    ("2′ provocat", {"X": 1, "d": 6, "a": "2M", "od": "D"}, 0), ("blocatge", {"X": 1, "d": 6, "a": "B", "z": "9C", "od": "D"}, 0)]
def acte(i, e, D, kw):
    k = {x: (D if v == "D" else v) for x, v in kw.items() if x != "X"}; e2 = {"N": "R", "R": "N"}[e] if kw.get("X") else e
    if kw.get("X") and e2 == "N": k["d"] = 9   # l'altra cara d'una acció del porter del rival: la fa un dels nostres
    if e2 == "R" and k.get("od") == 6: k["od"] = 9   # i qui li provoca els 2′, també
    a = {"i": i, "t": 20 * i, "p": 1, "e": e2, "k": None, "z": None, "g": None, "s": None, "gk": 12, "rgk": 16}; a.update(k)
    if a["s"] is not None or a["a"] in ("G", "A") and not a["z"]: a["z"] = a["z"] or "CC"
    return a
# partit 1: totes les accions, pel 12 nostre i pel 16 del rival, a més de les aturades i els gols rebuts; el 79 només para. El 5 (de camp) fa un gol i té una groga
acts, i = [], 0
def posa(e, D, kw):
    global i
    i += 1; acts.append(acte(i, e, D, kw))
for k in range(20): posa("R", None, {"d": 6, "a": "A" if k < 5 else "G", "z": "9C", "g": 5, "gk": 12})      # el 12: 5 aturades i 15 gols rebuts (i 2 i 3 més, de les accions del rival de sota)
for k in range(10): posa("R", None, {"d": 6, "a": "A" if k < 8 else "G", "z": "9C", "g": 5, "gk": 79})      # el 79: 8 aturades i 2 gols rebuts
for nom, kw, v in CASOS: posa("N", 12, kw)
for nom, kw, v in CASOS: posa("R", 16, dict(kw))
posa("N", None, {"d": 5, "a": "G", "z": "9C", "g": 5}); posa("N", None, {"d": 5, "a": "TG"}); posa("N", None, {"d": 44, "a": "G", "z": "9C", "g": 5})   # el 44 ja no és a la plantilla
def partit(mid, acts, **kw):
    M = {"id": mid, "uid": "u" + mid, "rival": "CH Prova", "date": "2026-11-29", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 12, "rgk": 16,
         "rivals": [{"d": 16, "n": "Porter Rival", "gk": True}, {"d": 6, "n": "Rival Sis"}, {"d": 3, "n": "Rival Tres"}], "acts": acts, "seq": len(acts), "squad": [12, 79, 3, 5, 7, 9], "upd": 1, "done": True, "fv": 2}
    M.update(kw); return M
# partits 2 a 16: una sola acció del 12 a cada un, per veure quant val a la seva fitxa
MS = [partit("P01", acts)] + [partit("P%02d" % (k + 2), [acte(1, "N", 12, kw), acte(2, "R", None, {"d": 6, "a": "G", "z": "9C", "g": 5})], date="2026-10-%02d" % (k + 1), rival="Rival %d" % (k + 1)) for k, (nom, kw, v) in enumerate(CASOS)]
# un entrenament: el 12 rep 2 gols, en para 1, dona una passada de gol i té una groga
TR = [{"d": 5, "a": "G", "e": "R"}, {"d": 7, "a": "G", "e": "R"}, {"d": 5, "a": "A", "e": "R"}, {"d": 3, "a": "G", "e": "N", "s": 12}, {"d": 12, "a": "TG", "e": "N"}]
E01 = partit("E01", [dict({"i": n + 1, "t": 30 * n, "p": 1, "k": None, "z": "9C" if x["a"] != "TG" else None, "g": 5 if x["a"] != "TG" else None, "s": None, "gk": 12, "rgk": 79, "ei": 0, "gi": 0}, **x) for n, x in enumerate(TR)], tr=1, rival="Equip B", gk=12, rgk=79,
             date="2026-10-20", ex="Partidet", exs=[{"n": "Partidet"}], exi=0, gmi=0, on=[0, 1], teams=[{"n": "Equip A", "ps": [12, 3, 9], "gk": 12, "c": 0}, {"n": "Equip B", "ps": [79, 5, 7], "gk": 79, "c": 1}],
             gms=[{"ex": 0, "a": 0, "b": 1}], rivals=[{"d": x["d"], "n": x["n"], "gk": x["gk"]} for x in ROSTER])
E02 = {k: v for k, v in E01.items() if k not in ("teams", "gms", "exs", "exi", "gmi", "on")}; E02.update({"id": "E02", "uid": "uE02", "date": "2026-10-21", "acts": [{k: v for k, v in a.items() if k not in ("ei", "gi")} for a in E01["acts"]]})
TOT = MS + [E01, E02]
SUMA = sum(v for _, _, v in CASOS)   # el que ha de sortir al P01, pel 12 i pel 16
def APP(lang="ca"):
    return {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 99, "diagQ": 0, "lang": lang,
            "index": {m["id"]: {"rival": m["rival"], "n": len(m["acts"]), "upd": 1, "sc": [sum(1 for a in m["acts"] if a["a"] == "G" and a["e"] == e) for e in "NR"], "date": m["date"], "done": True, "tr": m.get("tr", 0)} for m in TOT}}
def INI(lang="ca"):
    return ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP(lang))) + "); " +
            "".join("localStorage.setItem('peli-directe:m:" + m["id"] + "', " + json.dumps(json.dumps(m)) + "); " for m in TOT) + "}")
# les taules de l'informe: {títol|dorsal: {capçalera: valor}}
TAULES = """(arrel) => { const out = {}; document.querySelectorAll(arrel + ' .repcard').forEach(c => { const h = ((c.querySelector('h3') || {}).textContent || '').trim();
  c.querySelectorAll('table.rt').forEach(t => { const rs = [...t.querySelectorAll('tr')]; if (rs.length < 2) return; const hd = [...rs[0].children].map(x => x.textContent.trim());
    rs.slice(1).forEach(r => { const v = []; [...r.children].forEach(x => { for (let k = 0; k < x.colSpan; k++) v.push(k ? '' : x.textContent.trim()); }); const o = {}; hd.forEach((n, j) => { o[n] = v[j]; }); out[h + '|' + (/^[0-9]+$/.test(v[0]) ? v[0] : (v[0] || v[1]))] = o; }); }); }); return out; }"""
KPIS = "() => Object.fromEntries([...document.querySelectorAll('#rep .kpis .kpi')].map(k => [k.querySelector('span').textContent.trim(), k.querySelector('b').textContent.trim()]))"
FITXA = "() => { const c = document.querySelector('#rep .repcard.fxw'); return Object.fromEntries([...c.querySelectorAll('.pkpis > div')].map(d => [d.querySelector('span').textContent.trim(), d.querySelector('b').textContent.trim()])); }"
sg = lambda n: ("+" if n > 0 else "") + str(n)

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        async def obre(lang="ca"):
            ctx = await b.new_context(viewport={"width": 1366, "height": 900}); await ctx.add_init_script(INI(lang)); await ctx.route("https://**/*", lambda r: r.abort()); pg = await ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)[:150])); await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE); return ctx, pg
        async def informe(pg, sel, pj="", tab=None):
            await pg.evaluate("(s) => { window.__peli.rep.sel = s; window.__peli.openReport(); }", sel); await pg.wait_for_timeout(400); await pg.evaluate(SEL, ["repjug", pj]); await pg.wait_for_timeout(250)
            if tab: await pg.evaluate(TAB, tab); await pg.wait_for_timeout(250)
        ctx, pg = await obre()

        print("A) Cada acció, sola en un partit (que també té un gol rebut)")
        for k, (nom, kw, v) in enumerate(CASOS):
            await informe(pg, "P%02d" % (k + 2), "12"); fx = await pg.evaluate(FITXA)
            ok(fx.get("Balanç") == sg(v), "%s: %s (surt %s)" % (nom, sg(v), fx.get("Balanç")))

        print("B) El mateix número a tot arreu")
        await informe(pg, "P01", "", "porters"); t = await pg.evaluate(TAULES, "#rep"); k = await pg.evaluate(KPIS)
        P = lambda d, h="Porters": t.get(h + "|" + d, {})
        ok([P("12").get(x) for x in ("Aturades", "Gols reb.", "Grogues", "Balanç")] == ["7", "18", "1", sg(SUMA)], "taula dels porters: el 12, 7 aturades i 18 gols rebuts, balanç %s (%s)" % (sg(SUMA), P("12").get("Balanç")))
        ok([P("79").get(x) for x in ("Aturades", "Gols reb.", "Balanç")] == ["8", "2", "0"], "el 79, que només para (8 aturades i 2 gols rebuts), 0 (%s)" % P("79").get("Balanç"))
        ok(P("0").get("Balanç") == "" and t.get("Porters|Total", {}).get("Balanç") == sg(SUMA), "la porteria buida, sense balanç; el total, %s (%s)" % (sg(SUMA), t.get("Porters|Total", {}).get("Balanç")))
        ok(k.get("balanç en atac") == sg(SUMA) and k.get("aturades / a porteria") == "15/35" and k.get("gols rebuts") == "20", "xifres clau de tots els porters: «balanç en atac» %s, amb 15 aturades de 35 a part (%s)" % (k.get("balanç en atac"), k))
        await pg.evaluate("() => { const x = [...document.querySelectorAll(\"#rep [data-act='repgk']\")].find(e => e.getAttribute('data-v') === '79'); if (x) x.click(); }"); await pg.wait_for_timeout(250); k = await pg.evaluate(KPIS)
        ok(k.get("balanç en atac") == "0" and k.get("aturades") == "80%", "xifres clau del 79: 80 %% d'aturades i balanç 0 (%s)" % k.get("balanç en atac"))
        nota = await pg.evaluate("() => [...document.querySelectorAll('#rep .gkcmp .note')].map(x => x.textContent).join(' ')")
        ok("només compta l'atac" in nota and "grogues" in nota and "no hi entren" in nota and "suma les aturades" not in nota, "la nota de sota la taula ho explica")
        R = t.get("Porters del rival|16", {}); ok(R.get("Balanç en atac") == sg(SUMA), "el porter del rival, igual: %s (%s)" % (sg(SUMA), R.get("Balanç en atac")))
        await pg.evaluate(TAB, "rival"); await pg.wait_for_timeout(250); t2 = await pg.evaluate(TAULES, "#rep"); J = lambda d: t2.get("Jugadors del rival|" + d, {})
        num = lambda x: int((x or "99999").replace("+", ""))
        ok(J("16").get("Balanç") == sg(SUMA), "a la taula dels jugadors del rival, el mateix (%s)" % J("16").get("Balanç"))
        fil = [d.split("|")[1] for d in t2 if d.startswith("Jugadors del rival|") and "Total" not in d]
        ok(num(J("Total rival").get("Balanç")) == sum(num(J(d).get("Balanç")) for d in fil), "el total del rival és la suma de les files (%s)" % J("Total rival").get("Balanç"))
        await pg.evaluate(TAB, "jugadors"); await pg.wait_for_timeout(250); t3 = await pg.evaluate(TAULES, "#rep"); N = lambda d: t3.get("Jugadors|" + d, {}); fil = [d.split("|")[1] for d in t3 if d.startswith("Jugadors|") and "Total" not in d]
        ok(N("5").get("Grogues") == "1" and N("5").get("Balanç") == "+1", "jugador de camp amb un gol i una groga: +1, la seva groga no compta (%s)" % N("5").get("Balanç"))
        ok("12" not in fil and "44" not in fil and num(N("Total equip").get("Balanç")) == sum(num(N(d).get("Balanç")) for d in fil) + SUMA + 1, "el total de l'equip és la suma de les files, dels porters i del gol d'un que ja no és a la plantilla (%s)" % N("Total equip").get("Balanç"))
        await informe(pg, "P01", "12"); fx = await pg.evaluate(FITXA); evo = await pg.evaluate("() => { const t = [...document.querySelectorAll('#rep table.rt')].find(x => /Data/.test(x.rows[0].textContent)); return t ? [...t.rows].slice(1).map(r => r.cells[7].textContent.trim()) : []; }")
        ok(fx.get("Balanç") == sg(SUMA) and sorted(int(x.replace("+", "")) for x in evo) == sorted([v for _, _, v in CASOS] + [SUMA]), "a la fitxa, %s, i a l'evolució, el de cada partit (%s)" % (fx.get("Balanç"), evo))
        gn = await pg.evaluate("() => ([...document.querySelectorAll('#rep .repcard')].find(c => /^Com a porter/.test(((c.querySelector('h3') || {}).textContent || ''))) || {}).textContent || ''")
        ok("Aturades" in gn and "només compta l'atac" in gn, "«Com a porter» porta les aturades i l'explicació")
        await pg.evaluate("() => { window.__sh = []; Object.defineProperty(navigator, 'share', { configurable: true, value: (d) => { window.__sh.push(d.text); return Promise.resolve(); } }); document.querySelector(\"#rep [data-act='rshare']\").click(); }"); await pg.wait_for_timeout(300)
        sh = (await pg.evaluate("() => window.__sh"))[0].split("\n")
        ok(len(sh) == 3 and "7 aturades de 25 (28%)" in sh[1] and sh[1].endswith("balanç en atac %s." % sg(SUMA)) and sh[2].endswith("balanç en atac %s." % sg(2 * SUMA)), "«Comparteix»: %s" % " / ".join(sh))
        await informe(pg, "TEMP", "", "porters"); t = await pg.evaluate(TAULES, "#rep")
        ok(P("12").get("Balanç") == sg(2 * SUMA), "a la temporada, la suma dels 16 partits: %s (%s)" % (sg(2 * SUMA), P("12").get("Balanç")))
        await informe(pg, "TEMP", "12"); await pg.evaluate(SEL, ["pcmpsel", "79"]); await pg.wait_for_timeout(300)
        cm = await pg.evaluate("() => { const r = [...document.querySelectorAll('#rep tr')].find(x => x.cells.length === 4 && x.cells[0].textContent.trim() === 'Balanç'); return r ? [r.cells[1].textContent.trim(), r.cells[2].textContent.trim()] : []; }")
        ok(cm == [sg(2 * SUMA), "0"], "a la comparació amb l'altre porter, el mateix (%s)" % cm)

        print("C) Un entrenament i el PDF")
        await informe(pg, "E01", "", "porters"); t = await pg.evaluate(TAULES, "#rep"); await informe(pg, "E01", "12"); fx = await pg.evaluate(FITXA)
        ok(P("12").get("Aturades") == "1" and P("12").get("Gols reb.") == "2" and P("12").get("Balanç") == "0" and fx.get("Balanç") == "0", "entrenament: 1 aturada, 2 gols rebuts, una passada de gol (+1) i una groga (−1): 0 a la taula i a la fitxa (%s i %s)" % (P("12").get("Balanç"), fx.get("Balanç")))
        await informe(pg, "E02", "", "porters"); t = await pg.evaluate(TAULES, "#rep"); await informe(pg, "E02", "12"); fx = await pg.evaluate(FITXA)
        ok(P("12 Porter Dotze").get("Balanç") == "0" and P("79 Porter Setanta").get("Balanç") == "0" and fx.get("Balanç") == "0", "un entrenament antic, sense equips: el mateix (%s, %s i %s)" % (P("12 Porter Dotze").get("Balanç"), P("79 Porter Setanta").get("Balanç"), fx.get("Balanç")))
        await informe(pg, "P01"); await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(1500); t = await pg.evaluate(TAULES, "#print")
        pd = {k: v.get("Balanç", v.get("Balanç en atac")) for k, v in t.items() if k in ("Porters|12", "Porters|79", "Porters del rival|16")}
        ok(pd == {"Porters|12": sg(SUMA), "Porters|79": "0", "Porters del rival|16": sg(SUMA)}, "al PDF, el mateix (%s)" % pd)
        await ctx.close()

        print("D) El glossari i un altre idioma")
        ctx, pg = await obre("es"); await informe(pg, "P01", "", "porters"); k = await pg.evaluate(KPIS); nota = await pg.evaluate("() => [...document.querySelectorAll('#rep .gkcmp .note')].map(x => x.textContent).join(' ')")
        ok(k.get("balance en ataque") == sg(SUMA) and "solo cuenta el ataque" in nota, "en castellà: «balance en ataque» %s i la nota traduïda" % k.get("balance en ataque"))
        gl = await pg.evaluate("() => { const x = document.querySelector(\"#rep [data-act='gloss']\"); if (x) x.click(); return new Promise(r => setTimeout(() => r(document.getElementById('ov').textContent), 300)); }")
        ok("Del portero solo cuenta el ataque" in gl and "cada parada le suma" not in gl, "el glossari ho explica")
        await ctx.close()
        ok(not errs, "cap error (%s)" % (errs[:2] or "cap"))
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
