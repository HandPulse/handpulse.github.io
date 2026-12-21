# PDF a l'iPad (Safari) i a Chrome: cada pàgina amb la capçalera i el logo. El Safari no repeteix res a les pàgines on continua
# una secció que no hi cap: abans d'imprimir, l'app parteix les seccions massa altes. Aquí es comprova, amb els estils d'impressió
# i a la mida de la pàgina amb què l'app ha mesurat, que cada secció cap en una pàgina A4 i que totes porten el logo:
#  - iPad: 515 × 705 punts útils × 1,25 = 644 × 881 px (si hi ha taules més amples, la pàgina s'eixampla en proporció)
#  - Chrome: 192 × 279 mm = 726 × 1054 px (ídem)
# Informes: el del partit, la fitxa del rival (amb la plantilla de la federació, que comença pàgina) i la fitxa d'un jugador i d'un porter.
import os, shutil
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, random, re, subprocess, sys
from playwright.async_api import async_playwright
exec(open(os.path.join(DIR, 'fonts.py')).read())
exec(open(os.path.join(DIR, 'perf_mobil.py')).read().split("CLICK = ")[0].split("FITX = ")[1].split("\n", 1)[1])
REAL = {"ipad": (644, 881), "chrome": (726, 1054)}
PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
FED = {"rival p01": {"eq": [{"n": "Jugadora Federada %d" % k, "f": PNG, "t": ""} for k in range(1, 19)], "ps": [[k, "Jugadora Federada %d" % k] for k in range(1, 19)]}}
SECS = """() => { const P = document.getElementById('print'); return { pg: P.getAttribute('data-pg'), secs: [...P.querySelectorAll(':scope > .pp')].map(s => { const r = s.getBoundingClientRect();
  const b = [...s.querySelectorAll('*')].reduce((m, e) => Math.max(m, e.getBoundingClientRect().bottom), r.bottom);
  return { h: Math.round(b - r.top), t: ((s.querySelector('.ptitle, .fxh b') || {}).textContent || '').trim(), logo: !!s.querySelector('.plogo') }; }) }; }"""
async def obre(pg, que):
    await pg.evaluate("() => { window.print = () => {}; const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); }")
    if que == "partit":
        await pg.evaluate("() => document.querySelector(\"[data-act='report']\").click()"); await pg.wait_for_timeout(500)
        await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()")
    else:
        await pg.evaluate("() => document.querySelector(\"#home [data-act='seasonrep']\").click()"); await pg.wait_for_timeout(600)
        if que == "rival":
            await pg.evaluate("() => { const s = document.getElementById('repsel'); const o = [...s.options].find(o => /^RIV:/.test(o.value)); s.value = o.value; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(800)
            await pg.evaluate("() => document.querySelector(\"#rep [data-act='rprint']\").click()")
        else:
            await pg.evaluate("(d) => { const s = document.getElementById('repjug'); s.value = d; s.dispatchEvent(new Event('change', { bubbles: true })); }", que.split(":")[1]); await pg.wait_for_timeout(800)
            await pg.evaluate("() => document.querySelector(\"#rep [data-act='pprint']\").click()")
    await pg.wait_for_timeout(1200)
async def main():
    async with async_playwright() as p:
        mal = 0
        b = await p.chromium.launch()
        for mode in ("ipad", "chrome"):
            print(mode + ":")
            for que, nom in (("partit", "informe del partit"), ("rival", "fitxa del rival (amb fotos)"), ("fitxa:2", "fitxa del jugador 2"), ("fitxa:1", "fitxa del porter 1")):
                ctx = await b.new_context(viewport={"width": 1024, "height": 748}); await ctx.add_init_script(INIT.replace('"seen": 1', '"seen": 1, "guideV": 1'))
                await ctx.add_init_script("(() => { try { const k = 'peli-directe:app'; const a = JSON.parse(localStorage.getItem(k)); if (a && !a.rivalFed) { a.rivalFed = " + json.dumps(FED) + "; localStorage.setItem(k, JSON.stringify(a)); } } catch (e) {} })();")
                pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
                await pg.goto(HP_URL); await pg.add_style_tag(content=CSS); await pg.wait_for_timeout(700)
                if mode == "ipad": await pg.evaluate("() => document.documentElement.classList.add('ios')")
                await obre(pg, que)
                pgm = await pg.evaluate("() => document.getElementById('print').getAttribute('data-pg')")
                if not pgm:
                    print("   ✗ %s: no s'ha mesurat (errors: %s)" % (nom, errs or "cap")); mal += 1; await ctx.close(); continue
                W, H = map(int, pgm.split("x")); W0, H0 = REAL[mode]; Hp = H0 * W / W0
                await pg.set_viewport_size({"width": W, "height": 1000}); await pg.emulate_media(media="print"); await pg.wait_for_timeout(400)
                d = await pg.evaluate(SECS)
                alts = [s for s in d["secs"] if s["h"] > Hp]; sense = [s for s in d["secs"] if not s["logo"]]
                tits = [s["t"] for s in d["secs"]]
                # les seccions partides porten el número: «… (1/2)», «… (2/2)»
                num = all(re.search(r"\(\d+/\d+\)$", t) for i, t in enumerate(tits) if t and ((i + 1 < len(tits) and tits[i + 1] == t) or (i and tits[i - 1] == t)))
                c = not alts and not sense and not errs and num
                if not num: print("      títols:", tits)
                mal += 0 if c else 1
                print("   %s %s: %d pàgines (mesura %dx%d, pàgina %dx%d) · massa altes: %s · sense logo: %s · errors: %s" % ("✓" if c else "✗", nom, len(d["secs"]), W, H, W, Hp,
                      [(s["t"], s["h"]) for s in alts] or "cap", [s["t"] for s in sense] or "cap", errs or "cap"))
                # el PDF de debò (Chrome): totes les pàgines amb el logo
                if shutil.which("pdfinfo") and que in ("partit", "rival"):
                    f = "/tmp/pdf_ipad_%s_%s.pdf" % (mode, que)
                    open(f, "wb").write(await pg.pdf(format="A4", print_background=True, prefer_css_page_size=False))
                    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f], capture_output=True, text=True).stdout).group(1))
                    sl = [k for k in range(1, n + 1) if not re.search(r"Hand\s*Pulse", subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), "-layout", f, "-"], capture_output=True, text=True).stdout)]
                    mal += 1 if sl else 0
                    print("      %s PDF: %d pàgines · sense logo: %s" % ("✓" if not sl else "✗", n, sl or "cap"))
                await ctx.close()
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
