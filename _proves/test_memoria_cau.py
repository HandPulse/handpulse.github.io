# Memòria cau i dades mòbils (auditoria conjunta, pas 2, 16/12/2026; auditoria 3, A3 i A5; auditoria 2, F16 i F19).
# 1. El service worker no desa cap resposta opaca: ni escuts ni fotos de la federació (Chrome en comptava uns 7 MB per imatge: 84 escuts,
#    576 MB) ni el full de les lletres, que ara es demana amb permís de lectura. En activar-se, esborra el magatzem d'escuts d'abans.
# 2. Sense connexió, l'escut que el navegador no té surt amb les inicials en un cercle de color; amb connexió, la imatge.
# 3. La classificació de la federació té temps màxim, com la resta de consultes: si no respon, avís i es pot tornar a provar.
# (La comprovació de versió nova amb sw.js en lloc de l'index.html sencer és a test_actualitza.py.) Amb la versió 20261216 (1), falla.
import asyncio, os, re, json, threading, functools, http.server, socketserver
from playwright.async_api import async_playwright
DIR = os.path.dirname(os.path.abspath(__file__))
ARREL = os.environ.get("HP_ARREL") or os.path.abspath(os.path.join(DIR, ".."))
exec(open(os.path.join(DIR, 'fonts.py')).read())
class Servidor(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Servidor, directory=ARREL)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/index.html" % PORT
ESCUT = "https://resultadosbalonmano.isquad.es/images/escudos/prova_123.png"
import zlib, struct
def _png(w, h):   # una imatge PNG de veritat (un quadrat de color), com un escut petit
    raw = b"".join(b"\x00" + b"\x1c\x6e\xa4\xff" * w for _ in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")
PNG = _png(16, 16)
APP = {"v": 1, "team": "UE Sarrià", "own": "UE Sarrià", "durada": 30, "current": None, "seen": 1, "gkFixAt": "x", "guideV": 1, "diagQ": 1, "lang": "ca", "fv": 2, "fvM": 2,
       "roster": [{"d": d, "n": "Jugador %d" % d, "gk": d == 1} for d in (1, 3, 5, 7, 9, 11)], "index": {},
       "compUrl": "https://resultadosbalonmano.isquad.es/competicion.php?id=1",
       "cal": [{"casa": True, "d": "2099-01-10", "h": "10:00", "j": 5, "riv": "CH Prova", "pav": "Pavelló"}],
       "teamsFed": [{"n": "CH Prova", "id": "123", "logo": ESCUT}, {"n": "UE Sarrià", "id": "456", "logo": ""}]}
INIT = ("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + ");"
        # el que hi havia als aparells amb la versió d'abans: el magatzem d'escuts i el de la versió anterior
        " caches.open('handpulse-escuts').then(c => c.put('" + ESCUT + "', new Response('x'))); caches.open('handpulse-20261216-1').then(c => c.put('./index.html', new Response('vella'))); }")
CLOSE = "() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }"
NOUPARTIT = "() => { const b = document.createElement('button'); b.dataset.act = 'newmatch'; document.body.appendChild(b); b.click(); b.remove(); }"

