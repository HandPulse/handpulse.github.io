# Dades de prova compartides: una temporada de 8 partits (resultats coneguts), amb escut propi i un rival amb escut
# Fa servir: exec(open(os.path.join(DIR, 'dades_temporada.py')).read())
import json, base64, zlib, struct
ROSTER = [{"d": 1, "n": "Porter Únic", "gk": True}] + [{"d": d, "n": "Jugador " + str(d), "gk": False} for d in (3, 5, 7, 9, 11)]
GN = [28, 22, 20, 31, 27, 25, 30, 18]; GR = [24, 25, 20, 30, 19, 25, 21, 26]
RIV = ["BM Granollers", "CH Sant Esteve", "UE Sant Martí", "CH La Roca", "CB Montcada", "BM Sant Joan Despí", "AE Les Franqueses", "CH Palautordera"]
SC = [3, 5, 7, 9, 11]
def _png(w, h, rgb):   # un PNG senzill (un escut de color) per provar els escuts de la imatge
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")).decode()
def match(n):
    h1, h2 = [], []
    def A(e, d, a, p, **kw):
        x = {"e": e, "d": d, "a": a, "p": p, "k": None, "z": "9C" if a in ("G", "A", "F", "P") else None, "g": 5 if a in ("G", "A") else None, "s": None, "gk": 1, "rgk": 16}
        x.update(kw); (h1 if p == 1 else h2).append(x)
    for k in range(GN[n]): A("N", SC[(k + n) % 5], "G", 1 if k < GN[n] // 2 + 1 else 2)
    for k in range(10): A("N", SC[(k * 2 + n) % 5], "A" if k < 7 else "F", 1 + k % 2)
    for k in range(GR[n]): A("R", 4 + k % 5, "G", 1 if k < GR[n] // 2 else 2)
    for k in range(9): A("R", 4 + k % 5, "A", 1 + k % 2)
    for k in range(6 + n % 3): A("N", SC[k % 5], "PER", 1 + k % 2, k="PS", z=None)
    for k in range(2 + n % 2): A("N", SC[(k + 1) % 5], "2M", 1 + k % 2, z=None)
    for k in range(3): A("R", 4 + k, "2M", 1 + k % 2, z=None)
    acts = []
    for p, L in ((1, h1), (2, h2)):
        for j, x in enumerate(L): x["t"] = (p - 1) * 1800 + 10 + 20 * j; acts.append(x)
    for i, x in enumerate(acts): x["i"] = i + 1
    return {"id": "P0%d" % (n + 1), "rival": RIV[n], "date": "2026-09-%02d" % (6 + 7 * n) if n < 4 else "2026-10-%02d" % (4 + 7 * (n - 4)), "durada": 30, "part": 2,
            "clock": {"acc": 3600, "start": None}, "gk": 1, "rgk": 16, "rivals": [], "acts": acts, "seq": len(acts), "squad": [1, 3, 5, 7, 9, 11],
            "comp": "Lliga Catalana", "jor": str(n + 1), "lloc": "Casa" if n % 2 == 0 else "Fora", "upd": 1, "done": True}
MS = [match(n) for n in range(8)]
IDX = {mm["id"]: {"rival": mm["rival"], "n": len(mm["acts"]), "upd": 1, "sc": [GN[k], GR[k]], "date": mm["date"], "comp": mm["comp"], "jor": mm["jor"], "lloc": mm["lloc"], "done": True, "tr": 0}
       for k, mm in enumerate(MS)}
CREST = _png(40, 48, (190, 30, 45))
def app_json(lang="ca", **kw):
    a = {"v": 1, "team": "UE Sarrià", "cat": "Infantil Masculí", "durada": 30, "current": None, "roster": ROSTER, "seen": 1, "gkFixAt": "x", "index": IDX, "guideV": 1, "lang": lang,
         "crest": CREST, "crests": {"ch sant esteve": _png(32, 32, (20, 90, 160))}}
    a.update(kw); return a
def init_script(lang="ca", extra="", **kw):
    return ("window.__hpTest = true; window.print = () => {}; " + extra + " if (!sessionStorage.getItem('ini')) { sessionStorage.setItem('ini', '1'); localStorage.setItem('peli-directe:app', " +
            json.dumps(json.dumps(app_json(lang, **kw))) + "); " + "".join("localStorage.setItem('peli-directe:m:" + mm["id"] + "', " + json.dumps(json.dumps(mm)) + "); " for mm in MS) + "}")
# els gols de cada jugador (per comprovar les comparacions)
def goals_of(d, ids=None):
    return sum(1 for mm in MS if ids is None or mm["id"] in ids for x in mm["acts"] if x["e"] == "N" and x["d"] == d and x["a"] == "G")
def per_of(d, ids=None):
    return sum(1 for mm in MS if ids is None or mm["id"] in ids for x in mm["acts"] if x["e"] == "N" and x["d"] == d and x["a"] == "PER")
