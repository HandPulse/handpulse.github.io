# Balanç dels porters (nostres i del rival): el dels jugadors, més les aturades i menys els gols rebuts; la porteria buida no compta
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
ROSTER = [{"d": 12, "n": "Porter Dotze", "gk": True}, {"d": 79, "n": "Porter Setanta", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9)]
acts = []; i = 0
for k in range(84):
    i += 1; gk = 12 if k % 3 else 79
    acts.append({"i": i, "t": 20 * i, "p": 1 + (i > 42), "e": "R", "d": 6 + k % 5, "a": "G" if k % 3 == 0 else "A", "k": None, "z": ["9C", "6C", "9E", "6D", "EE"][k % 5], "g": 1 + k % 9, "s": None, "gk": gk, "rgk": 16})
for k in range(30):
    i += 1; acts.append({"i": i, "t": 20 * i, "p": 1 + (k > 14), "e": "N", "d": [3, 5, 7, 9][k % 4], "a": "G" if k % 2 else "A", "k": None, "z": "9C", "g": 1 + k % 9, "s": None, "gk": 12, "rgk": 16})
M = {"id": "P01", "rival": "CH Prova", "date": "2026-11-29", "durada": 30, "part": 2, "clock": {"acc": 3600, "start": None}, "gk": 12, "rgk": 16, "rivals": [{"d": 16, "n": "Porter Rival", "gk": True}], "acts": acts, "seq": i, "squad": [12, 79, 3, 5, 7, 9], "upd": 1}
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {"P01": {"rival": "CH Prova", "n": i, "upd": 1, "sc": [15, 28], "date": "2026-11-29", "done": True}}, "guideV": 1}
LLEGEIX = """() => { const out = {}; document.querySelectorAll('#rep .repcard').forEach(c => { const h = (c.querySelector('h3') || {}).textContent || ''; if (!/^Porters/.test(h)) return;
  [...c.querySelectorAll('tr')].slice(1).forEach(tr => { const td = [...tr.children].map(x => x.textContent.trim()); out[h + '|' + (tr.children[0].colSpan > 1 ? td[0] : td.slice(0, 2).join(' ').trim())] = td[td.length - 1]; }); }); return out; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1366, "height": 900})
        await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); localStorage.setItem('peli-directe:m:P01', " + json.dumps(json.dumps(M)) + "); }")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(600)
        await pg.evaluate("() => { const c = document.querySelector(\"#ov [data-act='close']\"); if (c && !document.getElementById('ov').hidden) c.click(); document.querySelector(\"#home [data-act='seasonrep']\").click(); }"); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const s = [...document.querySelectorAll('#rep select')].find(x => [...x.options].some(o => o.value === 'P01')); s.value = 'P01'; s.dispatchEvent(new Event('change', { bubbles: true })); }"); await pg.wait_for_timeout(500)
        await pg.evaluate("() => { const x = [...document.querySelectorAll(\"#rep [data-act='rtab']\")].find(e => e.getAttribute('data-v') === 'porters'); if (x) x.click(); }"); await pg.wait_for_timeout(400)
        r = await pg.evaluate(LLEGEIX)
        esp = {"Porters|12 Porter Dotze": "+56", "Porters|79 Porter Setanta": "-28", "Porters|0 Porteria buida": "", "Porters|Total": "+28", "Porters del rival|16 Porter Rival": "0", "Porters del rival|Total": "0"}
        mal = [k + ": " + repr(r.get(k)) + " en lloc de " + repr(v) for k, v in esp.items() if r.get(k) != v]
        print("%s balanç dels porters · %s · errors: %s" % ("✗" if mal or errs else "✓", mal or "tots els valors correctes", errs or "cap"))
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal and not errs else "problemes"))
asyncio.run(main())
