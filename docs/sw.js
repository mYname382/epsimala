// EPSIMALA — fonctionnement hors ligne et mise à jour automatique.
// À chaque publication, tools/release.py change VERSION : l'appareil télécharge la nouvelle version
// en arrière-plan et l'utilise au lancement suivant. La progression des enfants (IndexedDB) n'est jamais touchée.
const VERSION = '3.0.0-alpha.3+0add3dd8fb';
const CACHE = 'epsimala-' + VERSION;
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png',
  'audio/common.mp3', 'audio/common.idx.json', 'audio/count.idx.json', 'audio/letters.idx.json', 'audio/logic.idx.json'];
const LATER = ['audio/count.mp3', 'audio/letters.mp3', 'audio/logic.mp3'];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    await c.addAll(CORE.map(u => new Request(u, {cache: 'reload'})));
    // Les gros paquets audio : téléchargés en arrière-plan, sans bloquer l'installation
    LATER.forEach(u => c.add(new Request(u, {cache: 'reload'})).catch(() => {}));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('epsimala-') && k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(req, {ignoreSearch: true}) || (req.mode === 'navigate' ? await c.match('index.html') : null);
    if (hit) return hit;
    const res = await fetch(req);
    if (res.ok && res.type === 'basic') c.put(req, res.clone());
    return res;
  })());
});