async def main():
    mal = 0
    def ok(c, txt):
        nonlocal mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
    sw = open(os.path.join(ARREL, "sw.js"), encoding="utf-8").read(); html = open(os.path.join(ARREL, "index.html"), encoding="utf-8").read()
    codi = "\n".join(l.split("//")[0] for l in sw.split("\n"))   # sense els comentaris
    print("1) El service worker no desa respostes opaques:")
    ok('"opaque"' not in codi and "isquad" not in codi and "ESCUTS" not in codi, "no hi ha cap camí que desi una resposta opaca ni els escuts de la federació")
    # la safata de «Comparteix» (pas 8, 17/12/2026) no és de cap versió: es queda, perquè un partit rebut just abans d'actualitzar no es perdi
    ok(re.search(r'const CACHE = "handpulse-\d{8}-\d+"', sw) and re.search(r"k !== CACHE( && k !== SHARE)?\)", codi) and ("k !== SHARE" not in codi or re.search(r'const SHARE = "hp-[a-z]+"', sw)),
       "en activar-se, només es queda el magatzem d'aquesta versió (format «handpulse-AAAAMMDD-N») i, si n'hi ha, la safata de «Comparteix»")
    lk = re.search(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]+"([^>]*)>', html)
    ok(lk and 'crossorigin="anonymous"' in lk.group(1), "el full de les lletres es demana amb permís de lectura (es desa a la mida real)")
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 412, "height": 900}, service_workers="allow")
        await ctx.add_init_script(INIT)
        escut = {"bo": True, "n": 0}
        async def r_escut(rt):
            escut["n"] += 1
            if escut["bo"]: await rt.fulfill(status=200, content_type="image/png", body=PNG)   # sense capçaleres CORS, com la federació
            else: await rt.abort("internetdisconnected")
        await ctx.route("https://*.isquad.es/images/**", r_escut)
        aguanta = asyncio.Event()
        async def r_lliga(rt):   # la federació no respon: la petició es queda esperant fins al final de la prova
            try:
                await aguanta.wait(); await rt.abort()
            except BaseException: pass
        await ctx.route("https://script.google.com/**", r_lliga)
        await ctx.route(re.compile(r"https://(fonts\.googleapis\.com|fonts\.gstatic\.com|docs\.google\.com|www\.google\.com)/.*"), lambda rt: rt.abort())
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(1200)
        abans = await pg.evaluate("() => caches.keys()")
        # l'app només el registra amb https (GitHub Pages); aquí, amb http local, es registra el mateix sw.js des de la prova
        act = await pg.evaluate("() => Promise.race([navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(r => !!r.active), new Promise(r => setTimeout(() => r(false), 8000))]).catch(() => false)")
        await pg.reload(); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(1500)
        ks = await pg.evaluate("() => caches.keys()")
        cache = re.search(r'const CACHE = "([^"]+)"', sw).group(1)
        ok(act and "handpulse-escuts" in abans and ks == [cache], "en activar-se, esborra els escuts desats d'abans i la versió anterior (abans: %s · ara: %s)" % (sorted(abans), ks))
        # amb connexió: l'escut del rival es veu (imatge) i no es desa enlloc de la memòria de l'app
        await pg.evaluate(CLOSE); await pg.evaluate(NOUPARTIT); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("() => { const i = document.querySelector('#nfsum img.crest.fxc'); return { img: !!i, w: i ? i.naturalWidth : 0 }; }")
        desat = await pg.evaluate("(u) => caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.keys()).then(rs => rs.map(q => q.url))))).then(ll => [].concat(...ll).filter(x => x.indexOf('isquad') >= 0))", ESCUT)
        ok(r["img"] and r["w"] > 0 and escut["n"] >= 1, "amb connexió, l'escut del rival es veu (%s)" % r)
        ok(desat == [], "i no queda desat a la memòria de l'app (%s)" % (desat or "res"))
        # sense connexió (l'escut no arriba): les inicials en un cercle de color
        # (un escut que el navegador no ha vist mai: una altra adreça, i la xarxa no el porta)
        escut["bo"] = False
        await pg.evaluate(CLOSE); await pg.evaluate("(u) => { window.__peli.app.teamsFed[0].logo = u; }", ESCUT.replace(".png", "_2.png"))
        await pg.evaluate(NOUPARTIT); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => { const t = [...document.querySelectorAll('#nfsum .fxt')]; const riv = t.find(x => (x.textContent || '').indexOf('CH Prova') >= 0);
          const bd = riv && riv.querySelector('.crest.badge.fxc'); return { badge: bd ? bd.textContent : '', img: riv ? !!riv.querySelector('img.crest') : null, fons: bd ? bd.style.background : '' }; }""")
        ok(r["badge"] == "CP" and r["img"] is False and bool(r["fons"]), "sense connexió, l'escut del rival surt com les inicials en un cercle de color (%s)" % r)
        # la classificació de la federació, quan no respon: temps màxim, avís i es pot tornar a provar
        await pg.evaluate(CLOSE)
        t = await pg.evaluate("() => !!(window.__peli && window.__peli.LG_TEMPS)")
        await pg.evaluate("() => { if (window.__peli.LG_TEMPS) window.__peli.LG_TEMPS.def = 1500; window.__peli.leagueFetch(true, false); }")
        b1 = await pg.evaluate("() => window.__peli.lg.busy")
        await pg.wait_for_timeout(2600)
        r = await pg.evaluate("() => ({ busy: window.__peli.lg.busy, err: window.__peli.lg.err || '', toast: (document.getElementById('toast') || {}).textContent || '' })")
        ok(t and b1 and not r["busy"] and r["err"], "la classificació no queda esperant: després del temps màxim, avís (%s) i es pot tornar a provar" % (r["err"][:70] or "encara espera"))
        ok(not errs, "sense errors (%s)" % (errs or "cap"))
        aguanta.set(); await pg.wait_for_timeout(300)
        await b.close()
    print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))

asyncio.run(main())
srv.shutdown()
