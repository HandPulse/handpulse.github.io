# Corregir una jugada (auditoria, punt 1): mentre es corregeix, la jugada original continua desada; si l'app es tanca a mig corregir,
# si es fa Enrere, Cancel·la, Desfés o es canvia de partit, queda com estava; en confirmar, es manté el destacat (★) i la defensa d'aquell moment.
# També (punt 7): la barra de l'acció diu «Llançament» (abans, «undefined»).
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
ROSTER = [{"d": 1, "n": "Porter", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (2, 3, 4, 5, 6, 7, 8, 9)]
def A(i, t, e, d, a, **kw):
    x = {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C" if a in ("G", "A", "F", "P") else None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16, "x": 1, "w": 1000 + i}
    x.update(kw); return x
P08 = {"id": "P08", "rival": "CH Anterior", "date": "2026-10-10", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": [A(1, 100, "N", 2, "G"), A(2, 200, "R", 4, "G")], "seq": 2, "squad": [1, 2, 3, 4, 5, 6, 7, 8, 9], "comp": "Lliga", "jor": "", "lloc": "Casa", "upd": 1, "done": True, "det": "com"}
# el partit d'avui, a la 1a part: l'última jugada és un gol del 7, destacada, amb el 6:0 del rival i el nostre 5:1 (ara juguen 3:2:1 i 6:0)
ULT = A(4, 700, "N", 7, "G", star=1, df="6:0", dfN="5:1")
P09 = {"id": "P09", "rival": "CH Avui", "date": "__AVUI__", "durada": 30, "part": 1, "clock": {"acc": 720, "start": None}, "gk": 1, "rgk": 16, "rivals": [{"d": 4, "n": "Rival 4"}],
       "acts": [A(1, 100, "N", 2, "G"), A(2, 200, "R", 4, "G"), A(3, 300, "N", 3, "F"), ULT], "seq": 4, "squad": [1, 2, 3, 4, 5, 6, 7, 8, 9], "comp": "Lliga", "jor": "", "lloc": "Casa",
       "upd": 1, "det": "com", "df": "3:2:1", "dfN": "6:0"}
IDX = {"P08": {"rival": "CH Anterior", "n": 2, "upd": 1, "sc": [1, 1], "date": "2026-10-10", "comp": "Lliga", "jor": "", "lloc": "Casa", "done": True, "tr": 0},
       "P09": {"rival": "CH Avui", "n": 4, "upd": 1, "sc": [2, 1], "date": "__AVUI__", "comp": "Lliga", "jor": "", "lloc": "Casa", "done": False, "tr": 0}}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": "P09", "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": IDX, "guideV": 1}
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
INIT = ("window.__hpTest = true; window.print = () => {}; const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); " +
        "localStorage.setItem('peli-directe:app', " + js(APP) + "); localStorage.setItem('peli-directe:m:P08', " + js(P08) + "); localStorage.setItem('peli-directe:m:P09', " + js(P09) + "); }")
TAP = "(s) => { const e = document.querySelector(s); if (!e) return 'no hi és'; if (e.disabled) return 'desactivat'; const r = e.getBoundingClientRect(); if (!r.width || !r.height) return 'amagat'; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return 'ok'; }"
LAST = "() => { const m = window.__peli.m, l = m.acts.filter(a => a.i === 4); return { n: m.acts.length, quants: l.length, a: l[0] || null }; }"
DESAT = "() => { const mm = window.__peli.matchOf('P09'), l = mm.acts.filter(a => a.i === 4); return { n: mm.acts.length, quants: l.length, a: l[0] || null, ix: window.__peli.app.index.P09.n }; }"
TOAST = "() => { const t = document.getElementById('toast'); return t && !t.hidden ? t.textContent : ''; }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        for nom, dev in (("mòbil", p.devices["Pixel 7"]), ("tauleta", {"viewport": {"width": 1180, "height": 820}})):
            print(nom + ":")
            b = await p.chromium.launch(); ctx = await b.new_context(**dev); await ctx.add_init_script(INIT)
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            async def tap(sel, pausa=150):
                r = await pg.evaluate(TAP, sel); await pg.wait_for_timeout(pausa); return r
            async def corregeix(part):
                r1 = await tap("#foot [data-act='fixlast']"); r2 = await tap("#ov [data-act='fixpart'][data-v='%s']" % part)
                return r1 == "ok" and r2 == "ok" and await pg.evaluate("() => !!(window.__peli.pending && window.__peli.pending.orig)")
            # A) a mig corregir: la jugada continua desada (a la memoria de l'app, fora de la llista mentre es corregeix)
            c = await corregeix("qui"); d = await pg.evaluate(DESAT); l = await pg.evaluate(LAST)
            ok(c and d["n"] == 4 and d["quants"] == 1 and d["a"]["d"] == 7 and d["ix"] == 4 and l["n"] == 3,
               "a mig corregir, la jugada original continua desada (%d accions desades, a la llista %d; partits: %d)" % (d["n"], l["n"], d["ix"]))
            # B) l'app es tanca a mig corregir: en tornar-la a obrir, la jugada hi és tal com era
            await pg.reload(); await pg.wait_for_timeout(700)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            l = await pg.evaluate(LAST)
            ok(l["n"] == 4 and l["quants"] == 1 and l["a"]["d"] == 7 and l["a"].get("star") == 1 and l["a"].get("df") == "6:0" and not await pg.evaluate("() => window.__peli.pending"),
               "tancada a mig corregir: en tornar-la a obrir, el gol del 7 hi és tal com era, amb ★ i 6:0")
            # C) «Enrere» fins al principi: la correcció es deixa i la jugada torna a la llista (a la tauleta, «Qui» i «Què» es veuen alhora i aquest pas no té Enrere)
            c = await corregeix("que"); r = await tap("#que [data-act='back']", 250)
            if r == "amagat":
                print("   · %s: el pas «Què» no té Enrere (es fa amb Cancel·la, a sota)" % nom); await tap("#foot [data-act='cancel']")
            else:
                l = await pg.evaluate(LAST); t = await pg.evaluate(TOAST)
                ok(c and r == "ok" and l["n"] == 4 and l["quants"] == 1 and l["a"]["d"] == 7 and not await pg.evaluate("() => window.__peli.pending") and "queda com estava" in t,
                   "Enrere: la jugada torna a la llista (avís: «%s»)" % t)
                d = await pg.evaluate(DESAT); ok(d["n"] == 4 and d["quants"] == 1, "Enrere: desada, una sola vegada")
            # D) Cancel·la i Desfés, a mig corregir
            c = await corregeix("zona"); r = await tap("#foot [data-act='cancel']"); l = await pg.evaluate(LAST)
            ok(c and r == "ok" and l["n"] == 4 and l["quants"] == 1 and l["a"]["z"] == "9C", "Cancel·la: queda com estava")
            c = await corregeix("qui"); r = await tap("#foot [data-act='undo']"); l = await pg.evaluate(LAST)
            ok(c and r == "ok" and l["n"] == 4 and l["quants"] == 1 and l["a"]["d"] == 7, "Desfés a mig corregir: queda com estava (no esborra cap altra jugada)")
            # E) la còpia de seguretat feta a mig corregir porta la jugada original
            c = await corregeix("qui")
            bk = await pg.evaluate("() => window.__peli.backupData().then(o => { const l = o.matches.P09.acts; return { n: l.length, d: (l.filter(a => a.i === 4)[0] || {}).d }; })")
            ok(c and bk["n"] == 4 and bk["d"] == 7, "còpia de seguretat a mig corregir: %d accions, el gol del %s" % (bk["n"], bk["d"]))
            # F) a mig corregir el «Què» (l'app deixa sortir del partit), a l'inici i a un altre partit: el d'avui queda com estava
            await tap("#foot [data-act='cancel']")
            c = await corregeix("que")
            await pg.evaluate("() => { const b = document.querySelector(\"[data-act='home']\"); if (b) b.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(250)
            await tap("#home [data-act='partits']", 250); r1 = await tap("#ov [data-act='open'][data-v='P08']", 300)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            d = await pg.evaluate(DESAT); cur = await pg.evaluate("() => window.__peli.m.id")
            await pg.evaluate("() => { const b = document.querySelector(\"[data-act='home']\"); if (b) b.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(250)
            await tap("#home [data-act='partits']", 250); r2 = await tap("#ov [data-act='open'][data-v='P09']", 300)
            await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
            l = await pg.evaluate(LAST)
            ok(c and r1 == "ok" and r2 == "ok" and cur == "P08" and d["n"] == 4 and l["n"] == 4 and l["quants"] == 1 and l["a"]["d"] == 7,
               "a mig corregir, canviar de partit i tornar: el gol del 7 hi és (botons: %s, %s; desat: %d accions; a la llista: %d)" % (r1, r2, d["n"], l["n"]))
            # G) la correcció confirmada: un altre jugador, però el mateix minut, la mateixa defensa i el mateix destacat
            c = await corregeix("qui"); r = await tap("#qui [data-act='player'][data-v='5']", 300)
            pend = await pg.evaluate("() => window.__peli.pending ? window.__peli.step() : ''")
            l = await pg.evaluate(LAST); d = await pg.evaluate(DESAT); a = l["a"] or {}; t = await pg.evaluate(TOAST)
            ok(c and r == "ok" and not pend and l["n"] == 4 and l["quants"] == 1 and a.get("d") == 5 and a.get("t") == 700 and a.get("a") == "G" and a.get("g") == 5 and a.get("z") == "9C",
               "corregida: ara és el gol del 5, al mateix minut (%s; pas pendent: «%s»; avís: «%s»)" % ({k: a.get(k) for k in ("d", "t", "a", "z", "g")}, pend, t))
            ok(a.get("star") == 1 and a.get("df") == "6:0" and a.get("dfN") == "5:1" and a.get("w") == 1004 and a.get("x") == 0,
               "corregida: manté ★, el 6:0 del rival i el nostre 5:1 d'aquell moment, i es tornarà a passar al full (%s)" % {k: a.get(k) for k in ("star", "df", "dfN", "w", "x")})
            ok(d["n"] == 4 and d["quants"] == 1 and (d["a"] or {}).get("d") == 5 and d["ix"] == 4, "corregida i desada una sola vegada")
            # H) la barra de l'acció: «Llançament» i «Assistència + llançament» (abans, «undefined»)
            await tap("#qui [data-act='player'][data-v='3']"); await tap("#que [data-act='ptype'][data-v='LL']")
            x1 = await pg.evaluate("() => [...document.querySelectorAll('#foot .chip')].map(x => x.textContent)")
            await tap("#foot [data-act='cancel']"); await tap("#qui [data-act='player'][data-v='3']"); await tap("#que [data-act='ptype'][data-v='LLA']")
            x2 = await pg.evaluate("() => [...document.querySelectorAll('#foot .chip')].map(x => x.textContent)")
            await tap("#foot [data-act='cancel']")
            ok("Llançament" in x1 and "Assistència + llançament" in x2 and not any("undefined" in x for x in x1 + x2), "la barra de l'acció: %s · %s" % (x1, x2))
            ok(not errs, "sense errors (%s)" % (errs or "cap"))
            await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
