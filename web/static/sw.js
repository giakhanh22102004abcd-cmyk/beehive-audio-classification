// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-06b42ad47f57';
const FILES = ["./", "app.js?v=503cd6477b", "field.js?v=45e0ba39a5", "field.css?v=4ff57c8cb4", "engine.js?v=735af51c27", "engine-worker.js?v=16c428e0df", "model/nghe-to.bin?v=01ded20302", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=0419b9a529", "hive/comb.webp?v=0419b9a529", "hive/comb_n.webp?v=0419b9a529", "hive/end.webp?v=0419b9a529", "hive/hive.glb?v=0419b9a529", "hive/hive.json?v=0419b9a529", "hive/hive3d.js?v=0419b9a529", "hive/light.webp?v=0419b9a529", "hive/lock.webp?v=0419b9a529", "hive/poster.webp?v=0419b9a529", "hive/queen.webp?v=0419b9a529", "hive/step-1.webp?v=0419b9a529", "hive/step-2.webp?v=0419b9a529", "hive/step-3.webp?v=0419b9a529", "hive/wing.webp?v=0419b9a529", "hive/wood.webp?v=0419b9a529", "hive/wood_n.webp?v=0419b9a529", "hive/yard.webp?v=0419b9a529", "img/first-spectrogram.png", "data/samples/s1-queenless1-1.json", "data/samples/s1-queenless1-2.json", "data/samples/s1-queenright0-1.json", "data/samples/s1-queenright0-2.json", "data/samples/s1-queenright3-1.json", "data/samples/s1-queenright3-2.json", "data/samples/s1-rejecting2-1.json", "data/samples/s1-rejecting2-2.json", "data/samples/s3-queenless1-1.json", "data/samples/s3-queenless1-2.json", "data/samples/s3-queenright0-1.json", "data/samples/s3-queenright0-2.json", "data/samples/s3-rejecting2-1.json", "data/samples/s3-rejecting2-2.json", "data/samples/s4-queenless1-1.json", "data/samples/s4-queenless1-2.json", "data/samples/s4-queenright0-1.json", "data/samples/s4-queenright0-2.json", "data/samples/s4-queenright3-1.json", "data/samples/s4-queenright3-2.json", "data/samples/s4-rejecting2-1.json", "data/samples/s4-rejecting2-2.json", "data/samples/s5-queenless1-1.json", "data/samples/s5-queenless1-2.json", "data/samples/s5-queenright0-1.json", "data/samples/s5-queenright3-1.json", "data/samples/s5-queenright3-2.json", "data/samples/s5-rejecting2-1.json", "data/samples/s5-rejecting2-2.json", "assets/system.css", "assets/system.js", "assets/ui/base.css", "assets/ui/cards.css", "assets/ui/window/fragment.css", "assets/motion/motion.css", "assets/motion/motion.js", "assets/layout/layout.css", "assets/layout/layout.js", "assets/icons/icon.css", "assets/fonts/OFL-Epilogue.txt", "assets/fonts/OFL-JetBrainsMono.txt", "assets/fonts/epilogue-latin-ext-wght-normal.woff2", "assets/fonts/epilogue-latin-wght-normal.woff2", "assets/fonts/epilogue-vietnamese-wght-normal.woff2", "assets/fonts/fonts.css", "assets/fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "assets/fonts/jetbrains-mono-latin-wght-normal.woff2", "assets/fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "assets/moments/lib.js", "assets/moments/moments.js", "assets/moments/pinned-chapters/meta.json", "assets/moments/pinned-chapters/moment.css", "assets/moments/pinned-chapters/moment.js", "assets/moments/counter-rolls/meta.json", "assets/moments/counter-rolls/moment.css", "assets/moments/counter-rolls/moment.js"];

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
