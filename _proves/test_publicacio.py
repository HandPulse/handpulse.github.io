# Publicació només amb les proves en verd (auditoria conjunta, pas 3; auditoria 3, A2). Comprova el fitxer de GitHub Actions:
# la feina que publica la web espera que acabin bé totes les proves, només publica la branca main, no publica la carpeta de proves
# ni la configuració de GitHub, i té els permisos per publicar a Pages. Amb el proves.yml d'abans (sense publicació), falla.
import os, re
DIR = os.path.dirname(os.path.abspath(__file__))
YML = os.path.join(DIR, "..", ".github", "workflows", "proves.yml")
mal = 0
def ok(c, txt):
    global mal; mal += 0 if c else 1; print("   %s %s" % ("✓" if c else "✗", txt), flush=True)
t = open(YML, encoding="utf-8").read() if os.path.exists(YML) else ""
ok(bool(t), "hi ha el fitxer .github/workflows/proves.yml")
def feina(nom):   # el text d'una feina (de «  nom:» fins a la següent feina o el final)
    m = re.search(r"^  %s:\n((?:    .*\n|\s*\n)*)" % re.escape(nom), t + "\n", re.M)
    return m.group(1) if m else ""
pv, pb = feina("proves"), feina("publica")
ok("python _proves/executa.py" in pv, "la feina «proves» passa totes les proves (executa.py)")
ok("actions/upload-pages-artifact@" in pv and pv.index("actions/upload-pages-artifact@") > pv.index("python _proves/executa.py"),
   "la web es prepara per publicar només després de les proves")
ok("git archive --format=tar HEAD" in pv and "':(exclude)_proves'" in pv and "':(exclude).github'" in pv,
   "a la web només hi van els fitxers del repositori, sense les proves ni la configuració de GitHub")
ok(re.search(r"^\s+needs: proves\s*$", pb, re.M) is not None, "la feina «publica» espera que «proves» acabi bé (needs: proves)")
ok("github.ref == 'refs/heads/main'" in pb, "només es publica la branca main")
ok("actions/deploy-pages@" in pb and "pages: write" in pb and "id-token: write" in pb and "name: github-pages" in pb,
   "publica a GitHub Pages amb els permisos que calen (pages: write, id-token: write) i l'entorn github-pages")
ok("continue-on-error" not in t and "if: always()" not in t and "if: ${{ always() }}" not in t, "cap pas es pot saltar un error de les proves")
print("RESUM: %s" % ("tot correcte" if not mal else "%d problemes" % mal))
