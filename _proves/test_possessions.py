# Possessions (auditoria P1·08): un pal amb rebot nostre i el gol que ve després són una sola possessió, i ho diuen igual
# el resum ràpid («Últimes 5 possessions»), les claus de l'informe i el ritme del partit.
# També (P2·16A): els percentatges de les claus diuen d'on surten («2 de 3») i els mapes, quants llançaments hi surten.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
def A(i, t, e, d, a, **x):
    r = {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    r.update(x); return r
# gol del 7 · aturada del nostre porter · pal del 8 amb rebot nostre i gol del 9 · gol del rival · pèrdua nostra · fora del rival sense zona ·
# fora del 7 i gol del 9 (dues possessions nostres seguides)
ACTS = [A(1, 60, "N", 7, "G"), A(2, 120, "R", 5, "A", z="9C", g=5), A(3, 200, "N", 8, "P", po="rebot", pz="TL", rbe="N", rbd=None),
        A(4, 205, "N", 9, "G", g=3), A(5, 300, "R", 4, "G", z="6C", g=None), A(6, 360, "N", 11, "PER", k="MP", z=None, g=None), A(7, 420, "R", 6, "F", z=None, g=None, fz="T"),
        A(8, 480, "N", 7, "F", g=None, fz="TR"), A(9, 540, "N", 9, "G", g=5)]   # dos atacs nostres seguits (la pilota del rival entremig no està apuntada)
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
P01 = {"id": "P01", "uid": "uprova1", "rival": "CH Rival", "date": "__AVUI__", "durada": 30, "part": 1, "clock": {"acc": 560, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": ACTS, "seq": 9, "squad": [1, 7, 8, 9, 11], "comp": "Lliga", "jor": "10", "upd": 7, "det": "com"}
APP = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": "P01", "seen": 1, "gkFixAt": "x", "guideV": 1, "lang": "ca",
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 7, 8, 9, 11)],
       "index": {"P01": {"rival": "CH Rival", "n": 9, "upd": 7, "sc": [3, 1], "date": "__AVUI__", "comp": "Lliga", "jor": "10", "done": False, "tr": 0}}}
INIT = ("window.__hpTest = true; const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + js(APP) + "); " +
        "localStorage.setItem('peli-directe:m:P01', " + js(P01) + "); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
CLICK = "(s) => { const e = document.querySelector(s); if (e) e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return !!e; }"
KEY = "(lab) => { const k = [...document.querySelectorAll('#rep .rs-claus .key')].find(x => (x.querySelector('span') || {}).textContent === lab); return k ? [k.querySelector('b').textContent, k.querySelector('i').textContent] : null; }"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(INIT)
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700); await pg.evaluate(CLOSE); await pg.wait_for_timeout(150)
        print("Possessions:")
        # 1) el resum ràpid
        await pg.evaluate(CLICK, "#board [data-act='menu']"); await pg.wait_for_timeout(250); await pg.evaluate(CLICK, "#ov [data-act='brief']"); await pg.wait_for_timeout(400)
        l5 = await pg.evaluate("() => [...document.querySelectorAll('#ov .brief p.l5')].map(p => [...p.querySelectorAll('.chip')].map(c => c.textContent))")
        ok(len(l5) == 2 and l5[0] == ["7 Gol", "8 Pal → 9 Gol", "11 Pèrdua (Mal passe)", "7 Fora", "9 Gol"], "resum ràpid, nosaltres: %s" % (l5[0] if l5 else "–"))
        ok(len(l5) == 2 and len(l5[1]) == 3, "resum ràpid, el rival: %s" % (l5[1] if len(l5) > 1 else "–"))
        await pg.evaluate(CLOSE); await pg.wait_for_timeout(200)
        # 2) l'informe: les claus i el ritme del partit
        await pg.evaluate("() => { window.__peli.rep.sel = 'P01'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
        kp = await pg.evaluate(KEY, "Eficàcia per possessió")
        ok(kp is not None and kp[0] == "60 %" and kp[1].startswith("3 de 5 ·"), "claus: eficàcia per possessió %s (%s)" % (kp and kp[0], kp and kp[1]))
        await pg.evaluate(CLICK, "#rep [data-act='rtab'][data-v='parcials']"); await pg.wait_for_timeout(500)
        rn = await pg.evaluate("() => (document.querySelector('#rep .rhcard .note') || {}).textContent || ''")
        ok("UE Sarrià: 5 possessions" in rn and "CH Rival: 3 possessions" in rn, "ritme del partit: «%s»" % rn.strip())
        print("Mostra dels percentatges i dels mapes:")
        await pg.evaluate(CLICK, "#rep [data-act='rtab'][data-v='resum']"); await pg.wait_for_timeout(400)
        ks = await pg.evaluate(KEY, "Eficàcia de llançament"); kg = await pg.evaluate(KEY, "Porter")
        ok(ks is not None and ks[0] == "60 %" and ks[1].startswith("3 de 5"), "eficàcia de llançament %s (%s)" % (ks and ks[0], ks and ks[1]))
        ok(kg is not None and kg[0] == "50 %" and kg[1].startswith("1 de 2"), "porter %s (%s)" % (kg and kg[0], kg and kg[1]))
        await pg.evaluate(CLICK, "#rep [data-act='rtab'][data-v='mapes']"); await pg.wait_for_timeout(500)
        cob = await pg.evaluate("() => [...document.querySelectorAll('#rep .mcob')].map(x => x.textContent)")
        ok(cob == ["Amb zona: 2 de 3 llançaments.", "Amb el lloc de la porteria: 1 de 2 llançaments a porteria."], "mapes: %s" % cob)
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
