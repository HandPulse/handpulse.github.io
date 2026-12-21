# La probabilitat de guanyar, en context (auditoria P2·16D):
# 1) al resum ràpid surt sota els quatre factors (primer el que ha passat), també al text de WhatsApp;
# 2) l'interruptor «Probabilitat de guanyar» del menú del partit l'amaga i la torna a mostrar, i es recorda;
# 3) no surt a la pròrroga (abans deia «empat 100 %») ni sense rellotge;
# 4) a l'informe d'un partit amb pròrroga, la corba i els moments clau són del temps reglamentari, i ho diu;
# 5) a l'informe de la temporada, «Encert de la probabilitat de guanyar» amb 10 partits acabats o més, comparat amb un càlcul
#    independent (el mateix model, fet aquí), també al PDF; amb 9, no surt; amagada, no surt res de la probabilitat.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, math, datetime
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
ROSTER = [{"d": 1, "n": "Porter", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (2, 3, 4, 5, 6, 7, 8, 9)]
D, T = 1800, 3600
TODAY = datetime.date.today()
S0 = datetime.date(TODAY.year if TODAY.month >= 8 else TODAY.year - 1, 8, 1)   # inici de temporada, com a l'app
def day(k): return (S0 + datetime.timedelta(days=k)).isoformat()

def gen(h1, h2, ot=(), clock=True):
    """accions: gols (G) i llançaments fora (F) repartits per cada part; h1/h2 = (gols nostres, gols seus); ot = [(t, e)] a la pròrroga"""
    acts = []
    for p, (n, r), t0 in ((1, h1, 0), (2, h2, D)):
        seq = ["N"] * n + ["R"] * r
        seq = [x for pair in zip(seq[0::2], seq[1::2]) for x in pair] + (seq[-1:] if len(seq) % 2 else [])   # barrejats
        k = len(seq) + 4
        for j, e in enumerate(seq + ["N", "R", "N", "R"]):
            t = t0 + 60 + int((D - 120) * j / k) if clock else 0
            acts.append({"t": t, "p": p, "e": e, "a": "G" if j < len(seq) else "F"})
    for t, e in ot: acts.append({"t": t, "p": 3 if t < T + 300 else 4, "e": e, "a": "G"})
    acts.sort(key=lambda a: (a["t"], a["p"]))
    out = []
    for i, a in enumerate(acts):
        out.append({"i": i + 1, "t": a["t"], "p": a["p"], "e": a["e"], "d": 2 + i % 7 if a["e"] == "N" else 4, "a": a["a"], "k": None, "z": "9C",
                    "g": None, "s": None, "gk": 1, "rgk": 16})
    return out
def match(mid, date, acts, part=2, acc=T, done=True, tr=0):
    return {"id": mid, "rival": "CH Prova " + mid, "date": date, "durada": 30, "otmin": 5, "part": part, "clock": {"acc": acc, "start": None}, "gk": 1, "rgk": 16,
            "rivals": [], "acts": acts, "seq": len(acts), "squad": [1, 2, 3, 4, 5, 6, 7, 8, 9], "comp": "Lliga", "jor": "", "lloc": "", "upd": 1, "det": "com",
            "tr": tr, "done": done}
def init_js(ms, current, extra=None):
    idx = {mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 1, "date": mm["date"], "comp": "Lliga", "jor": "", "lloc": "", "done": mm["done"], "tr": mm["tr"]} for mm in ms}
    app = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": current, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": idx, "guideV": 1, "lang": "ca", "diagQ": 0}
    app.update(extra or {})
    return ("window.__hpTest = true; window.print = () => {}; window.open = (u) => { window.__wa = decodeURIComponent(String(u)); return null; }; " +
            "if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(app)) + "); " +
            "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in ms) + "}")

# ---- els partits de la temporada: 12 de normals (al descans, molt per davant, empatats o molt per darrere), un amb pròrroga
# (empat al temps reglamentari, guanyat a la pròrroga), un d'acabat sense rellotge i un entrenament (no compten)
PLA = [((12, 4), (6, 7)), ((11, 3), (5, 6)), ((10, 4), (3, 12)), ((12, 5), (6, 6)), ((7, 7), (8, 5)), ((8, 8), (5, 7)), ((6, 6), (6, 6)),
       ((7, 7), (6, 4)), ((3, 11), (6, 5)), ((4, 12), (12, 3)), ((5, 12), (6, 6)), ((4, 10), (5, 5))]
SEASON = [match("P%02d" % (k + 1), day(k + 1), gen(h1, h2)) for k, (h1, h2) in enumerate(PLA)]
SEASON.append(match("P13", day(13), gen((7, 7), (5, 5), clock=False)))                                   # sense rellotge
SEASON.append(match("P14", day(14), gen((5, 5), (5, 5), ot=[(T + 60, "N"), (T + 200, "R"), (T + 360, "N")]), part=4, acc=T + 600))   # pròrroga
SEASON.append(match("T01", day(15), gen((5, 4), (5, 4)), tr=1))                                            # entrenament

