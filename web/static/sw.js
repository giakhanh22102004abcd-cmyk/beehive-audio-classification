// Nghe Tổ without a network. A phone in the yard keeps the page, the engine, its model and the hive,
// so a recording can be read and today's list opened with no signal. Written by web/build_page.py.
const NAME = 'nghe-to-24ea1aef7638';
const FILES = ["./", "css/base.css?v=bde23fd0ce", "css/app.css?v=14915ca85e", "css/field.css?v=bfa7dd3700", "nav.js?v=e67c699446", "app.js?v=d6b6868db5", "book.js?v=3749b0e818", "sound.js?v=ed9dde4986", "vorbis.wasm?v=38e3964568", "field.js?v=428c923c52", "card.js?v=681a3c151b", "trial.js?v=61c0e4ae03", "why.js?v=b2d51520b8", "visit.js?v=0126cd38e1", "acts.js?v=69d129e854", "paper.js?v=6de6e24923", "qr.js?v=19af4a721d", "quiz.js?v=785ce164a5", "engine.js?v=4731c8f8ed", "engine-worker.js?v=0ca7272b86", "model/nghe-to.bin?v=9b6cf6c9e2", "data/why.json?v=bd19452cdb", "keeper.js?v=5105b0c59d", "lazy3d.js?v=3ece96d146", "alerts.js?v=a39dcc0e27", "hero.js?v=6c9990f573", "notebook.js?v=403c71046b", "rows.js?v=414a39d401", "round.js?v=da216770cd", "today.js?v=964f69fee2", "loud.js?v=3a286d49c8", "labour.js?v=d9e96ea64d", "from-station.js?v=1bc14cb66e", "analyst.js?v=4e217039dc", "chart.js?v=522a66d67f", "analysis.js?v=4011edf27d", "shelf.js?v=a70cfc15eb", "favicon.svg", "manifest.webmanifest", "icons/badge-96.png", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-mask-512.png", "hive/bees.glb?v=66cca33ea2", "hive/comb-dead.webp?v=66cca33ea2", "hive/comb-empty.webp?v=66cca33ea2", "hive/comb-laying.webp?v=66cca33ea2", "hive/comb-lost.webp?v=66cca33ea2", "hive/comb-mite.webp?v=66cca33ea2", "hive/comb-ok.webp?v=66cca33ea2", "hive/comb-sick.webp?v=66cca33ea2", "hive/comb.webp?v=66cca33ea2", "hive/comb_n.webp?v=66cca33ea2", "hive/do-cage.webp?v=66cca33ea2", "hive/do-eggs.webp?v=66cca33ea2", "hive/do-jar.webp?v=66cca33ea2", "hive/do-paper.webp?v=66cca33ea2", "hive/do-rope.webp?v=66cca33ea2", "hive/do-swarm.webp?v=66cca33ea2", "hive/end.webp?v=66cca33ea2", "hive/find-brood.webp?v=66cca33ea2", "hive/find-cells.webp?v=66cca33ea2", "hive/find-dead.webp?v=66cca33ea2", "hive/find-empty.webp?v=66cca33ea2", "hive/find-laying.webp?v=66cca33ea2", "hive/find-mite.webp?v=66cca33ea2", "hive/find-none.webp?v=66cca33ea2", "hive/find-queen.webp?v=66cca33ea2", "hive/fit-1.webp?v=66cca33ea2", "hive/fit-2.webp?v=66cca33ea2", "hive/fit-3.webp?v=66cca33ea2", "hive/fit-4.webp?v=66cca33ea2", "hive/fit-5.webp?v=66cca33ea2", "hive/hands.glb?v=66cca33ea2", "hive/hive.glb?v=66cca33ea2", "hive/hive.json?v=66cca33ea2", "hive/hive3d.js?v=66cca33ea2", "hive/light.webp?v=66cca33ea2", "hive/lock.webp?v=66cca33ea2", "hive/move-back.webp?v=66cca33ea2", "hive/move-first.webp?v=66cca33ea2", "hive/move-flip.webp?v=66cca33ea2", "hive/move-lid.webp?v=66cca33ea2", "hive/move-lift.webp?v=66cca33ea2", "hive/move-ready.webp?v=66cca33ea2", "hive/move-smoke.webp?v=66cca33ea2", "hive/move-sun.webp?v=66cca33ea2", "hive/place.webp?v=66cca33ea2", "hive/poster-s.webp?v=66cca33ea2", "hive/poster.webp?v=66cca33ea2", "hive/step-1.webp?v=66cca33ea2", "hive/step-2.webp?v=66cca33ea2", "hive/step-3.webp?v=66cca33ea2", "hive/wing.webp?v=66cca33ea2", "hive/wood.webp?v=66cca33ea2", "hive/wood_n.webp?v=66cca33ea2", "hive/yard-zones.webp?v=66cca33ea2", "hive/yard.webp?v=66cca33ea2", "img/first-spectrogram.png", "img/to-treo.jpg", "fonts/epilogue-latin-ext-wght-normal.woff2", "fonts/epilogue-latin-wght-normal.woff2", "fonts/epilogue-vietnamese-wght-normal.woff2", "fonts/jetbrains-mono-latin-ext-wght-normal.woff2", "fonts/jetbrains-mono-latin-wght-normal.woff2", "fonts/jetbrains-mono-vietnamese-wght-normal.woff2", "samples/cho/gan.ogg", "samples/cho/xa.ogg", "samples/cho/yen.ogg"];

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
