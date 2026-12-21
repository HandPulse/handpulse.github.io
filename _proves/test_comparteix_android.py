# Obrir un partit rebut des de «Comparteix» d'Android (auditoria conjunta, pas 8; auditoria 3, U4; decisió 5 del 17/12/2026).
# Amb l'app instal·lada des de Chrome, HandPulse surt a la llista «Comparteix» per als fitxers de partit (share_target del manifest).
# Android hi envia el fitxer per POST a ./comparteix, com un formulari: el service worker el desa i obre l'app, que l'obre com
# «Obre un partit compartit». La prova fa el mateix que Android (envia el formulari amb el fitxer que fa l'app en compartir) i mira que:
# el partit s'obre sol; la safata queda buida i l'adreça neta; el partit que s'estava apuntant no es toca; diversos fitxers alhora
# s'obren junts; un fitxer que no és de HandPulse, o cap fitxer, ho diu i no obre res; un de fa dies no s'obre; un que no s'havia pogut
# obrir s'obre en tornar a obrir l'app. Amb la versió 20261217 (3) (sense share_target ni service worker que l'agafi), falla.
# Porta el seu propi servidor web (com test_sw.py): si un POST hi arriba, és que el service worker no l'ha agafat.
import asyncio, os, json, re, threading, functools, http.server, socketserver
from urllib.parse import urljoin
from playwright.async_api import async_playwright
DIR = os.path.dirname(os.path.abspath(__file__))
ARREL = os.environ.get("HP_ARREL") or (os.path.abspath(os.path.join(DIR, "..")) if os.path.exists(os.path.join(DIR, "..", "sw.js")) else "/mnt/user-data/outputs/handpulse_web")
POSTS = []
class Servidor(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        POSTS.append(self.path)
        self.send_response(405); self.send_header("Content-Length", "0"); self.end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Servidor, directory=ARREL)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % PORT

def A(i, e, d, a, **x):
    r = {"i": i, "t": 60 * i, "p": 1, "e": e, "d": d, "a": a, "k": None, "z": "9C", "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
    r.update(x); return r
ROSTER = [{"d": d, "n": "Jugador %d" % d, "gk": d in (1, 12)} for d in range(1, 17)]
def partit(pid, uid, rival, date, n, done=True, part=2):
    return {"id": pid, "uid": uid, "rival": rival, "date": date, "durada": 30, "part": part, "clock": {"acc": 1800 if done else 700, "start": None},
            "gk": 1, "rgk": 16, "rivals": [], "done": done, "squad": [1, 3, 5, 7, 9], "noms": {str(d): "Jugador %d" % d for d in (1, 3, 5, 7, 9)},
            "acts": [A(i, "N" if i % 2 else "R", (3, 5, 7, 9)[i % 4] if i % 2 else 4, "G") for i in range(1, n + 1)], "seq": n, "comp": "Lliga", "jor": "1" + pid[-1], "upd": n}
def app(idx, cur=None):
    return {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "season": "2026-27", "durada": 30, "current": cur, "seen": 1, "gkFixAt": "x", "guideV": 1,
            "lang": "ca", "diagQ": 0, "fvM": 2, "fv": 2, "roster": ROSTER, "index": idx}
# el delegat: dos partits acabats per compartir
P01 = partit("P01", "uprovaA1", "CH Rival Nord", "2026-12-06", 5)
P02 = partit("P02", "uprovaA2", "CH Rival Sud", "2026-12-13", 3)
APP_E = app({"P01": {"rival": P01["rival"], "n": 5, "upd": 5, "date": P01["date"], "comp": "Lliga", "jor": "11", "done": True, "tr": 0},
             "P02": {"rival": P02["rival"], "n": 3, "upd": 3, "date": P02["date"], "comp": "Lliga", "jor": "12", "done": True, "tr": 0}})
# l'entrenador que el rep: té un partit seu a mig apuntar (no s'ha de tocar)
P05 = partit("P05", "uprovaB5", "CH Rival Est", "2026-12-17", 4, done=False, part=1)
APP_R = app({"P05": {"rival": P05["rival"], "n": 4, "upd": 4, "date": P05["date"], "comp": "Lliga", "jor": "15", "done": False, "tr": 0}}, "P05")
def INIT(ap, ms):
    s = "window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(ap)) + "); "
    for mm in ms: s += "localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); "
    return s + "}"
