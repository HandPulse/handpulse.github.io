# Pas 6 de l'auditoria conjunta (17/12/2026): la pantalla del partit als mòbils i les tauletes de l'equip.
#  A) Barra de baix: al mòbil (fins a 620 px), «Desfés», «Corregeix», «★» i «Més», sencers i dins la pantalla; «Més» obre «Totes les
#     accions», «Per jugador» i «Informe» (3·U1: a 360 i 384 px «Informe» quedava tallat). A la tauleta, com abans.
#  B) Botons secundaris de 44 px o més (3·U3, 2·F13), i l'ajust del rellotge de la tauleta dins del menú del rellotge.
#  C) Jugador exclòs: el nom es llegeix (contrast de 4,5 o més, en clar, fosc i alt contrast) i el comptador no tapa el dorsal (3·U5).
#  D) El rellotge, la part i el marcador diuen el que s'hi veu (control per veu, 3·U5).
#  E) Els noms dels porters no es tallen i les pestanyes de l'informe avisen que n'hi ha més (3·U6).
# Amb la versió 20261216 (4) aquesta prova falla.
import asyncio, json, os, sys, datetime
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL") or (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8772/index.html")
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())

AVUI = datetime.date.today().isoformat()
ROSTER = [{"d": d, "n": "Jugador Nom%d Cognom" % d, "gk": d in (1, 12)} for d in range(1, 17)]
def A(i, e, d, a, t=None):
    return {"i": i, "t": t if t is not None else 30 * i + 0.5, "p": 1, "e": e, "d": d, "a": a, "z": "9C" if a in ("G", "A", "F") else None, "k": None, "g": 5 if a in ("G", "A") else None,
            "s": None, "gk": 1, "rgk": None, "x": 0, "w": 1797000000000 + 1000 * i}
# el 5 i el 16 són fora (2 minuts) quan el rellotge marca 10:00; el 16 té un gol
ACTS = [A(1, "N", 7, "G"), A(2, "R", 4, "G"), A(3, "N", 9, "A"), A(4, "N", 10, "G"), A(5, "N", 5, "2M", 590), A(6, "N", 16, "G"), A(7, "N", 16, "2M", 596)]
M = {"id": "P01", "uid": "uP01", "rival": "CH Rival", "date": AVUI, "durada": 30, "part": 1, "clock": {"acc": 600, "start": None}, "gk": 1, "rgk": 4,
     "rivals": [[4, "Pere Rival Llarg Cognom"]], "acts": ACTS, "seq": len(ACTS), "squad": [r["d"] for r in ROSTER], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 5, "fv": 2}
APP = {"v": 1, "fv": 2, "fvM": 2, "team": "UE Sarrià", "durada": 30, "current": "P01", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1,
       "index": {"P01": {"rival": "CH Rival", "n": len(ACTS), "upd": 5, "date": AVUI, "comp": "Lliga", "jor": "", "lloc": "Casa", "tr": 0, "sc": [3, 1], "done": False}}}
