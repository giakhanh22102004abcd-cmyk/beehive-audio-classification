// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-045b5329435a';
const FILES = ["./", "css/base.css?v=6d4afae7c9", "css/app.css?v=e37e1f8611", "css/field.css?v=d85d193e2c", "nav.js?v=1123007b06", "app.js?v=107a87fd44", "book.js?v=9947802b6c", "sound.js?v=ed9dde4986", "vorbis.wasm?v=38e3964568", "field.js?v=8d4d96430c", "card.js?v=a8eefbaa7c", "why.js?v=b2d51520b8", "visit.js?v=0cb5ddac09", "acts.js?v=ad10e9c16a", "paper.js?v=61662d4c53", "qr.js?v=19af4a721d", "quiz.js?v=7877570d78", "engine.js?v=051f5b46cd", "engine-worker.js?v=63ccbaa26d", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=a39b08b76d", "hive/comb-dead.webp?v=a39b08b76d", "hive/comb-empty.webp?v=a39b08b76d", "hive/comb-lost.webp?v=a39b08b76d", "hive/comb-mite.webp?v=a39b08b76d", "hive/comb-ok.webp?v=a39b08b76d", "hive/comb-sick.webp?v=a39b08b76d", "hive/comb.webp?v=a39b08b76d", "hive/comb_n.webp?v=a39b08b76d", "hive/end.webp?v=a39b08b76d", "hive/hive.glb?v=a39b08b76d", "hive/hive.json?v=a39b08b76d", "hive/hive3d.js?v=a39b08b76d", "hive/light.webp?v=a39b08b76d", "hive/lock.webp?v=a39b08b76d", "hive/move-back.webp?v=a39b08b76d", "hive/move-first.webp?v=a39b08b76d", "hive/move-flip.webp?v=a39b08b76d", "hive/move-lid.webp?v=a39b08b76d", "hive/move-lift.webp?v=a39b08b76d", "hive/move-ready.webp?v=a39b08b76d", "hive/move-smoke.webp?v=a39b08b76d", "hive/move-sun.webp?v=a39b08b76d", "hive/poster-s.webp?v=a39b08b76d", "hive/poster.webp?v=a39b08b76d", "hive/step-1.webp?v=a39b08b76d", "hive/step-2.webp?v=a39b08b76d", "hive/step-3.webp?v=a39b08b76d", "hive/wing.webp?v=a39b08b76d", "hive/wood.webp?v=a39b08b76d", "hive/wood_n.webp?v=a39b08b76d", "hive/yard-zones.webp?v=a39b08b76d", "hive/yard.webp?v=a39b08b76d", "img/first-spectrogram.png", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2"];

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