# el menú de compartir del sistema, de mentida: es queda el que l'app hi posa (el fitxer i el text)
FAKE_SHARE = ("navigator.canShare = () => true; window.__sd = []; navigator.share = (sd) => { window.__sd.push(sd); return Promise.resolve(); };")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
ESTAT = """() => { const P = window.__peli, t = document.getElementById('toast');
  return { app: !!P, view: !!(P && P.isView()), sel: P ? P.rep.sel : null, rep: !!(P && P.rep.open), search: location.search, toast: t && !t.hidden ? t.textContent : '' }; }"""
SAFATA = "() => caches.has('hp-comparteix')"

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)

    print("0) El manifest: HandPulse surt a «Comparteix» per als fitxers de partit, i només per a aquests:")
    man = json.load(open(os.path.join(ARREL, "manifest.webmanifest"), encoding="utf-8"))
    st = man.get("share_target") or {}
    fl = ((st.get("params") or {}).get("files") or [{}])
    fl = fl if isinstance(fl, list) else [fl]
    acc = fl[0].get("accept") or []
    acc = acc if isinstance(acc, list) else [acc]
    base = "https://handpulse.github.io/manifest.webmanifest"
    dins = urljoin(base, st.get("action", "")).startswith(urljoin(base, man.get("scope", "./")))
    ok(st.get("method") == "POST" and st.get("enctype") == "multipart/form-data" and fl[0].get("name") == "fitxers" and dins,
       "share_target: POST amb formulari multipart, camp «fitxers», adreça dins de l'app (%s)" % st.get("action"))
    ok("application/json" in acc and ".json" in acc, "accepta els fitxers de partit (application/json i .json): %s" % acc)
    ok("text/plain" not in acc and not any(k in (st.get("params") or {}) for k in ("text", "title", "url")) and "*/*" not in acc,
       "no accepta textos ni qualsevol fitxer (si no, HandPulse sortiria a la llista per a tot)")

    async with async_playwright() as p:
        b = await p.chromium.launch()

        print("A) El delegat comparteix: el fitxer que fa l'app és el que «Comparteix» d'Android li passarà a HandPulse:")
        ctx = await b.new_context(viewport={"width": 412, "height": 900}); await ctx.add_init_script(INIT(APP_E, [P01, P02]) + FAKE_SHARE)
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(URL); await pg.wait_for_timeout(900); await pg.evaluate(CLOSE)
        F = []
        for pid in ("P01", "P02"):
            await pg.evaluate("(id) => window.__peli.shareIds([id])", pid); await pg.wait_for_timeout(300)
            F.append(await pg.evaluate("async () => { const sd = window.__sd[window.__sd.length - 1]; const f = sd.files[0]; return { name: f.name, type: f.type, text: await f.text(), cap: sd.text }; }"))
        f1 = F[0]
        ok(f1["type"] == "application/json" and f1["name"].endswith(".json") and json.loads(f1["text"]).get("handpulse") == "share",
           "el fitxer del partit és application/json i acaba en .json (%s)" % f1["name"])
        ok("A Android: mantén premut el fitxer, toca «Comparteix» i tria HandPulse" in f1["cap"] and "Obre un partit compartit" in f1["cap"],
           "el text que l'acompanya explica com obrir-lo a Android i la manera de sempre")
        await ctx.close()

        print("B) L'entrenador el rep (amb un partit seu a mig apuntar): el partit s'obre sol")
        ctx = await b.new_context(viewport={"width": 412, "height": 900}, service_workers="allow"); await ctx.add_init_script(INIT(APP_R, [P05]))
        await ctx.route("https://**/*", lambda r: r.abort())
        pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        # l'app només el registra amb https (GitHub Pages); aquí, amb http local, es registra el mateix sw.js des de la prova
        sw = await pg.evaluate("() => Promise.race([navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(r => !!r.active), new Promise(r => setTimeout(() => r(false), 8000))]).catch(() => false)")
        await pg.reload(); await pg.wait_for_timeout(1200); await pg.evaluate(CLOSE)
        ok(sw and await pg.evaluate("() => !!navigator.serviceWorker.controller"), "el service worker controla l'app")
        p05 = await pg.evaluate("() => localStorage.getItem('peli-directe:m:P05')")

        async def tanca():   # tanca el partit compartit (si l'app no l'ha obert, torna a l'app)
            if await pg.evaluate("() => !!document.querySelector('#rep [data-act=rclose]') && !!(window.__peli && window.__peli.rep.open)"):
                await pg.click("#rep [data-act=rclose]")
            elif not await pg.evaluate("() => !!window.__peli"):
                await pg.goto(URL); await pg.wait_for_timeout(1200)

        async def comparteix(fitxers):
            # el que fa Android: un formulari multipart amb els fitxers al camp «fitxers», enviat per POST a l'adreça del share_target
            if not await pg.evaluate("() => !!window.__peli"): await pg.goto(URL); await pg.wait_for_timeout(1200)
            await pg.evaluate("""() => { const f = document.createElement('form'); f.id = 'hpf'; f.method = 'post'; f.enctype = 'multipart/form-data';
              f.action = './comparteix'; f.innerHTML = '<input type="file" name="fitxers" id="hpfi" multiple>'; document.body.appendChild(f); }""")
            if fitxers: await pg.set_input_files("#hpfi", files=[{"name": x[0], "mimeType": "application/json", "buffer": x[1].encode("utf-8")} for x in fitxers])
            async with pg.expect_navigation(timeout=10000):
                await pg.evaluate("() => document.getElementById('hpf').submit()")
            await pg.wait_for_timeout(1500)
            return await pg.evaluate(ESTAT)

        e = await comparteix([(f1["name"], f1["text"])])
        ok(not POSTS, "el service worker agafa el fitxer (no arriba res al servidor: %s)" % (POSTS or "cap POST"))
        ok(e["view"] and e["rep"] and e["sel"] == "P01", "el partit s'obre sol, amb l'informe (%s)" % e)
        ok(e["search"] == "" and not await pg.evaluate(SAFATA), "l'adreça queda neta i la safata, buida")
        await tanca(); await pg.wait_for_timeout(500)
        r = await pg.evaluate("() => window.__peli ? { view: window.__peli.isView(), cur: window.__peli.m && window.__peli.m.id, n: window.__peli.m && window.__peli.m.acts.length } : {}")
        ok(not r["view"] and r["cur"] == "P05" and r["n"] == 4 and await pg.evaluate("() => localStorage.getItem('peli-directe:m:P05')") == p05,
           "en tancar-lo, el partit que s'estava apuntant hi és igual (%s)" % r)

        print("C) Dos fitxers alhora, un fitxer que no és de HandPulse i cap fitxer:")
        e = await comparteix([(f1["name"], f1["text"]), (F[1]["name"], F[1]["text"])])
        ok(e["view"] and e["sel"] == "TEMP", "dos partits alhora s'obren junts (%s)" % e)
        await tanca(); await pg.wait_for_timeout(400)
        e = await comparteix([("llista.json", json.dumps({"hola": "món"}))])
        ok(not e["view"] and "no és un partit compartit de HandPulse" in e["toast"], "un fitxer que no és de HandPulse ho diu i no obre res (%s)" % e["toast"])
        await pg.wait_for_timeout(4000)
        e = await comparteix([])
        ok(not e["view"] and e["toast"].startswith("No ha arribat cap fitxer") and not await pg.evaluate(SAFATA), "sense cap fitxer, ho diu (%s)" % e["toast"])

        print("D) Els que s'havien quedat a la safata:")
        posa = "(arr) => caches.open('hp-comparteix').then(c => c.put('./comparteix/' + arr[0] + '-0', new Response(arr[1])))"
        ara = await pg.evaluate("() => Date.now()")
        await pg.evaluate(posa, [ara - 2 * 86400000, f1["text"]])
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        e = await pg.evaluate(ESTAT)
        ok(not e["view"] and not e["toast"] and not await pg.evaluate(SAFATA), "un de fa dos dies no s'obre i s'esborra sense dir res (%s)" % e)
        await pg.evaluate(posa, [ara, f1["text"]])
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        e = await pg.evaluate(ESTAT)
        ok(e["view"] and e["sel"] == "P01" and not await pg.evaluate(SAFATA), "un d'ara que no s'havia obert s'obre en tornar a obrir l'app (%s)" % e)
        r = await pg.evaluate("() => caches.keys()")
        ok("hp-comparteix" not in r, "i no queda cap magatzem de més (%s)" % r)
        ok(not POSTS and not errs, "cap error de l'app ni cap POST al servidor (%s)" % (errs[:2] or POSTS or "cap"))
        await ctx.close()
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
srv.shutdown()
