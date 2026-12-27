// The analysis runs here, off the page's own thread, so the page keeps answering while it works.
// The page sends the addresses of the engine and of the model (with their version), then recordings.
let engine = null,
  model = null;

async function ready({ engineUrl, modelUrl }) {
  engine ??= await import(engineUrl);
  if (!model) {
    const r = await fetch(modelUrl);
    if (!r.ok) throw new Error(`model: ${r.status}`);
    model = engine.readModel(await r.arrayBuffer());
  }
}

self.onmessage = async ({ data }) => {
  const { id, samples, rate, options } = data;
  let file = false; // is it this recording that is at fault, or the way to the engine?
  try {
    await ready(data);
    if (!samples) {
      self.postMessage({ id, result: null });
      return;
    } // only asked to get ready
    let last = 0;
    const onStep = (done, all) => {
      const now = performance.now();
      if (now - last > 100) {
        last = now;
        self.postMessage({ id, done, all });
      }
    };
    file = true;
    const result = engine.analyze(model, samples, rate, { ...options, onStep });
    self.postMessage({ id, result }, [result.picture.rgba.buffer, ...(result.sound ? [result.sound.buffer] : [])]);
  } catch (e) {
    self.postMessage({ id, file, error: file ? engine.faultOf(e).message : String(e?.message || e) });
  }
};