INIT = ("window.__hpTest = true; window.print = () => {}; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
        json.dumps(json.dumps(APP)) + "); localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(M)) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
ACT = "(a) => { const b = document.createElement('button'); b.dataset.act = a; document.body.appendChild(b); b.click(); b.remove(); }"
def mob(w, h, dpr=2): return {"viewport": {"width": w, "height": h}, "device_scale_factor": dpr, "is_mobile": True, "has_touch": True}
APARELLS = [("Galaxy S23", mob(360, 700, 3), True), ("Galaxy A17", mob(384, 760, 2.8), True), ("iPhone", mob(390, 664, 3), True), ("Pixel 8 Pro", mob(448, 910, 3), True),
            ("Tab S6 Lite vertical", mob(800, 1260, 1.5), False), ("iPad horitzontal", mob(1024, 695, 2), False), ("Tab S6 Lite horitzontal", mob(1334, 740, 1.5), False)]
# botons visibles de la pantalla del partit (fora de les finestres)
VIS = """(sel) => [...document.querySelectorAll(sel)].filter(x => { const r = x.getBoundingClientRect(); return r.width && r.height && getComputedStyle(x).visibility !== 'hidden' && !x.closest('#ov'); })
  .map(x => { const r = x.getBoundingClientRect(); return { a: x.dataset.act || '', t: (x.textContent || '').trim().slice(0, 18), l: r.left, r: r.right, top: r.top, b: r.bottom, w: r.width, h: r.height }; })"""
SEC = "#board .homeb, #board .match, #board .lvl, #board .part, #board #clock, #board .score, #board .endpart, #board .tools button, .step .tmb, .step .stfb, .gkbar .gkwho, .gkbar .chg, #foot button"
# contrast del nom d'un jugador exclòs amb el fons de la seva casella (amb l'opacitat que hi hagi pel mig)
CONTRAST = """() => { const pl = document.querySelector('#qui .pl.susp'), nm = pl && pl.querySelector('.nm'); if (!nm) return null;
  const rgb = s => { const m = s.match(/[\\d.]+/g).map(Number); return { r: m[0], g: m[1], b: m[2], a: m.length > 3 ? m[3] : 1 }; };
  let bgEl = pl, bg = rgb(getComputedStyle(pl).backgroundColor); while (bg.a === 0 && bgEl.parentElement) { bgEl = bgEl.parentElement; bg = rgb(getComputedStyle(bgEl).backgroundColor); }
  let op = 1; for (let x = nm; x && x !== pl.parentElement; x = x.parentElement) op *= parseFloat(getComputedStyle(x).opacity);
  const c = rgb(getComputedStyle(nm).color), al = c.a * op, mix = k => c[k] * al + bg[k] * (1 - al);
  const L = (r, g, b) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const a = L(mix('r'), mix('g'), mix('b')), b = L(bg.r, bg.g, bg.b); return Math.round(100 * (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)) / 100; }"""
SOBRE = """() => { const R = e => e ? e.getBoundingClientRect() : null, X = (b, n) => !!(b && n && !(b.right <= n.left || b.left >= n.right || b.bottom <= n.top || b.top >= n.bottom));
  return [...document.querySelectorAll('#qui .pl.susp')].map(s => { const n = R(s.querySelector('.n b') || s.querySelector('.n'));
    return { d: s.dataset.v, live: X(R(s.querySelector('.sanc .x.live')), n), cnt: X(R(s.querySelector('.cnt')), n) }; }); }"""
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def obre(dev):
            ctx = await b.new_context(**dev); await ctx.add_init_script(INIT); await ctx.route("https://**/*", lambda r: r.abort())
            pg = await ctx.new_page(); pg._errs = []; pg.on("pageerror", lambda e: pg._errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
            await pg.evaluate(ACT, "gomatch"); await pg.wait_for_timeout(500); await pg.evaluate(CLOSE)
            return ctx, pg
        for nom, dev, mobil in APARELLS:
            W = dev["viewport"]["width"]
            print("%s (%d×%d):" % (nom, W, dev["viewport"]["height"]))
            ctx, pg = await obre(dev)
            # A) la barra de baix
            foot = await pg.evaluate(VIS, "#foot > button")
            acts = [x["a"] for x in foot]
            dins = all(x["l"] >= -1 and x["r"] <= W + 1 for x in foot) and all(x["w"] >= 44 and x["h"] >= 44 for x in foot)
            if mobil:
                ok(acts == ["undo", "fixlast", "starlast", "fmes"] and dins, "barra de baix: Desfés, Corregeix, ★ i Més, sencers i dins la pantalla (%s)" % [(x["t"], round(x["l"]), round(x["r"])) for x in foot])
                await pg.evaluate(ACT, "fmes"); await pg.wait_for_timeout(300)
                mm = await pg.evaluate("() => [...document.querySelectorAll('#ov .fmlist button')].map(x => { const r = x.getBoundingClientRect(); return [x.dataset.act, x.textContent.trim(), r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && r.height >= 44]; })")
                ok([x[0] for x in mm] == ["all", "allg", "report"] and all(x[2] for x in mm) and mm[0][1].endswith("(7)"), "«Més» obre «Totes les accions (7)», «Per jugador» i «Informe» (%s)" % [x[1] for x in mm])
                await pg.evaluate("() => { const x = document.querySelector('#ov .fmlist [data-act=all]'); if (x) x.click(); }"); await pg.wait_for_timeout(300)
                m1 = await pg.evaluate("() => document.getElementById('ov')._m")
                await pg.evaluate(CLOSE); await pg.evaluate(ACT, "fmes"); await pg.wait_for_timeout(200)
                await pg.evaluate("() => { const x = document.querySelector('#ov .fmlist [data-act=allg]'); if (x) x.click(); }"); await pg.wait_for_timeout(300)
                m2 = await pg.evaluate("() => document.getElementById('ov')._m")
                await pg.evaluate(CLOSE); await pg.evaluate(ACT, "fmes"); await pg.wait_for_timeout(200)
                await pg.evaluate("() => { const x = document.querySelector('#ov .fmlist [data-act=report]'); if (x) x.click(); }"); await pg.wait_for_timeout(700)
                m3 = await pg.evaluate("() => ({ ov: document.getElementById('ov').hidden, rep: !!window.__peli.rep.open, sel: window.__peli.rep.sel })")
                ok(m1 == "all" and m2 == "allg" and m3["ov"] and m3["rep"] and m3["sel"] == "P01", "cada botó de «Més» obre el que toca (%s, %s, informe del %s)" % (m1, m2, m3["sel"]))
                # E) pestanyes de l'informe: si no hi caben, l'ombra amb «›»; al final, «‹»
                ti = await pg.evaluate("""() => { const t = document.querySelector('#rep .tabs'), w = t && t.parentNode; if (!t) return null; const o = t.scrollWidth > t.clientWidth + 2;
                  const a = w.classList.contains('mr'), cs = getComputedStyle(w, '::after'); t.scrollLeft = t.scrollWidth; return { o: o, mr: a, op: cs.opacity, txt: cs.content }; }""")
                await pg.wait_for_timeout(250)
                tf = await pg.evaluate("() => { const w = document.querySelector('#rep .tabsw'); return w ? { mr: w.classList.contains('mr'), ml: w.classList.contains('ml') } : null; }")
                ok(bool(ti) and ti["o"] and ti["mr"] and ti["op"] == "1" and "›" in ti["txt"] and tf and not tf["mr"] and tf["ml"],
                   "les pestanyes de l'informe avisen que n'hi ha més a la dreta (i, al final, a l'esquerra) (%s · %s)" % (ti, tf))
                await pg.evaluate("() => { const c = document.querySelector('#rep [data-act=rclose]'); if (c) c.click(); }"); await pg.wait_for_timeout(300)
            else:
                ok("fmes" not in acts and "all" in acts and "allg" in acts and dins, "barra de baix com abans, sencera i dins la pantalla (%s)" % [x["t"] for x in foot])
            # B) botons secundaris de 44 px o més
            sec = await pg.evaluate(VIS, SEC)
            pet = [(x["a"] or x["t"], round(x["w"]), round(x["h"])) for x in sec if x["h"] < 44 or x["w"] < 44]
            ok(len(sec) >= 8 and not pet, "%d botons secundaris, tots de 44 px o més (%s)" % (len(sec), pet or "cap de més petit"))
            adj = await pg.evaluate("() => [...document.querySelectorAll('[data-act=adj]')].filter(x => !x.closest('#ov')).length")
            await pg.evaluate("() => document.getElementById('clock').click()"); await pg.wait_for_timeout(300)
            am = await pg.evaluate("() => [...document.querySelectorAll('#ov [data-act=adj]')].map(x => Math.round(x.getBoundingClientRect().height))")
            ok(adj == 0 and len(am) == 4 and min(am) >= 44, "−1′, +1′, −10″ i +10″ només al menú del rellotge, de 44 px o més (%s)" % am)
            await pg.evaluate(CLOSE)
            # C) jugador exclòs
            sb = await pg.evaluate(SOBRE)
            ok(len(sb) == 2 and not any(x["live"] or x["cnt"] for x in sb), "el comptador de l'exclusió no tapa el dorsal (%s)" % sb)
            if W in (360, 1334):
                cs = []
                for tema in ("light", "dark", "hc"):
                    await pg.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", tema); await pg.wait_for_timeout(100)
                    cs.append((tema, await pg.evaluate(CONTRAST)))
                await pg.evaluate("() => document.documentElement.setAttribute('data-theme', 'light')")
                ok(all(c and c >= 4.5 for _, c in cs), "el nom d'un jugador exclòs es llegeix: contrast de 4,5 o més (%s)" % cs)
            # D) el que es veu és el que es diu
            lab = await pg.evaluate("""() => { const c = document.getElementById('clock'), p = document.querySelector('#board .part'), s = document.querySelector('#board .score');
              return { c: [c.textContent.trim(), c.getAttribute('aria-label') || ''], p: [p.textContent.trim(), p.getAttribute('aria-label') || ''], s: s.getAttribute('aria-label') || '' }; }""")
            ok(lab["c"][0] in lab["c"][1] and lab["p"][0] in lab["p"][1] and "UE Sarrià" in lab["s"] and "3:1" in lab["s"] and "CH Rival" in lab["s"],
               "el rellotge, la part i el marcador diuen el que s'hi veu (%s · %s · %s)" % (lab["c"][1], lab["p"][1], lab["s"][:40]))
            # E) el nom del porter no es talla
            # sencer: sense «…» i, si el text no hi cap, que es vegi (res amagat)
            gk = await pg.evaluate("""() => [...document.querySelectorAll('#qui .gkbar .who, #riv .gkbar .who')].filter(x => x.offsetParent).map(x => { const cs = getComputedStyle(x);
              return [x.textContent.trim(), cs.textOverflow !== 'ellipsis' && (cs.overflow === 'visible' || (x.scrollWidth <= x.clientWidth + 1 && x.scrollHeight <= x.clientHeight + 1))]; })""")
            ok(len(gk) >= 2 and all(x[1] for x in gk) and any("Pere Rival" in x[0] for x in gk), "els noms dels porters es veuen sencers (%s)" % [x[0] for x in gk])
            if W == 360:
                await pg.evaluate("() => document.getElementById('clock').click()"); await pg.wait_for_timeout(200)
                await pg.evaluate("() => { const x = document.querySelector('#ov [data-act=clock]'); if (x) x.click(); }"); await pg.wait_for_timeout(1300)
                cl = await pg.evaluate("() => { const c = document.getElementById('clock'); return [c.textContent.trim(), c.getAttribute('aria-label')]; }")
                await pg.evaluate("() => { const b = document.querySelector('#board .play'); if (b) b.click(); }")
                ok(cl[0] != "10:00" and cl[0] in (cl[1] or ""), "amb el rellotge en marxa, el nom diu l'hora que es veu (%s)" % cl)
            ok(not pg._errs, "sense errors (%s)" % (pg._errs or "cap")); await ctx.close()
        await b.close()
    print("RESUM: " + ("tot correcte" if not mal else "%d errors" % mal))
    sys.exit(1 if mal else 0)
asyncio.run(main())