# ---- el model, fet aquí pel seu compte (Poisson, el ritme de gols dels partits anteriors de la temporada fins a aquell dia)
def poisP(l, K):
    q = [math.exp(-l)]
    for k in range(1, K + 1): q.append(q[-1] * l / k)
    return q
def winp(diff, eN, eR):
    K = math.ceil(max(eN, eR) * 2 + 15); pn, pr = poisP(eN, K), poisP(eR, K); w = 0
    for x in range(K + 1):
        for y in range(K + 1):
            if diff + x - y > 0: w += pn[x] * pr[y]
    return w
rd = lambda x: math.floor(x + 0.5)
def goals(mm, f): return sum(1 for a in mm["acts"] if a["a"] == "G" and f(a))
def expected(ms):
    fin = [mm for mm in ms if not mm["tr"]]
    rows = []
    for mm in fin:
        if not any(a["t"] >= D + 60 for a in mm["acts"]): continue
        prev = [x for x in fin if x["id"] != mm["id"] and x["date"] <= mm["date"]]
        nM = len(prev); gN = sum(goals(x, lambda a: a["e"] == "N") for x in prev); gR = sum(goals(x, lambda a: a["e"] == "R") for x in prev)
        rN = max(0.15, gN / (nM * 60)) if nM >= 2 else 0.45; rR = max(0.15, gR / (nM * 60)) if nM >= 2 else 0.45
        gn = goals(mm, lambda a: a["e"] == "N" and a["p"] == 1); gr = goals(mm, lambda a: a["e"] == "R" and a["p"] == 1)
        w = winp(gn - gr, (gn + rN * 20) / (30 + 20) * 30, (gr + rR * 20) / (30 + 20) * 30)
        won = goals(mm, lambda a: a["e"] == "N" and a["p"] <= 2) > goals(mm, lambda a: a["e"] == "R" and a["p"] <= 2)
        rows.append((w, won))
    out = []
    for lo, hi, lbl in ((60, 101, "60% o més"), (40, 60, "Del 40 al 59%"), (0, 40, "Menys del 40%")):
        X = [r for r in rows if lo <= rd(100 * r[0]) < hi]; won = sum(1 for r in X if r[1])
        out.append("%s | %d | %s | %s" % (lbl, len(X), ("%d%%" % rd(100 * sum(r[0] for r in X) / len(X))) if X else "–", ("%d (%d%%)" % (won, rd(100 * won / len(X)))) if X else "–"))
    return len(rows), out
NCAL, ESP = expected(SEASON)
NCAL9, _ = expected(SEASON[:9] + SEASON[12:13] + SEASON[14:])

CLICK = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
POS = """() => { const b = document.querySelector('#ov .brief'); if (!b) return null; const w = b.querySelector('p.bwp'), f = b.querySelector('.bff'), d = b.querySelector('details.bmore');
  return { hi: !!w, despres: !!(w && f && (f.compareDocumentPosition(w) & Node.DOCUMENT_POSITION_FOLLOWING)), abans: !!(w && d && (w.compareDocumentPosition(d) & Node.DOCUMENT_POSITION_FOLLOWING)),
    text: w ? w.textContent : '' }; }"""
BRIEF = """async () => { const vis = (s) => [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; });
  const c = document.querySelector("#ov [data-act='close']"); if (c && !document.getElementById('ov').hidden) c.click(); await new Promise(r => setTimeout(r, 150));
  let b = vis("[data-act='brief']"); if (!b) { const mn = vis("[data-act='menu']"); if (mn) mn.click(); await new Promise(r => setTimeout(r, 250)); b = vis("[data-act='brief']"); }
  if (b) b.click(); await new Promise(r => setTimeout(r, 350)); return !!document.querySelector('#ov .brief'); }"""
TOGGLE = """async () => { const vis = (s) => [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; });
  const c = document.querySelector("#ov [data-act='close']"); if (c && !document.getElementById('ov').hidden) c.click(); await new Promise(r => setTimeout(r, 150));
  let t = vis("[data-act='wptoggle']"); if (!t) { const mn = vis("[data-act='menu']"); if (mn) mn.click(); await new Promise(r => setTimeout(r, 250)); t = vis("[data-act='wptoggle']"); }
  if (!t) return null; const abans = (t.querySelector('.note') || {}).textContent; t.click(); await new Promise(r => setTimeout(r, 300));
  const t2 = document.querySelector("[data-act='wptoggle']"); return { abans: abans, despres: t2 ? (t2.querySelector('.note') || {}).textContent : null, off: !!window.__peli.app.wpOff }; }"""
