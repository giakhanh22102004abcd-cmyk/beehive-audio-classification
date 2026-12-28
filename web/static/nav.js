// Nghe Tổ, the bar at the top: which of the two parts of the page is on show, the menu of a narrow screen, and the
// section being read. A link to a place in the other part changes the part first, so every address inside the page works.

const html = document.documentElement;
const bar = document.querySelector('[data-bar]');
const menu = bar.querySelector('[data-menu]');
const links = [...bar.querySelectorAll('.bar__links a')];
const TITLE = { keeper: document.title, tech: 'Nghe Tổ: phần kỹ thuật' };
let waiting = 0; // the keeper's own hives that must be opened

// Whoever sees badly makes the letters larger, or the whole page. Then the styles let every word and button wrap (base.css).
const probe = document.body.appendChild(
  Object.assign(document.createElement('i'), { className: 'probe', textContent: '0' }),
);
const large = () => html.toggleAttribute('data-big', innerWidth < 320 || probe.offsetHeight > 22);
large();
addEventListener('resize', large);

const entitle = () => {
  document.title = (waiting ? `(${waiting}) ` : '') + TITLE[html.dataset.show];
};
/** The number of hives to open stands on the tab, and on the icon of the home screen where the phone allows it. */
export function call(n) {
  if (n === waiting) return;
  waiting = n;
  entitle();
  (n ? navigator.setAppBadge?.(n) : navigator.clearAppBadge?.())?.catch(() => {}); // a phone that shows no number: nothing is lost
}

const targetOf = (hash) => {
  try {
    return document.getElementById(decodeURIComponent(hash.slice(1)));
  } catch {
    return null; // an address with a broken escape names no place
  }
};
const partOf = (el) => el?.closest('[data-part]')?.dataset.part || (el?.id === 'top' ? 'keeper' : null);

/** Put one part of the page on show. */
export function show(part) {
  if (part && html.dataset.show !== part) html.dataset.show = part;
  for (const a of bar.querySelectorAll('[data-to]')) {
    if (a.dataset.to === html.dataset.show) a.setAttribute('aria-current', 'true');
    else a.removeAttribute('aria-current');
  }
  entitle();
}

// A place asked for keeps its spot while the charts above it are still being drawn, until the reader moves the page.
let release = () => {};
function hold(el, options) {
  release();
  const main = document.querySelector('main');
  const done = new AbortController();
  let height = main.offsetHeight;
  const grown = new ResizeObserver(() => {
    if (main.offsetHeight === height) return;
    height = main.offsetHeight;
    el.scrollIntoView({ ...options, behavior: 'instant' });
  });
  grown.observe(main);
  release = () => {
    grown.disconnect();
    done.abort();
  };
  for (const move of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
    addEventListener(move, release, { signal: done.signal, passive: true });
  }
  setTimeout(() => {
    if (!done.signal.aborted) release();
  }, 8000);
}

/** Go to a place of the page, in whichever part it is. */
export function go(el, options = { block: 'start' }) {
  show(partOf(el));
  el.scrollIntoView(options);
  hold(el, options);
}

function open(on) {
  bar.toggleAttribute('data-open', on);
  menu.setAttribute('aria-expanded', String(on));
}

// before the browser follows a link inside the page, the part it leads to is on show
document.addEventListener(
  'click',
  (ev) => {
    const a = ev.target.closest?.('a[href^="#"]');
    const el = a && targetOf(a.hash);
    if (!el) return;
    show(partOf(el));
    open(false);
    hold(el, { block: 'start' });
  },
  true,
);
// the way back and forward crosses the parts too; the browser then finds its own place on the page
addEventListener('popstate', () => {
  release();
  show(partOf(targetOf(location.hash)) || 'keeper');
});

menu.addEventListener('click', () => open(!bar.hasAttribute('data-open')));
document.addEventListener('keydown', (ev) => {
  if (ev.key !== 'Escape' || !bar.hasAttribute('data-open')) return;
  open(false);
  menu.focus();
});
document.addEventListener('pointerdown', (ev) => {
  if (bar.hasAttribute('data-open') && !bar.contains(ev.target)) open(false);
});
matchMedia('(min-width: 1100px)').addEventListener('change', () => open(false));

// the bar marks the section that holds the middle of the screen
const mark = new IntersectionObserver(
  (list) => {
    for (const e of list) {
      if (!e.isIntersecting) continue;
      for (const a of links) {
        if (a.hash === `#${e.target.id}`) a.setAttribute('aria-current', 'location');
        else a.removeAttribute('aria-current');
      }
    }
  },
  { rootMargin: '-50% 0px -50% 0px' },
);
for (const s of document.querySelectorAll('main > section')) mark.observe(s);

// the film opens over the page, and is fetched only then
const film = document.querySelector('[data-film]');
if (film?.showModal) {
  const video = film.querySelector('video');
  document.querySelector('[data-film-open]').addEventListener('click', () => {
    video.poster = video.dataset.poster;
    film.showModal();
    video.play().catch(() => {}); // a browser that wants a second tap shows its own button
  });
  // where the server cannot send a part of a file nobody could skip through the film, and Safari would not even begin: then it is played from memory.
  // Firefox lets one skip in what has come so far, and fetches no more while the film is closed: only the whole length counts
  const whole = async () => {
    const from = film.querySelector('source').src,
      { seekable, duration, currentTime: at, paused } = video;
    if (video.src || (seekable.length && seekable.end(0) > duration - 1)) return;
    try {
      video.src = URL.createObjectURL(await (await fetch(from)).blob());
      video.currentTime = at;
      if (film.open && !(paused && at)) await video.play();
    } catch {
      // no line, or a browser that cannot read the film: its own button stays
    }
  };
  video.addEventListener('loadedmetadata', whole);
  film.querySelector('source').addEventListener('error', whole);
  film.addEventListener('close', () => video.pause());
  film.addEventListener('click', (ev) => ev.target === film && film.close()); // beside the picture
} else document.querySelector('[data-film-open]')?.remove();

// paper is white: the light ground while printing, whatever the screen shows
let ground;
addEventListener('beforeprint', () => {
  ground = html.dataset.sun;
  html.dataset.sun = 'on';
});
addEventListener('afterprint', () => {
  html.dataset.sun = ground || 'off';
});

show(html.dataset.show);
const asked = targetOf(location.hash);
if (asked) go(asked);
