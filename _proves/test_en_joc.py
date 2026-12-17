# Un partit en joc (auditoria, punts 4 i 5): no compta a la temporada fins que s'acaba (informe, «Últims», fitxa del jugador, fitxa del rival,
# PDF i botó de l'inici); el seu informe diu «Aneu guanyant» i no posa «Descans» durant la 1a part (pantalla, PDF i imatge);
# i «Informe», dins d'un partit, obre sempre l'informe d'aquest partit.
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
HOOK = ("window.__ft = []; (function () { var of = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (t) { window.__ft.push(String(t)); return of.apply(this, arguments); }; })();")
# el partit d'avui, a la 1a part: 3-2 (el 7 en fa dos i el 9, un)
def A(i, t, e, d, a): return {"i": i, "t": t, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
P09 = {"id": "P09", "rival": "CH Avui", "date": "__AVUI__", "durada": 30, "part": 1, "clock": {"acc": 900, "start": None}, "gk": 1, "rgk": 16, "rivals": [],
       "acts": [A(1, 60, "N", 7, "G"), A(2, 120, "R", 4, "G"), A(3, 200, "N", 9, "G"), A(4, 300, "R", 5, "G"), A(5, 400, "N", 7, "G"), A(6, 500, "N", 3, "A")],
       "seq": 6, "squad": [1, 3, 5, 7, 9, 11], "comp": "Lliga Catalana", "jor": "9", "lloc": "Casa", "upd": 1}
IX9 = {"rival": "CH Avui", "n": 6, "upd": 1, "sc": [3, 2], "date": "__AVUI__", "comp": "Lliga Catalana", "jor": "9", "lloc": "Casa", "done": False, "tr": 0}
AVUI = "(function () { const d = new Date(), t = n => (n < 10 ? '0' : '') + n; return d.getFullYear() + '-' + t(d.getMonth() + 1) + '-' + t(d.getDate()); })()"
def js(o): return json.dumps(json.dumps(o)).replace("__AVUI__", "\" + AVUI + \"")
def INIT(lang="ca"):
    a = app_json(lang, current="P09"); a["index"] = dict(a["index"], P09=IX9)
    return ("window.__hpTest = true; window.print = () => {}; " + HOOK + " const AVUI = " + AVUI + "; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); " +
            "localStorage.setItem('peli-directe:app', " + js(a) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in MS) +
            "localStorage.setItem('peli-directe:m:P09', " + js(P09) + "); }")
