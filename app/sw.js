// Apre l'app anche senza rete: prima prova online (massimo 3 secondi), poi usa la copia salvata
const CACHE = 'allenamento-2';
const BASE = ["./", "manifest.json", "icona.svg", "icona-192.png", "icona-512.png", "voce/c1.wav", "voce/c2.wav", "voce/c3.wav", "voce/c4.wav", "voce/c5.wav", "voce/c6.wav", "voce/c7.wav", "voce/c8.wav", "voce/cinque.wav", "voce/costante.wav", "voce/defatica.wav", "voce/due.wav", "voce/f1.wav", "voce/f2.wav", "voce/f3.wav", "voce/f4.wav", "voce/f5.wav", "voce/f6.wav", "voce/finito.wav", "voce/meta.wav", "voce/r1.wav", "voce/r2.wav", "voce/r3.wav", "voce/recupera.wav", "voce/ricomincia.wav", "voce/tre.wav", "voce/ultimo.wav", "voce/uno.wav", "voce/veloce.wav", "voce/via.wav"];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(BASE)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== CACHE).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || url.pathname.includes('/api/')) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const net = fetch(e.request).then(r => { if (r.ok && r.status === 200) cache.put(e.request, r.clone()); return r; });
    net.catch(() => {});
    const saved = await cache.match(e.request, { ignoreSearch:true });
    if (!saved) return net;
    return Promise.race([net, new Promise(ok => setTimeout(ok, 3000, saved))]).catch(() => saved);
  })());
});
