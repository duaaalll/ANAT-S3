const CACHE = 'anat-s3-offline-v1';
const CORE = ['./', './index.html', './sync-v2.js', './firebase-applet-config.json', './manifest.json', './icon.svg', './apple-touch-icon.png', './favicon-32.png', './offline-assets.json'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => Promise.all(CORE.map((u) => fetch(new Request(u, { cache: 'reload' })).then((r) => { if (r && r.ok) return c.put(u, r); }).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.endsWith('/version.json')) return;

  // Page, sync.js et fichiers JSON de config : réseau d'abord (mises à jour immédiates), puis cache hors-ligne
  const netFirst =
    req.mode === 'navigate' ||
    url.pathname.endsWith('/') ||
    url.pathname.endsWith('/index.html') ||
    url.pathname.endsWith('/sync-v2.js') ||
    url.pathname.endsWith('/firebase-applet-config.json') ||
    url.pathname.endsWith('/offline-assets.json');

  if (netFirst) {
    const key = (req.mode === 'navigate' || url.pathname.endsWith('/')) ? './index.html' : req;
    e.respondWith(
      fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const cp = res.clone();
            caches.open(CACHE).then((c) => c.put(key, cp));
          }
          return res;
        })
        .catch(() => caches.match(key, { ignoreSearch: true }).then((r) => r || caches.match('./index.html') || caches.match('./')))
    );
    return;
  }

  // Images, modèles 3D, JS : cache d'abord, puis réseau (et mise en cache auto)
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      if (cached) return cached;
      return fetch(req).then((res) => {
        if (res && res.ok) {
          const cp = res.clone();
          caches.open(CACHE).then((c) => c.put(req, cp));
        }
        return res;
      });
    })
  );
});
