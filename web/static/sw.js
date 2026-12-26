// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-8f3d3d7f5eaf';
const FILES = ["./", "app.js?v=1ee1e1bd13", "field.js?v=39e2ee60ca", "why.js?v=402495b519", "visit.js?v=7bbf52f846", "acts.js?v=03dbe49116", "data/why.json?v=bd19452cdb", "field.css?v=c7463aecee", "engine.js?v=bfed92774c", "engine-worker.js?v=16c428e0df", "model/nghe-to.bin?v=e0d4066270", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=140faa48bf", "hive/comb-dead.webp?v=140faa48bf", "hive/comb-lost.webp?v=140faa48bf", "hive/comb-mite.webp?v=140faa48bf", "hive/comb-ok.webp?v=140faa48bf", "hive/comb-sick.webp?v=140faa48bf", "hive/comb.webp?v=140faa48bf", "hive/comb_n.webp?v=140faa48bf", "hive/end.webp?v=140faa48bf", "hive/hive.glb?v=140faa48bf", "hive/hive.json?v=140faa48bf", "hive/hive3d.js?v=140faa48bf", "hive/light.webp?v=140faa48bf", "hive/lock.webp?v=140faa48bf", "hive/move-back.webp?v=140faa48bf", "hive/move-first.webp?v=140faa48bf", "hive/move-flip.webp?v=140faa48bf", "hive/move-lid.webp?v=140faa48bf", "hive/move-lift.webp?v=140faa48bf", "hive/move-ready.webp?v=140faa48bf", "hive/move-smoke.webp?v=140faa48bf", "hive/move-sun.webp?v=140faa48bf", "hive/poster.webp?v=140faa48bf", "hive/step-1.webp?v=140faa48bf", "hive/step-2.webp?v=140faa48bf", "hive/step-3.webp?v=140faa48bf", "hive/wing.webp?v=140faa48bf", "hive/wood.webp?v=140faa48bf", "hive/wood_n.webp?v=140faa48bf", "hive/yard-zones.webp?v=140faa48bf", "hive/yard.webp?v=140faa48bf", "img/first-spectrogram.png", "assets/system.css", "assets/system.js", "assets/ui/base.css", "assets/ui/cards.css", "assets/ui/window/fragment.css", "assets/motion/motion.css", "assets/motion/motion.js", "assets/layout/layout.css", "assets/layout/layout.js", "assets/icons/icon.css", "assets/fonts/epilogue-latin-ext-wght-normal.woff2", "assets/fonts/epilogue-latin-wght-normal.woff2", "assets/fonts/epilogue-vietnamese-wght-normal.woff2", "assets/fonts/fonts.css", "assets/fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "assets/fonts/jetbrains-mono-latin-wght-normal.woff2", "assets/fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "assets/moments/lib.js", "assets/moments/moments.js", "assets/moments/pinned-chapters/meta.json", "assets/moments/pinned-chapters/moment.css", "assets/moments/pinned-chapters/moment.js", "assets/moments/counter-rolls/meta.json", "assets/moments/counter-rolls/moment.css", "assets/moments/counter-rolls/moment.js"];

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