TOTS = [str(sum(GN)), str(sum(GR))]
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
SCORE = "() => { const c = document.querySelector('#rep .rs-score'); return c ? [c.querySelector('[data-k=\"score:N\"]').textContent, c.querySelector('[data-k=\"score:R\"]').textContent, (c.querySelector('.repsub') || {}).textContent || ''] : null; }"
KEY = "() => (document.querySelector('#rep .keyline') || {}).textContent || ''"
async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(INIT())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
        async def sel(v):
            await pg.evaluate("(v) => { window.__ft = []; const s = document.getElementById('repsel'); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", v); await pg.wait_for_timeout(400)
        async def img():
            for _ in range(60):
                r = await pg.evaluate("() => { const i = document.getElementById('soimg'); return !!(i && !i.hidden && i.complete && i.naturalWidth); }")
                if r: return [x.upper() for x in await pg.evaluate("() => window.__ft.slice()")]   # el títol de la imatge va en majúscules
                await pg.wait_for_timeout(150)
            return []
        async def pdf():
            await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()"); await pg.wait_for_timeout(600)
            r = await pg.evaluate("() => ({ notes: [...document.querySelectorAll('#print .pnote')].map(x => x.textContent), sub: (document.querySelector('#print .repsub') || {}).textContent || '', clau: (document.querySelector('#print .pkline') || {}).textContent || '' })")
            await pg.evaluate("() => { const x = document.querySelector(\"#print [data-act='pclose'], [data-act='endprint']\"); if (x) x.click(); }"); await pg.wait_for_timeout(200)
            return r
        async def tanca():
            await pg.evaluate("() => { const c = document.querySelector(\"#rep [data-act='rclose']\"); if (c) c.click(); }"); await pg.wait_for_timeout(250)
        async def inici():
            await pg.evaluate("() => { const b = document.querySelector(\"[data-act='home']\"); if (b) b.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); await pg.wait_for_timeout(250)
        # A) l'inici: l'informe de temporada compta els 8 partits acabats, no el d'avui
        print("A) Amb el partit d'avui en joc:")
        await inici()
        t = await pg.evaluate("() => { const b = document.querySelector(\"#home [data-act='seasonrep']\"); return b ? b.textContent : ''; }")
        ok("8 partits" in t, "inici: «%s»" % t.strip())
        # B) l'informe de la temporada
        await pg.evaluate("() => document.querySelector(\"#home [data-act='seasonrep']\").click()"); await pg.wait_for_timeout(700)
        sc = await pg.evaluate(SCORE); nota = await pg.evaluate("() => (document.querySelector('#rep .livenote') || {}).textContent || ''")
        opts = await pg.evaluate("() => [...document.querySelectorAll('#repsel option')].map(o => o.value + '=' + o.textContent)")
        ok(sc and sc[:2] == TOTS and sc[2].startswith("8 partits"), "temporada: %s (sense el d'avui)" % sc)
        ok("encara no hi compta" in nota, "la nota ho diu: «%s»" % nota)
        ok("TEMP=Temporada (8 partits)" in opts and any(o.startswith("P09=") for o in opts), "el selector: la temporada té 8 partits, i el d'avui s'hi pot triar sol")
        await pg.evaluate("() => document.querySelector('#rep [data-act=replast][data-v=\"5\"]').click()"); await pg.wait_for_timeout(400)
        sc = await pg.evaluate(SCORE)
        ok(sc[:2] == [str(sum(GN[3:])), str(sum(GR[3:]))], "«Últims 5»: els 5 últims acabats (%s)" % sc[:2])
        await pg.evaluate("() => document.querySelector('#rep [data-act=replast][data-v=\"0\"]').click()"); await pg.wait_for_timeout(300)
        r = await pdf(); ok(r["notes"] and "sense el partit en joc" in r["notes"][0], "PDF de la temporada: «%s»" % (r["notes"][:1]))
        # la fitxa del 7: la temporada (progressió) sense el partit d'avui
        await pg.evaluate("() => { const s = document.getElementById('repjug') || document.querySelector('#rep select[aria-label*=ugador]'); window.__peli.rep.pj = '7'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
        fit = await pg.evaluate("() => (document.querySelector('#rep .prog') || {}).textContent || ''")
        ok("CH Avui" not in fit and "8 partits" in fit, "fitxa del 7: la progressió de la temporada no hi posa el partit d'avui («%s»)" % fit[:40])
        await pg.evaluate("() => { window.__peli.rep.pj = ''; }")
        # la fitxa del rival d'avui: encara no hi ha cap partit acabat contra ells
        await pg.evaluate("() => { window.__peli.rep.sel = 'RIV:CH Avui'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
        n = await pg.evaluate("() => window.__peli.rep.data ? window.__peli.rep.data.ms.length : -1")
        ok(n == 0, "fitxa del rival d'avui: %d partits acabats contra ells" % n)
        await tanca()
        # C) l'informe del partit d'avui: «Aneu guanyant», «En joc» i sense «Descans»
        print("B) L'informe del partit en joc:")
        await pg.evaluate("() => { const b = document.querySelector(\"#home [data-act='partits']\"); if (b) b.click(); }"); await pg.wait_for_timeout(250)
        await pg.evaluate("() => { const b = document.querySelector(\"#ov [data-act='open'][data-v='P09']\"); if (b) b.click(); }"); await pg.wait_for_timeout(400); await pg.evaluate(CLOSE)
        # «Informe» a la barra del partit: sempre aquest partit (abans, l'última tria: la temporada)
        await pg.evaluate("() => { window.__ft = []; document.querySelector(\"[data-act='report'].frep\").click(); }"); await pg.wait_for_timeout(800)
        s0 = await pg.evaluate("() => [window.__peli.rep.sel, document.getElementById('repsel').value]")
        ok(s0 == ["P09", "P09"], "«Informe» dins del partit, després d'haver mirat la temporada i el rival: obre el d'avui (%s)" % s0)
        k = await pg.evaluate(KEY); sc = await pg.evaluate(SCORE); ft = await img()
        ok(k.startswith("Aneu guanyant 3–2"), "la frase clau: «%s»" % k[:60])
        ok("En joc" in sc[2] and "Descans" not in sc[2], "sota el resultat: «%s»" % sc[2])
        ok("EN JOC" in ft and "RESULTAT FINAL" not in ft and not any(x.startswith("DESCANS") for x in ft), "la imatge: «En joc», sense «Descans» (%s)" % [x for x in ft if x in ("EN JOC", "RESULTAT", "RESULTAT FINAL") or x.startswith("DESCANS")])
        r = await pdf()
        ok(r["clau"].startswith("Aneu guanyant 3–2") and "En joc" in r["sub"] and "Descans" not in r["sub"], "PDF: «%s» · «%s»" % (r["clau"][:30], r["sub"][:50]))
        # des del menú del partit («Informe i mapes»), també
        await tanca(); await pg.evaluate("() => { window.__peli.rep.sel = 'TEMP'; document.querySelector(\"[data-act='menu']\").click(); }"); await pg.wait_for_timeout(250)
        await pg.evaluate("() => document.querySelector(\"#ov [data-act='report']\").click()"); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("() => window.__peli.rep.sel") == "P09", "«Informe i mapes» del menú: el d'avui")
        await tanca()
        # D) ja a la 2a part: el descans sí, i continua «En joc»
        print("C) A la 2a part i en acabar:")
        await pg.evaluate("() => { const m = window.__peli.m; m.part = 2; m.clock.acc = 1900; m.acts.push({ i: 7, t: 1850, p: 2, e: 'N', d: 9, a: 'G', k: null, z: '9C', g: 5, s: null, gk: 1, rgk: 16, x: 0 }); m.seq = 7; window.__peli.saveMatch(); }")
        await pg.evaluate("() => { window.__ft = []; document.querySelector(\"[data-act='report'].frep\").click(); }"); await pg.wait_for_timeout(800)
        k = await pg.evaluate(KEY); sc = await pg.evaluate(SCORE); ft = await img()
        ok(k.startswith("Aneu guanyant 4–2") and "En joc" in sc[2] and "Descans 3-2" in sc[2], "2a part: «%s» · «%s»" % (k[:20], sc[2][:40]))
        ok("EN JOC" in ft and any(x.startswith("DESCANS") for x in ft), "la imatge, a la 2a part: «En joc» i el descans (%s)" % [x for x in ft if x in ("EN JOC", "RESULTAT", "RESULTAT FINAL") or x.startswith("DESCANS")])
        await tanca()
        # E) «Fi partit»: ja és un resultat i entra a la temporada
        await pg.evaluate("() => { const m = window.__peli.m; m.done = true; window.__peli.saveMatch(); }")
        await pg.evaluate("() => { window.__ft = []; document.querySelector(\"[data-act='report'].frep\").click(); }"); await pg.wait_for_timeout(800)
        k = await pg.evaluate(KEY); sc = await pg.evaluate(SCORE); ft = await img()
        ok(k.startswith("Heu guanyat 4–2") and "En joc" not in sc[2] and "Descans 3-2" in sc[2] and "RESULTAT FINAL" in ft, "acabat: «%s» · «%s»" % (k[:18], sc[2][:30]))
        await sel("TEMP"); sc = await pg.evaluate(SCORE); nota = await pg.evaluate("() => (document.querySelector('#rep .livenote') || {}).textContent || ''")
        ok(sc[:2] == [str(sum(GN) + 4), str(sum(GR) + 2)] and sc[2].startswith("9 partits") and not nota, "la temporada ja el compta: %s, sense nota" % sc)
        await tanca()
        # F) un partit d'un altre dia que es va quedar a la 1a part, sense «Fi partit»: el seu informe diu «Heu…» com fins ara, però ja no compta
        #    a la temporada fins que es tanqui (decisió del 16/12/2026, auditoria 2·F11; abans hi comptava)
        await pg.evaluate("() => { const ix = window.__peli.app.index.P08; ix.done = false; const mm = window.__peli.matchOf('P08'); delete mm.done; mm.part = 1; window.__peli.store.set('peli-directe:m:P08', mm); }")
        await pg.evaluate("() => { window.__peli.rep.sel = 'P08'; window.__peli.openReport(); }"); await pg.wait_for_timeout(700)
        k = await pg.evaluate(KEY); sc = await pg.evaluate(SCORE)
        ok(k.startswith("Heu perdut 18–26") and "En joc" not in sc[2] and "Descans" in sc[2], "un partit d'un altre dia sense «Fi partit»: «%s» · «%s»" % (k[:20], sc[2][:30]))
        await sel("TEMP"); sc = await pg.evaluate(SCORE); nota = await pg.evaluate("() => (document.querySelector('#rep .livenote') || {}).textContent || ''")
        ok(sc[2].startswith("8 partits") and nota.startswith("Un partit d'un altre dia està sense acabar i no hi compta"),
           "i ja no compta a la temporada, amb la nota (%s · «%s»)" % (sc[2][:12], nota[:70]))
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        # G) en castellà
        print("D) En castellà:")
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); await ctx.add_init_script(INIT("es"))
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(600); await pg.evaluate(CLOSE)
        await pg.evaluate("() => { const b = document.querySelector(\"#home [data-act='partits']\"); if (b) b.click(); }"); await pg.wait_for_timeout(250)
        await pg.evaluate("() => { const b = document.querySelector(\"#ov [data-act='open'][data-v='P09']\"); if (b) b.click(); }"); await pg.wait_for_timeout(400); await pg.evaluate(CLOSE)
        await pg.evaluate("() => document.querySelector(\"[data-act='report'].frep\").click()"); await pg.wait_for_timeout(800)
        k = await pg.evaluate(KEY); sc = await pg.evaluate(SCORE)
        ok(k.startswith("Vais ganando 3–2") and "En juego" in sc[2] and "Descanso" not in sc[2], "«%s» · «%s»" % (k[:20], sc[2][:30]))
        await sel("TEMP"); nota = await pg.evaluate("() => (document.querySelector('#rep .livenote') || {}).textContent || ''")
        ok(nota.startswith("El partido en juego aún no cuenta"), "la nota: «%s»" % nota)
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
