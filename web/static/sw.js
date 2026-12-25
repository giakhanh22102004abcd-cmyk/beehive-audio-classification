// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-a13dc74ab203';
const FILES = ["./", "app.js?v=c8d73d52b6", "field.js?v=93028523ec", "field.css?v=b4e6fd1e4e", "engine.js?v=735af51c27", "engine-worker.js?v=16c428e0df", "model/nghe-to.bin?v=01ded20302", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=cf6c95a03c", "hive/comb.webp?v=cf6c95a03c", "hive/comb_n.webp?v=cf6c95a03c", "hive/end.webp?v=cf6c95a03c", "hive/hive.glb?v=cf6c95a03c", "hive/hive.json?v=cf6c95a03c", "hive/hive3d.js?v=cf6c95a03c", "hive/light.webp?v=cf6c95a03c", "hive/lock.webp?v=cf6c95a03c", "hive/poster.webp?v=cf6c95a03c", "hive/step-1.webp?v=cf6c95a03c", "hive/step-2.webp?v=cf6c95a03c", "hive/step-3.webp?v=cf6c95a03c", "hive/wing.webp?v=cf6c95a03c", "hive/wood.webp?v=cf6c95a03c", "hive/wood_n.webp?v=cf6c95a03c", "hive/yard.webp?v=cf6c95a03c", "img/first-spectrogram.png", "assets/system.css", "assets/system.js", "assets/ui/base.css", "assets/ui/cards.css", "assets/ui/window/fragment.css", "assets/motion/motion.css", "assets/motion/motion.js", "assets/layout/layout.css", "assets/layout/layout.js", "assets/icons/icon.css", "assets/fonts/epilogue-latin-ext-wght-normal.woff2", "assets/fonts/epilogue-latin-wght-normal.woff2", "assets/fonts/epilogue-vietnamese-wght-normal.woff2", "assets/fonts/fonts.css", "assets/fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "assets/fonts/jetbrains-mono-latin-wght-normal.woff2", "assets/fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "assets/moments/lib.js", "assets/moments/moments.js", "assets/moments/pinned-chapters/meta.json", "assets/moments/pinned-chapters/moment.css", "assets/moments/pinned-chapters/moment.js", "assets/moments/counter-rolls/meta.json", "assets/moments/counter-rolls/moment.css", "assets/moments/counter-rolls/moment.js"];

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const box = await caches.open(NAME);
    for (let i = 0; i < FILES.length; i += 6) await Promise.all(FILES.slice(i, i + 6).map((f) => box.add(new Request(f, { cache: 'reload' }))));   // a few at a time: a weak line finishes them
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('nghe-to-') && k !== NAME) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || e.request.headers.has('range') || e.request.destination === 'audio') return;
  const kept = (how) => caches.match(e.request.mode === 'navigate' ? './' : e.request, { cacheName: NAME, ...how });
  if (e.request.mode === 'navigate') {   // the newest page when the line answers within four seconds, the kept one when it does not
    e.respondWith((async () => {
      const page = await kept(), net = fetch(e.request);
      if (!page) return net;
      net.catch(() => {});
      return Promise.race([net.catch(() => page), new Promise((r) => { setTimeout(() => r(page), 4000); })]);
    })());
    return;
  }
  // code and model are asked for with their version, so an older kept copy never answers for a newer page
  e.respondWith((async () => (await kept()) || fetch(e.request).catch(async () => (await kept({ ignoreSearch: true })) || Response.error()))());
});

// a tap on a reminder opens today's list
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const to = e.notification.data?.url || './#hom-nay';
  e.waitUntil((async () => {
    for (const c of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) if ('focus' in c) { await c.focus(); return c.navigate?.(to); }
    return self.clients.openWindow(to);
  })());
});
