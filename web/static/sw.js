// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-b575185f41b0';
const FILES = ["./", "css/base.css?v=592e0a89d2", "css/app.css?v=e72d62a159", "css/field.css?v=d12ff4ae84", "nav.js?v=bd502ceb9d", "app.js?v=d6b6868db5", "book.js?v=3749b0e818", "sound.js?v=ed9dde4986", "vorbis.wasm?v=38e3964568", "field.js?v=b04ab38e4e", "card.js?v=c995239386", "trial.js?v=61c0e4ae03", "why.js?v=b2d51520b8", "visit.js?v=7f002188ab", "acts.js?v=02d3f7aa47", "paper.js?v=69a8458ced", "qr.js?v=19af4a721d", "quiz.js?v=785ce164a5", "engine.js?v=4731c8f8ed", "engine-worker.js?v=0ca7272b86", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "keeper.js?v=008be6441e", "lazy3d.js?v=3ece96d146", "alerts.js?v=bf31f92e6d", "hero.js?v=ab61bc71df", "notebook.js?v=fa145a7cc1", "rows.js?v=93a9b68d2c", "round.js?v=7fd0155149", "today.js?v=706b98229b", "loud.js?v=3a286d49c8", "labour.js?v=d9e96ea64d", "from-station.js?v=12389c0aed", "analyst.js?v=9fa4cc7c1e", "chart.js?v=522a66d67f", "analysis.js?v=4011edf27d", "shelf.js?v=a70cfc15eb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=ad9c3439e1", "hive/comb-dead.webp?v=ad9c3439e1", "hive/comb-empty.webp?v=ad9c3439e1", "hive/comb-lost.webp?v=ad9c3439e1", "hive/comb-mite.webp?v=ad9c3439e1", "hive/comb-ok.webp?v=ad9c3439e1", "hive/comb-sick.webp?v=ad9c3439e1", "hive/comb.webp?v=ad9c3439e1", "hive/comb_n.webp?v=ad9c3439e1", "hive/end.webp?v=ad9c3439e1", "hive/hive.glb?v=ad9c3439e1", "hive/hive.json?v=ad9c3439e1", "hive/hive3d.js?v=ad9c3439e1", "hive/light.webp?v=ad9c3439e1", "hive/lock.webp?v=ad9c3439e1", "hive/move-back.webp?v=ad9c3439e1", "hive/move-first.webp?v=ad9c3439e1", "hive/move-flip.webp?v=ad9c3439e1", "hive/move-lid.webp?v=ad9c3439e1", "hive/move-lift.webp?v=ad9c3439e1", "hive/move-ready.webp?v=ad9c3439e1", "hive/move-smoke.webp?v=ad9c3439e1", "hive/move-sun.webp?v=ad9c3439e1", "hive/place.webp?v=ad9c3439e1", "hive/poster-s.webp?v=ad9c3439e1", "hive/poster.webp?v=ad9c3439e1", "hive/step-1.webp?v=ad9c3439e1", "hive/step-2.webp?v=ad9c3439e1", "hive/step-3.webp?v=ad9c3439e1", "hive/wing.webp?v=ad9c3439e1", "hive/wood.webp?v=ad9c3439e1", "hive/wood_n.webp?v=ad9c3439e1", "hive/yard-zones.webp?v=ad9c3439e1", "hive/yard.webp?v=ad9c3439e1", "img/first-spectrogram.png", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "samples/cho/gan.ogg", "samples/cho/xa.ogg", "samples/cho/yen.ogg"];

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
  if (e.request.method !== 'GET' || url.origin !== location.origin || e.request.headers.has('range') || ['audio', 'video'].includes(e.request.destination)) return;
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
