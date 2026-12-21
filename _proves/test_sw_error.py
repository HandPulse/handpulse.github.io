# Service worker (auditoria, punt 6 i P1·13): si GitHub respon amb un error (503, 502, 504, 500 o 404), l'app s'obre igual amb la còpia desada, i la còpia bona
# no es perd; els errors d'altres fitxers no es guarden mai com a còpia. La prova porta el seu propi servidor web, que pot fallar a voluntat.
import asyncio, os, time, threading, functools, http.server, socketserver
from playwright.async_api import async_playwright
DIR = os.path.dirname(os.path.abspath(__file__))
ARREL = os.environ.get("HP_ARREL") or (os.path.abspath(os.path.join(DIR, "..")) if os.path.exists(os.path.join(DIR, "..", "sw.js")) else "/mnt/user-data/outputs/handpulse_web")
MODE = {"pagina": 200, "recurs": 200}
class Servidor(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        cami = self.path.split("?")[0]
        if cami in ("/", "/index.html") and MODE["pagina"] != 200:
            body = ("<!doctype html><title>Error</title><h1>Error %d de prova</h1>" % MODE["pagina"]).encode()
            self.send_response(MODE["pagina"]); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        if cami == "/recurs-prova.txt":
            body = (("error %d" % MODE["recurs"]) if MODE["recurs"] != 200 else "contingut bo").encode()
            self.send_response(MODE["recurs"]); self.send_header("Content-Type", "text/plain"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        return super().do_GET()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Servidor, directory=ARREL)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % PORT
async def main():
    async with async_playwright() as p:
        mal = 0
        def ok(c, txt):
            nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 412, "height": 900}, service_workers="allow")
        await ctx.add_init_script("window.__hpTest = true; if (!localStorage.getItem('peli-directe:app')) localStorage.setItem('peli-directe:app', JSON.stringify({ v: 1, team: 'UE Sarrià', roster: [{ d: 7, n: 'Pol' }], seen: 1, guideV: 1, index: {}, current: null }));")
        pg = await ctx.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(1000)
        # l'app només el registra amb https (GitHub Pages); aquí, amb http local, es registra el mateix sw.js des de la prova
        sw = await pg.evaluate("() => Promise.race([navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(r => !!r.active), new Promise(r => setTimeout(() => r(false), 8000))]).catch(() => false)")
        await pg.reload(); await pg.wait_for_timeout(1500)
        ok(sw and await pg.evaluate("() => !!navigator.serviceWorker.controller"), "el service worker s'instal·la i controla l'app")
        copia = "() => caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.match('./index.html')).then(r => r ? r.text() : '')))).then(ts => ts.filter(Boolean).map(t => t.indexOf('id=\"home\"') >= 0 ? 'bona' : 'error'))"
        for codi in (503, 404, 500, 502, 504):
            MODE["pagina"] = codi
            t0 = time.time(); await pg.goto(URL, wait_until="domcontentloaded"); t = time.time() - t0
            await pg.wait_for_timeout(400)
            home = await pg.evaluate("() => !!document.getElementById('home') && !/Error \\d+ de prova/.test(document.body.textContent)")
            ok(home and t < 2.5, "GitHub respon %d: l'app s'obre en %.1f s amb la còpia desada (abans, es veia la pàgina d'error)" % (codi, t))
            cs = await pg.evaluate(copia)
            ok(cs and all(x == "bona" for x in cs), "la còpia desada continua sent la bona (%s)" % cs)
        MODE["pagina"] = 200
        t0 = time.time(); await pg.goto(URL, wait_until="domcontentloaded"); t = time.time() - t0
        ok(await pg.evaluate("() => !!document.getElementById('home')") and t < 2.5, "quan GitHub torna a respondre bé, s'obre en %.1f s, amb la versió d'internet" % t)
        # un altre fitxer que falla: no es guarda l'error; quan torna a anar bé, arriba el bo
        MODE["recurs"] = 503
        r1 = await pg.evaluate("() => fetch('recurs-prova.txt').then(r => r.status + ' ' + r.statusText).catch(e => 'error')")
        MODE["recurs"] = 200
        r2 = await pg.evaluate("() => fetch('recurs-prova.txt').then(r => r.text()).catch(e => 'error')")
        r3 = await pg.evaluate("() => caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.match('recurs-prova.txt')).then(r => r ? r.text() : '')))).then(ts => ts.filter(Boolean))")
        ok(r1.startswith("503") and r2 == "contingut bo" and r3 == ["contingut bo"], "un fitxer que falla (503) no es desa com a còpia; després arriba el bo i es desa aquest (%s · %s · %s)" % (r1, r2, r3))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
srv.shutdown()
