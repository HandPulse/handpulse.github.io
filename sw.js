// HandPulse: funcionament sense connexió i partits rebuts des de «Comparteix» d'Android (versió 20261217).
// En publicar una versió nova, canvia CACHE perquè els aparells la descarreguin. L'app també mira aquest número per saber si n'hi ha
// una de nova (és un fitxer petit: així no ha de baixar l'index.html sencer). Format: «handpulse-AAAAMMDD-N» (data i número de versió).
const CACHE = "handpulse-20261223-1";
// Partits rebuts des de «Comparteix» d'Android (pas 8 de l'auditoria, 17/12/2026). Amb l'app instal·lada des de Chrome, HandPulse surt a
// la llista «Comparteix» per als fitxers de partit (manifest.webmanifest: share_target). Android hi envia els fitxers per POST a
// ./comparteix: es desen aquí, cada un amb l'hora a l'adreça, i s'obre l'app amb ?comparteix=1. L'app els llegeix i esborra el magatzem.
// Aquest magatzem no és de cap versió: no s'esborra en canviar de versió (si no, un partit rebut just abans es perdria).
const SHARE = "hp-comparteix";
const SHARE_MAX = 20, SHARE_MIDA = 20 * 1024 * 1024;   // fins a 20 fitxers de 20 MB cada vegada (un partit en fa pocs centenars de kB)
// Escuts i fotos de la federació (pas 2 de l'auditoria, 16/12/2026): ja no es desen aquí. Arriben d'un altre lloc web sense permís per
// llegir-los («respostes opaques») i Chrome compta cadascun com uns 7 MB: 84 escuts sumaven 576 MB. Ara els guarda el navegador a la
// seva memòria de sempre; si sense connexió no hi són, l'app hi posa les inicials. El magatzem d'abans («handpulse-escuts») s'esborra.
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-maskable-512.png"];
self.addEventListener("install", e => {
  // En instal·lar, sempre fitxers nous de GitHub, mai còpies velles del navegador.
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  // tot el que no és d'aquesta versió fora: les versions d'abans i els escuts desats com a respostes opaques
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== SHARE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
// només compta l'última vegada que s'ha compartit; si no arriba cap fitxer, l'app ho diu
async function rebut(req) {
  try {
    const fd = await req.formData();
    const fitxers = fd.getAll("fitxers").filter(f => f && typeof f === "object" && f.size > 0).slice(0, SHARE_MAX);
    await caches.delete(SHARE);
    const c = await caches.open(SHARE), ara = Date.now();
    for (let i = 0; i < fitxers.length; i++) {
      if (fitxers[i].size > SHARE_MIDA) continue;
      await c.put(new Request("./comparteix/" + ara + "-" + i), new Response(fitxers[i], { headers: { "Content-Type": "application/json" } }));
    }
  } catch (err) {}
  return Response.redirect(new URL("./?comparteix=1", self.registration.scope).href, 303);
}
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method === "POST") {
    const url = new URL(req.url);
    if (url.origin === self.location.origin && url.pathname === new URL("./comparteix", self.registration.scope).pathname) e.respondWith(rebut(req));
    return;
  }
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) {
    // La comprovació de versió nova sempre va a la xarxa, mai a la còpia desada.
    if (url.searchParams.has("hpchk")) return;
    // Primer la xarxa per a la pàgina, preguntant sempre a GitHub si ha canviat (així s'actualitza a l'instant).
    // Però si en 3 segons no ha arribat (un pavelló amb poca cobertura), s'obre la còpia desada a l'instant, i la
    // descàrrega continua per darrere i deixa la versió nova per a la propera vegada. Sense connexió, la còpia desada.
    // Si GitHub respon amb un error (per exemple, 503 o 404), també la còpia desada; la resposta d'error, només si no n'hi ha cap.
    if (req.mode === "navigate") {
      const net = fetch(new Request(req.url, { cache: "no-cache", credentials: "same-origin" })).then(res => {
        if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put("./index.html", cp)); }
        return res;
      });
      e.respondWith(new Promise(resolve => {
        let done = false;
        const fromCache = () => caches.match("./index.html").then(hit => { if (!done && hit) { done = true; resolve(hit); } return hit; });
        const timer = setTimeout(fromCache, 3000);
        net.then(res => {
          if (done) return;
          clearTimeout(timer);
          if (res.ok) { done = true; resolve(res); return; }
          caches.match("./index.html").then(hit => { if (!done) { done = true; resolve(hit || res); } });
        },
          () => { clearTimeout(timer); fromCache().then(hit => { if (!done) { done = true; resolve(hit || Response.error()); } }); });
      }));
      e.waitUntil(net.then(() => {}, () => {}));
      return;
    }
    // les icones i el manifest: la còpia desada; si no n'hi ha, de la xarxa (i es desa només si ha arribat bé, mai un error)
    e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(req, cp)); }
      return res;
    })));
  } else if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") {
    // les lletres: l'app les demana amb permís de lectura (crossorigin), i només es desen si han arribat bé (mai una resposta opaca)
    e.respondWith(caches.open(CACHE).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) c.put(req, res.clone());
      return res;
    }).catch(() => hit || Response.error()))));
  }
});
