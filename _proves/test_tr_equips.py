# Informe d'un entrenament separat per equips (jugadors i porters de cada equip)
import os
DIR = os.path.dirname(os.path.abspath(__file__))
HP_URL = os.environ.get("HP_URL", "http://127.0.0.1:8765/index.html")   # l'app, servida per web com a GitHub Pages
import asyncio, json, re, sys
from playwright.async_api import async_playwright
FITX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "index.html")
ROSTER = [{"d": d, "n": "J" + str(d), "gk": d in (1, 12)} for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12)]
APP = {"v": 1, "team": "UE Sarrià", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": {}, "guideV": 99}
T = "(s) => { const e = [...document.querySelectorAll(s)].find(x => { const r = x.getBoundingClientRect(); return r.width && r.height; }) || document.querySelector(s); if (!e) return false; e.dispatchEvent(new MouseEvent('click', { bubbles: true })); return true; }"

TAB = "(v) => { const x = [...document.querySelectorAll('#rep [data-act=rtab]')].find(e => e.getAttribute('data-v') === v); if (x) x.click(); }"
SECC = "() => [...document.querySelectorAll('#rep .trteam')].map(t => ({ n: (t.querySelector('h2') || {}).textContent, j: ['J2', 'J5'].filter(n => t.innerText.includes(n)), taules: t.querySelectorAll('table').length, gk: !!t.querySelector('.gkcmp'), mapes: t.querySelectorAll('svg').length, cards: t.querySelectorAll('.repcard').length }))"
async def main():
    async with async_playwright() as p:
        mal = 0
        b = await p.chromium.launch(); ctx = await b.new_context(**p.devices["iPad Pro 11"])
        await ctx.add_init_script("window.__hpTest = true; if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " + json.dumps(json.dumps(APP)) + "); }")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(HP_URL); await pg.wait_for_timeout(700)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=close]'); if (c) c.click(); }")
        await pg.evaluate(T, '#home [data-act="trnew"]'); await pg.wait_for_timeout(200)
        await pg.evaluate(T, '[data-act="sqall"]'); await pg.evaluate(T, '[data-act="trstart"]'); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const c = document.querySelector('#ov [data-act=trok]') || document.querySelector('#ov [data-act=close]'); if (c) c.click(); }"); await pg.wait_for_timeout(400)
        for sel in ('#qui [data-act="player"][data-v="2"]', '[data-act="rplayer"][data-v="5"]'):
            await pg.evaluate(T, sel); await pg.evaluate(T, '[data-act="ptype"][data-v="LL"]'); await pg.evaluate(T, '[data-act="zone"][data-v="9C"]'); await pg.evaluate(T, '[data-act="gres"][data-v="G:5"]'); await pg.wait_for_timeout(250)
        await pg.evaluate(T, '[data-act="report"]'); await pg.wait_for_timeout(700)
        for tab in ("jugadors", "porters", "mapes", "resum"):
            await pg.evaluate(TAB, tab); await pg.wait_for_timeout(400)
            r = await pg.evaluate(SECC)
            ok = len(r) == 2 and r[0]["n"] == "Equip A" and r[1]["n"] == "Equip B" and (tab == "porters" and r[0]["gk"] and r[1]["gk"] or tab == "jugadors" and r[0]["j"] == ["J2"] and r[1]["j"] == ["J5"] or tab == "mapes" and r[0]["mapes"] >= 2 and r[1]["mapes"] >= 2 or tab == "resum" and r[0]["cards"] >= 2 and r[1]["cards"] >= 2); mal += 0 if ok else 1
            print("%s %-8s %s" % ("✓" if ok else "✗", tab, r))
        await pg.evaluate("() => { window.print = () => {}; const x = document.querySelector('#rep [data-act=print], #rep [data-act=pdf], [data-act=rprint]'); if (x) x.click(); }"); await pg.wait_for_timeout(1200)
        await pg.emulate_media(media="print")
        tits = await pg.evaluate("() => [...document.querySelectorAll('#print section.pp')].map(x => ((x.querySelector('.ptitle') || {}).textContent || ''))")
        # des del 7/12/2026, una secció que no cap en una pàgina es parteix en pàgines numerades «(1/2)», «(2/2)», totes amb la capçalera i el logo
        # (passa segons les lletres i l'aparell): les pàgines d'una mateixa secció compten com una sola
        pags, numerades = [], True
        for t in tits:
            b0 = t.split(':')[0]
            if pags and pags[-1] == b0: numerades = numerades and bool(re.search(r"\(\d+/\d+\)$", t)); continue
            pags.append(b0)
        ok = pags == ["Resum", "Equip A · Jugadors i porters", "Equip A · Mapes", "Equip B · Jugadors i porters", "Equip B · Mapes"] and numerades; mal += 0 if ok else 1
        print("%s PDF      %s%s" % ("✓" if ok else "✗", pags, " · %d pàgines" % len(tits) if len(tits) != len(pags) else ""))
        if errs: mal += 1; print("   errors:", errs)
        await b.close()
        print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
asyncio.run(main())
