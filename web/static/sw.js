// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-af3cb17b862d';
const FILES = ["./", "css/base.css?v=0e88744c94", "css/app.css?v=587d058ae5", "css/field.css?v=162b41610c", "nav.js?v=bde42ed821", "app.js?v=4d1c02f68d", "book.js?v=b38064601f", "field.js?v=745637900b", "card.js?v=8e85abca98", "why.js?v=5467a7cdd4", "visit.js?v=199aee2d74", "acts.js?v=876014188d", "engine.js?v=9677f99eee", "engine-worker.js?v=63ccbaa26d", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=1496f2a92b", "hive/comb-dead.webp?v=1496f2a92b", "hive/comb-lost.webp?v=1496f2a92b", "hive/comb-mite.webp?v=1496f2a92b", "hive/comb-ok.webp?v=1496f2a92b", "hive/comb-sick.webp?v=1496f2a92b", "hive/comb.webp?v=1496f2a92b", "hive/comb_n.webp?v=1496f2a92b", "hive/end.webp?v=1496f2a92b", "hive/hive.glb?v=1496f2a92b", "hive/hive.json?v=1496f2a92b", "hive/hive3d.js?v=1496f2a92b", "hive/light.webp?v=1496f2a92b", "hive/lock.webp?v=1496f2a92b", "hive/move-back.webp?v=1496f2a92b", "hive/move-first.webp?v=1496f2a92b", "hive/move-flip.webp?v=1496f2a92b", "hive/move-lid.webp?v=1496f2a92b", "hive/move-lift.webp?v=1496f2a92b", "hive/move-ready.webp?v=1496f2a92b", "hive/move-smoke.webp?v=1496f2a92b", "hive/move-sun.webp?v=1496f2a92b", "hive/poster-s.webp?v=1496f2a92b", "hive/poster.webp?v=1496f2a92b", "hive/step-1.webp?v=1496f2a92b", "hive/step-2.webp?v=1496f2a92b", "hive/step-3.webp?v=1496f2a92b", "hive/wing.webp?v=1496f2a92b", "hive/wood.webp?v=1496f2a92b", "hive/wood_n.webp?v=1496f2a92b", "hive/yard-zones.webp?v=1496f2a92b", "hive/yard.webp?v=1496f2a92b", "img/first-spectrogram.png", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2"];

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

// a tap on a reminder opens the hive it names: in the page that is already open, without loading it again, or in a new one
const told = (page, to) => new Promise((done) => {
  const line = new MessageChannel();
  line.port1.onmessage = () => done(true);
  setTimeout(() => done(false), 4000);   // a page of an older version does not answer; a slow phone needs a moment
  page.postMessage({ go: to }, [line.port2]);
});
async function follow(to) {
  const [page] = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
  if (!page) return self.clients.openWindow(to);
  await page.focus().catch(() => {});
  return (await told(page, to)) || (await page.navigate(to).catch(() => null)) || self.clients.openWindow(to);
}
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  e.waitUntil(follow(e.notification.data?.url || './#hom-nay'));
});
