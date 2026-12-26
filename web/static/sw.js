// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-b32b76346682';
const FILES = ["./", "css/base.css?v=0e88744c94", "css/app.css?v=82df23800a", "css/field.css?v=159d4b69a8", "nav.js?v=bde42ed821", "app.js?v=fa3b53ace7", "book.js?v=0f153b1dfd", "field.js?v=4e6dbebd55", "card.js?v=7e2539fe6e", "why.js?v=b2d51520b8", "visit.js?v=1e1f727779", "acts.js?v=69ad0540f5", "paper.js?v=7655335318", "qr.js?v=19af4a721d", "engine.js?v=9677f99eee", "engine-worker.js?v=63ccbaa26d", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=f33d021bf2", "hive/comb-dead.webp?v=f33d021bf2", "hive/comb-lost.webp?v=f33d021bf2", "hive/comb-mite.webp?v=f33d021bf2", "hive/comb-ok.webp?v=f33d021bf2", "hive/comb-sick.webp?v=f33d021bf2", "hive/comb.webp?v=f33d021bf2", "hive/comb_n.webp?v=f33d021bf2", "hive/end.webp?v=f33d021bf2", "hive/hive.glb?v=f33d021bf2", "hive/hive.json?v=f33d021bf2", "hive/hive3d.js?v=f33d021bf2", "hive/light.webp?v=f33d021bf2", "hive/lock.webp?v=f33d021bf2", "hive/move-back.webp?v=f33d021bf2", "hive/move-first.webp?v=f33d021bf2", "hive/move-flip.webp?v=f33d021bf2", "hive/move-lid.webp?v=f33d021bf2", "hive/move-lift.webp?v=f33d021bf2", "hive/move-ready.webp?v=f33d021bf2", "hive/move-smoke.webp?v=f33d021bf2", "hive/move-sun.webp?v=f33d021bf2", "hive/poster-s.webp?v=f33d021bf2", "hive/poster.webp?v=f33d021bf2", "hive/step-1.webp?v=f33d021bf2", "hive/step-2.webp?v=f33d021bf2", "hive/step-3.webp?v=f33d021bf2", "hive/wing.webp?v=f33d021bf2", "hive/wood.webp?v=f33d021bf2", "hive/wood_n.webp?v=f33d021bf2", "hive/yard-zones.webp?v=f33d021bf2", "hive/yard.webp?v=f33d021bf2", "img/first-spectrogram.png", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2"];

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