REPORT = """async (sel) => { document.querySelector("#home [data-act='seasonrep']").click(); await new Promise(r => setTimeout(r, 400));
  const s = [...document.querySelectorAll('#rep select')].find(x => [...x.options].some(o => o.value === sel)); if (!s) return false;
  s.value = sel; s.dispatchEvent(new Event('change', { bubbles: true })); await new Promise(r => setTimeout(r, 500));
  const tb = [...document.querySelectorAll("#rep [data-act='rtab']")].find(x => x.getAttribute('data-v') === 'parcials'); if (!tb) return false; tb.click(); await new Promise(r => setTimeout(r, 500)); return true; }"""
CAL = """() => { const c = document.querySelector('#rep .wpcal'); if (!c) return null;
  return { rows: [...c.querySelectorAll('tr')].slice(1).map(tr => [...tr.children].map(td => td.textContent.trim()).join(' | ')), note: (c.querySelector('p.note') || {}).textContent || '',
    surt: Math.max(document.querySelector('#rep .repbody').scrollWidth - document.querySelector('#rep .repbody').clientWidth, 0) }; }"""
PRINT = """async () => { const b = document.querySelector("#rep [data-act='rprint'], [data-act='rprint']"); if (b) b.click(); await new Promise(r => setTimeout(r, 900));
  return [...document.querySelectorAll('#print section.pp')].map(x => [((x.querySelector('.ptitle') || {}).textContent || '').split(':')[0], !!x.querySelector('.plogo'),
    !!x.querySelector('.wpcard'), !!x.querySelector('.rhcard'), !!x.querySelector('.wpcal')]); }"""

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(dev, ms, current, extra=None):
            ctx = await b.new_context(**dev); await ctx.add_init_script(init_js(ms, current, extra)); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
            return ctx, pg, errs
        # ---------------------------------------------------------------- en directe, minut 20: posició, WhatsApp i interruptor
        LIVE = match("P30", TODAY.isoformat(), [a for a in gen((9, 8), (0, 0)) if a["t"] <= 1200], part=1, acc=1200, done=False)
        for nom, dev in (("iPhone", {"viewport": {"width": 390, "height": 664}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}),
                         ("Ordinador", {"viewport": {"width": 1280, "height": 800}})):
            print(nom + " · en directe:")
            ctx, pg, errs = await obre(dev, [LIVE], "P30")
            await pg.evaluate(CLICK, "[data-act='tm'][data-v='N']"); await pg.wait_for_timeout(500)
            v = await pg.evaluate(POS)
            ok(v and v["hi"] and v["despres"] and v["abans"], "la probabilitat surt sota els quatre factors i abans de les possessions (%s)" % v)
            await pg.evaluate(CLICK, "#ov [data-act='briefwa']"); await pg.wait_for_timeout(200)
            wa = await pg.evaluate("() => window.__wa || ''")
            i4, ip = wa.find("Els quatre factors"), wa.find("Probabilitat de guanyar ara")
            ok(0 <= i4 < ip, "al WhatsApp, també després dels quatre factors (%d, %d)" % (i4, ip))
            t = await pg.evaluate(TOGGLE)
            ok(t and t["off"] and t["abans"] == "visible al resum ràpid i a l'informe" and t["despres"] == "amagada", "l'interruptor del menú l'amaga: %s" % t)
            ok(await pg.evaluate(BRIEF), "el resum ràpid s'obre des del menú")
            v = await pg.evaluate(POS)
            ok(v and not v["hi"], "amagada, el resum no la porta")
            await pg.evaluate(CLICK, "#ov [data-act='briefwa']"); await pg.wait_for_timeout(200)
            ok("Probabilitat de guanyar" not in await pg.evaluate("() => window.__wa || ''"), "ni el text de WhatsApp")
            await pg.reload(); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE)
            ok(await pg.evaluate("() => !!window.__peli.app.wpOff"), "es recorda en tornar a obrir l'app")
            t = await pg.evaluate(TOGGLE)
            ok(t and not t["off"] and t["despres"] == "visible al resum ràpid i a l'informe", "es torna a mostrar: %s" % t)
            await pg.evaluate(BRIEF); v = await pg.evaluate(POS)
            ok(v and v["hi"] and "%" in v["text"], "i el resum la torna a portar («%s»)" % (v or {}).get("text"))
            print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
            await ctx.close()
        DESK = {"viewport": {"width": 1280, "height": 800}}
        # ---------------------------------------------------------------- a la pròrroga i sense rellotge, no surt
        print("Pròrroga i sense rellotge:")
        OT = match("P31", TODAY.isoformat(), gen((5, 5), (5, 5), ot=[(T + 60, "N")]), part=3, acc=T + 120, done=False)
        ctx, pg, errs = await obre(DESK, [OT], "P31")
        await pg.evaluate(BRIEF); v = await pg.evaluate(POS)
        ok(v is not None and not v["hi"], "a la pròrroga, el resum no porta la probabilitat (abans: «empat 100 %%»): %s" % v)
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await ctx.close()
        NOCLK = match("P32", TODAY.isoformat(), [dict(a, t=0) for a in gen((3, 2), (0, 0)) if a["p"] == 1][:6], part=1, acc=0, done=False)
        ctx, pg, errs = await obre(DESK, [NOCLK], "P32")
        await pg.evaluate(BRIEF); v = await pg.evaluate(POS)
        ok(v is not None and not v["hi"], "sense rellotge (tot al minut 0), tampoc: %s" % v)
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await ctx.close()
        # ---------------------------------------------------------------- informe del partit amb pròrroga i informe de la temporada
        print("Informes:")
        ctx, pg, errs = await obre(DESK, SEASON, None)
        ok(await pg.evaluate(REPORT, "P14"), "informe del P14 (pròrroga), pestanya «Parcials»")
        r = await pg.evaluate("""() => { const c = document.querySelector('#rep .wpcard'); if (!c) return null;
          const pts = c.querySelector('polyline').getAttribute('points').trim().split(' ').map(q => q.split(',').map(Number));
          return { nota: [...c.querySelectorAll('p.note')].map(x => x.textContent).join(' / '), cx: Math.max(...[...c.querySelectorAll('circle')].map(x => +x.getAttribute('cx'))),
            ultim: pts[pts.length - 1], mins: [...c.querySelectorAll('ul.wpk li b')].map(x => parseInt(x.textContent)) }; }""")
        ok(r and "La pròrroga no entra en aquest càlcul" in r["nota"] and "Ara" not in r["nota"], "diu que la pròrroga no hi entra, sense «Ara» (%s)" % (r or {}).get("nota"))
        ok(r and r["cx"] <= 600.5 and abs(r["ultim"][0] - 600) < 0.6 and abs(r["ultim"][1] - 144) < 1, "la corba acaba al minut 60 en 0 %% (empat al temps reglamentari): últim punt %s, punt més a la dreta %s" % ((r or {}).get("ultim"), (r or {}).get("cx")))
        ok(r and r["mins"] and max(r["mins"]) <= 60, "moments clau només del temps reglamentari: %s" % (r or {}).get("mins"))
        ok(await pg.evaluate(REPORT, "TEMP"), "informe de la temporada, pestanya «Parcials»")
        c = await pg.evaluate(CAL)
        ok(NCAL == 13 and all(" | 0 | " not in x for x in ESP), "(la prova: %d partits comptats, les tres franges amb partits: %s)" % (NCAL, ESP))
        ok(c and c["rows"] == ESP, "encert per franges igual que el càlcul independent: %s" % (c or {}).get("rows"))
        ok(c and "Partits comptats: %d (acabats i amb el rellotge en marxa)" % NCAL in c["note"] and c["surt"] == 0, "diu quants partits compta (%s) i no surt de la pantalla" % (c or {}).get("note", "")[:60])
        pdf = await pg.evaluate(PRINT)
        ok(["Encert de la probabilitat de guanyar", True, False, False, True] in pdf, "al PDF de la temporada, una pàgina pròpia amb logo: %s" % [x for x in pdf if x[4]])
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await ctx.close()
        # amb 9 partits comptats, no surt
        ctx, pg, errs = await obre(DESK, SEASON[:9] + SEASON[12:13] + SEASON[14:], None)
        await pg.evaluate(REPORT, "TEMP"); c = await pg.evaluate(CAL)
        ok(NCAL9 == 9 and c is None, "amb %d partits comptats, l'encert no surt" % NCAL9)
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await ctx.close()
        # amagada: res de la probabilitat a l'informe ni al PDF (el ritme del partit sí)
        ctx, pg, errs = await obre(DESK, SEASON, None, {"wpOff": True})
        await pg.evaluate(REPORT, "TEMP")
        ok(await pg.evaluate(CAL) is None, "amagada, l'encert de la temporada no surt")
        await pg.evaluate("() => { const c = document.querySelector(\"#rep [data-act='rclose'], #rep [data-act='close']\"); if (c) c.click(); }"); await pg.wait_for_timeout(300)
        await pg.evaluate(REPORT, "P01")
        ok(await pg.evaluate("() => !document.querySelector('#rep .wpcard') && !!document.querySelector('#rep .rhcard')"), "a l'informe del partit, ni la corba (el ritme, sí)")
        pdf = await pg.evaluate(PRINT)
        tt = [x[0] for x in pdf]
        ok("Ritme del partit" in tt and not any("Probabilitat" in x for x in tt) and not any(x[2] for x in pdf), "al PDF, la pàgina es diu «Ritme del partit»: %s" % tt)
        print("   errors: %s" % (errs or "cap")); mal += 1 if errs else 0
        await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
