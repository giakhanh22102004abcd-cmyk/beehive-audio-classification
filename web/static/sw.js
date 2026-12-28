// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-e729639a0c1a';
const FILES = ["./", "css/base.css?v=bde23fd0ce", "css/app.css?v=14915ca85e", "css/field.css?v=4ebbcb8136", "nav.js?v=e67c699446", "app.js?v=d6b6868db5", "book.js?v=3749b0e818", "sound.js?v=ed9dde4986", "vorbis.wasm?v=38e3964568", "field.js?v=428c923c52", "card.js?v=681a3c151b", "trial.js?v=61c0e4ae03", "why.js?v=b2d51520b8", "visit.js?v=a9a5796b5f", "acts.js?v=021874b2ba", "paper.js?v=6de6e24923", "qr.js?v=19af4a721d", "quiz.js?v=785ce164a5", "engine.js?v=4731c8f8ed", "engine-worker.js?v=0ca7272b86", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "keeper.js?v=5105b0c59d", "lazy3d.js?v=3ece96d146", "alerts.js?v=a39dcc0e27", "hero.js?v=6c9990f573", "notebook.js?v=403c71046b", "rows.js?v=414a39d401", "round.js?v=da216770cd", "today.js?v=964f69fee2", "loud.js?v=3a286d49c8", "labour.js?v=d9e96ea64d", "from-station.js?v=1bc14cb66e", "analyst.js?v=4e217039dc", "chart.js?v=522a66d67f", "analysis.js?v=4011edf27d", "shelf.js?v=a70cfc15eb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=32b87eee8b", "hive/comb-dead.webp?v=32b87eee8b", "hive/comb-empty.webp?v=32b87eee8b", "hive/comb-laying.webp?v=32b87eee8b", "hive/comb-lost.webp?v=32b87eee8b", "hive/comb-mite.webp?v=32b87eee8b", "hive/comb-ok.webp?v=32b87eee8b", "hive/comb-sick.webp?v=32b87eee8b", "hive/comb.webp?v=32b87eee8b", "hive/comb_n.webp?v=32b87eee8b", "hive/do-cage.webp?v=32b87eee8b", "hive/do-eggs.webp?v=32b87eee8b", "hive/do-jar.webp?v=32b87eee8b", "hive/do-paper.webp?v=32b87eee8b", "hive/do-rope.webp?v=32b87eee8b", "hive/do-swarm.webp?v=32b87eee8b", "hive/end.webp?v=32b87eee8b", "hive/find-brood.webp?v=32b87eee8b", "hive/find-cells.webp?v=32b87eee8b", "hive/find-dead.webp?v=32b87eee8b", "hive/find-empty.webp?v=32b87eee8b", "hive/find-laying.webp?v=32b87eee8b", "hive/find-mite.webp?v=32b87eee8b", "hive/find-none.webp?v=32b87eee8b", "hive/find-queen.webp?v=32b87eee8b", "hive/fit-1.webp?v=32b87eee8b", "hive/fit-2.webp?v=32b87eee8b", "hive/fit-3.webp?v=32b87eee8b", "hive/fit-4.webp?v=32b87eee8b", "hive/fit-5.webp?v=32b87eee8b", "hive/hands.glb?v=32b87eee8b", "hive/hive.glb?v=32b87eee8b", "hive/hive.json?v=32b87eee8b", "hive/hive3d.js?v=32b87eee8b", "hive/light.webp?v=32b87eee8b", "hive/lock.webp?v=32b87eee8b", "hive/move-back.webp?v=32b87eee8b", "hive/move-first.webp?v=32b87eee8b", "hive/move-flip.webp?v=32b87eee8b", "hive/move-lid.webp?v=32b87eee8b", "hive/move-lift.webp?v=32b87eee8b", "hive/move-ready.webp?v=32b87eee8b", "hive/move-smoke.webp?v=32b87eee8b", "hive/move-sun.webp?v=32b87eee8b", "hive/place.webp?v=32b87eee8b", "hive/poster-s.webp?v=32b87eee8b", "hive/poster.webp?v=32b87eee8b", "hive/step-1.webp?v=32b87eee8b", "hive/step-2.webp?v=32b87eee8b", "hive/step-3.webp?v=32b87eee8b", "hive/wing.webp?v=32b87eee8b", "hive/wood.webp?v=32b87eee8b", "hive/wood_n.webp?v=32b87eee8b", "hive/yard-zones.webp?v=32b87eee8b", "hive/yard.webp?v=32b87eee8b", "img/first-spectrogram.png", "img/to-treo.jpg", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "samples/cho/gan.ogg", "samples/cho/xa.ogg", "samples/cho/yen.ogg"];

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
