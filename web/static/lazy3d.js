// Nghe Tổ, the 3D scenes: fetched when one of them is about to be seen, put away again on a phone, and offered with a button where the line
// is metered or the processor would have to draw them.

export function start(app, { thin, touch }) {
  const { D, at } = app;
  let lib = null;
  const scenes = () => (lib ??= import(at(D.files.scenes)));
  const base = new URL('hive/', document.baseURI).href,
    tag = D.files.hive;
  /** WebGL drawn by the processor, for want of a graphics card: the whole page would crawl. */
  let soft;
  const software = () => {
    if (soft === undefined) {
      const g = document.createElement('canvas').getContext('webgl2'),
        name = g?.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL;
      soft = !!name && /swiftshader|llvmpipe|softpipe|basic render|software/i.test(g.getParameter(name));
      g?.getExtension('WEBGL_lose_context')?.loseContext();
    }
    return soft;
  };
  const offers = [];
  function lazy3d(host, make, { fallback } = {}) {
    if (!host) return { with() {} };
    let stage = null,
      busy = false,
      wants = [];
    const open = async () => {
      if (stage || busy) return;
      busy = true;
      try {
        const S = await scenes();
        if (!S.canDraw()) throw new Error('no graphics');
        stage = await make(S);
        host.dataset.live = '';
        for (const f of wants) f(stage);
        stage.on('lost', () => {
          shut();
        });
      } catch (e) {
        host.dataset.flat = '';
        fallback?.(e);
      }
      busy = false;
    };
    const shut = () => {
      if (!stage) return;
      stage.close();
      stage = null;
      delete host.dataset.live;
    };
    const near = new IntersectionObserver(
        (e) => {
          if (e.at(-1).isIntersecting) open();
        },
        { rootMargin: '50% 0px' },
      ),
      far = new IntersectionObserver(
        (e) => {
          if (!e.at(-1).isIntersecting && touch) shut();
        },
        { rootMargin: '220% 0px' },
      ); // a phone keeps one scene at a time
    // a slow or metered line, or no graphics card: the picture stands, the model waits for a tap
    const offer = (textContent) => {
      const b = Object.assign(document.createElement('button'), {
        type: 'button',
        className: 'hv-btn fd-load',
        textContent,
      });
      host.append(b);
      const take = () => {
        b.remove();
        near.observe(host);
      };
      offers.push(take);
      // over a metered line one yes is for all: the scenes share their files
      b.addEventListener('click', () => (thin ? offers : [take]).forEach((f) => f()));
      queueMicrotask(() => fallback?.());
    };
    if (thin) offer('Xem mô hình 3D (1,7 MB)');
    else
      (window.requestIdleCallback || setTimeout)(() => (software() ? offer('Xem mô hình 3D') : near.observe(host)), {
        timeout: 1200,
      });
    far.observe(host);
    return {
      with(f) {
        wants = [f, ...wants.filter((x) => x !== f)];
        if (stage) f(stage);
      },
      get stage() {
        return stage;
      },
    };
  }
  return { lazy3d, base, tag };
}
