// The moving part of the page: the spheres at the top, the panels that travel sideways, and the trip inside the PDF.
// If this file fails (an old browser, no WebGL), the text and both exercises still work.
import { Vector4 } from 'three';
import swarm from './swarm.js?v=11';
import sheets from './sheets.js?v=3';
import scene from './scene.js?v=11';

const $ = q => document.querySelector(q), still = matchMedia('(prefers-reduced-motion: reduce)'), narrow = () => innerWidth < 701;
const clamp = v => Math.min(1, Math.max(0, v)), smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const make = (box, tag, text, name = '') => { const e = document.createElement(tag); e.textContent = text; e.className = name; box.append(e); return e; };
const attempt = (build, canvas) => { try { return build(canvas); } catch { canvas.hidden = true; return null; } };

// ---------- The panels
const ROWS = [['Plan', 'Requests per minute', 'Largest file', 'Logs are kept', 'Support answers in'], ['Start', '60', '5 MB', '7 days', '2 working days'], ['Team', '600', '25 MB', '30 days', '8 hours'], ['Business', '3,000', '100 MB', '90 days', '1 hour'], ['Regulated', '3,000', '25 MB', '400 days', '1 hour']];
const EDGES = [51.4, 121.3, 250.9, 329.4, 421, 544.1];   // the lines between the columns of the PDF, in points

function grid(id) {
  const box = document.getElementById(id), lamp = make(box, 'b', '', 'lamp'), rules = [0, 1, 2, 3, 4, 5].flatMap(i => [make(box, 'i', '', 'h'), make(box, 'i', '', 'v')]);
  const cells = ROWS.flatMap((row, r) => row.map((text, c) => ({ e: make(box, 'span', text, r ? '' : 'name'), r, c })));
  const g = { box, cells, rules, lamp, size() {
    const W = box.offsetWidth, H = box.offsetHeight, few = narrow(), cols = few ? [0, 2, 3] : [0, 1, 2, 3, 4], fs = few ? 16 : Math.max(16, Math.min(34, W * .0232)); box.style.fontSize = `${fs}px`;
    const edge = few ? [0, .3, .64, 1] : EDGES.map(x => (x - EDGES[0]) / (EDGES[5] - EDGES[0])); Object.assign(g, { fs, few, W, H, rh: H / 5 }); let x = 0;
    cells.forEach(k => { const c = cols.indexOf(k.c); k.off = c < 0; k.x = (c < 0 ? edge[k.c === 1 ? 1 : 3] : edge[c]) * W + fs * .5; k.y = g.rh * (k.r + .5); k.w = k.e.offsetWidth; if (k.r === 4) { k.lx = x; x += k.w + fs * .36; g.long = k.lx + k.w; } });
    rules.forEach((l, i) => { const n = i >> 1; if (i % 2) { l.hidden = n >= edge.length; l.style.left = `${(edge[n] ?? 0) * 100}%`; } else l.style.top = `${n * 20}%`; });
  } };
  return g;
}
const put = (k, x, y, show = 1, scale = 1) => { k.e.style.transform = `translate3d(${x}px,${y}px,0) translateY(-50%) scale(${scale})`; k.e.style.opacity = show; };
const mix = (a, b, f) => a + (b - a) * f;

function panels(root) {
  const track = root.querySelector('.track'), all = [...track.children], bar = root.querySelector('.bar i'), search = grid('search');
  const gone = root.querySelector('.gone'), letters = [...'Logs are kept'].map(t => make(gone, 'span', t === ' ' ? '\u00a0' : t));
  let far = 0, dwell = 0, wide = [], shown = 0;   // shown: how far this block has scrolled, in pixels
  const rate = 1.25, api = { enter: all.map(() => 0), open: 0,
    size() { far = still.matches ? 0 : track.scrollWidth - innerWidth; dwell = innerHeight * .8; root.style.height = still.matches ? '' : `${innerHeight + dwell + far * rate + innerHeight * .25}px`; wide = all.map(b => [b.offsetLeft, b.offsetWidth]); search.size(); },
    draw(dt) {
      const goal = still.matches ? 0 : Math.min(Math.max(0, -root.getBoundingClientRect().top), dwell + far * rate); shown += (goal - shown) * (1 - Math.exp(-7 * dt)); if (Math.abs(goal - shown) < .3) shown = goal;
      const x = Math.max(0, shown - dwell) / rate; api.open = still.matches ? 1 : smooth(.12, .95, shown / dwell); track.style.transform = still.matches ? '' : `translate3d(${-x}px,0,0)`; bar.style.transform = `scaleX(${shown / (dwell + far * rate || 1)})`;
      all.forEach((b, i) => { const [l, w] = wide[i], to = (innerWidth - w) / 2, at = l - x; api.enter[i] = still.matches || !i ? 1 : clamp((innerWidth - at) / (innerWidth - to)); b.style.setProperty('--o', still.matches ? 1 : (1 - .75 * smooth(.25, .85, clamp((to - at) / (to + w)))).toFixed(3)); });
      const [, e1, e2] = api.enter;
      { // One row leaves the table, closes up, and stays lit. The names stay behind
        const f = smooth(.55, .95, e1), big = search.few ? Math.min(1, (search.W - 16) / search.long) : Math.min(2.1, (search.W - 40) / search.long), x0 = search.few ? 14 : search.fs * .9, y0 = search.rh * 4.78;
        search.rules.forEach((l, i) => { l.style.opacity = (i === 10 ? 1 - f : 1 - .6 * f); if (i % 2) l.style.height = `${100 - 20 * f}%`; });
        search.cells.forEach(k => { if (k.r === 4) { put(k, mix(k.x, x0 + k.lx * big, f), mix(k.y, y0, f), k.off ? f : 1, mix(1, big, f)); k.e.classList.toggle('lit', f > .5); } else put(k, k.x, k.y, k.off ? 0 : mix(1, .32, f)); });
        const hh = search.fs * 2.3 * big; search.lamp.style.cssText = `width:${search.long * big + search.fs * big}px;height:${hh}px;opacity:${f};transform:translate3d(${x0 - search.fs * big * .5}px,${y0 - hh / 2}px,0) scaleX(${mix(.7, 1, f)})`; }
      letters.forEach((l, i) => { const f = smooth(.62 + i * .015, .84 + i * .012, e2); l.style.transform = `translate3d(${(i - 6) * 26 * f}px,${(i % 2 ? -1 : -.7) * 190 * f * f}px,0) rotate(${(i % 3 - 1) * 40 * f}deg)`; l.style.opacity = 1 - f; l.style.filter = f ? `blur(${f * 6}px)` : ''; });
    },
    go(d) { const stops = all.map((b, i) => dwell + clamp((wide[i][0] - (innerWidth - wide[i][1]) / 2) / far) * far * rate), i = d > 0 ? stops.findIndex(s => s > shown + 8) : stops.findLastIndex(s => s < shown - 8), y = i < 0 ? (d > 0 ? root.offsetHeight : 0) : stops[i]; scrollTo({ top: root.offsetTop + y, behavior: 'smooth' }); },
  };
  return api;
}

// ---------- Inside the PDF: the page scrolls, and the camera travels
function voyage(root) {
  const hold = root.querySelector('.hold'), says = [...root.querySelectorAll('.tell')], s = attempt(scene, hold.querySelector('canvas'));
  // Scroll position against moment of the scene (see scene.js). Pairs with the same moment are places to rest and read.
  const MAP = [[0, 0], [.03, 0], [.14, 1], [.19, 1], [.58, 2], [.68, 3], [.76, 3], [.87, 4], [.92, 4], [.99, 5], [1, 5]], STOPS = [0, .165, .38, .72, .895, 1], WHEN = [.45, 1.03, 2.35, 3.55];
  const moment = p => { for (let i = 1; i < MAP.length; i++) if (p <= MAP[i][0]) { const [a, x] = MAP[i - 1], [b, y] = MAP[i]; return x + (y - x) * (p - a) / (b - a); } return 5; }, part = t => WHEN.filter(w => t >= w).length;
  const span = () => root.offsetHeight - innerHeight, where = () => clamp(-root.getBoundingClientRect().top / span()), goal = () => still.matches ? STOPS[part(moment(where()))] : where(); let shown = 0, clock = 0, now = -1, slow = 0;
  root.querySelector('#in').onclick = () => go(1); root.querySelector('#out').onclick = () => go(-1);
  const go = d => { const p = where(), i = d > 0 ? STOPS.findIndex(s => s > p + .012) : STOPS.findLastIndex(s => s < p - .012); scrollTo({ top: root.offsetTop + (i < 0 ? (d > 0 ? root.offsetHeight : -innerHeight * .5) : STOPS[i] * span()), behavior: still.matches ? 'auto' : 'smooth' }); };
  const api = {
    size() { s?.size(hold.clientWidth, hold.clientHeight); api.draw(0); },
    look(dark) { s?.look(dark ? '#050507' : '#f1f2f9', dark ? '#f6f7fb' : '#17181e', !dark); api.draw(0); },
    draw(dt) {
      const to = goal(), was = shown; shown += (to - shown) * (still.matches || !dt ? 1 : 1 - Math.exp(-5 * dt)); if (Math.abs(to - shown) < .00005) shown = to; if (!still.matches) clock += dt; const t = moment(shown), i = part(t);
      s?.draw(t, clock, still.matches || !dt ? 0 : Math.abs(shown - was) / dt * 2.2, still.matches ? { x: 0, y: 0 } : lean); if (i !== now) { now = i; says.forEach((e, k) => e.classList.toggle('on', k === i)); }
      if (s && dt) { slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !s.light) { s.light = true; s.size(hold.clientWidth, hold.clientHeight); } }
    },
  };
  hold.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; aim.x = e.clientX / innerWidth * 2 - 1; aim.y = e.clientY / innerHeight * 2 - 1; });
  if (still.matches) addEventListener('scroll', () => { if (seen.get(root)) api.draw(0); }, { passive: true });
  if (!s) root.classList.add('plain');
  return api;
}

// ---------- Put it together
await Promise.all(['500 40px Gabarito', '600 40px Gabarito', '700 40px Gabarito'].map(f => document.fonts.load(f)));
const hero = $('#hero'), box = $('#sheets'), blocks = $('#blocks'), trip = panels(blocks), s = attempt(swarm, hero.querySelector('canvas')), table = attempt(sheets, box.querySelector('canvas'));
if (!table) { const img = make(box, 'img', ''); img.src = 'table.png'; img.alt = 'The table of the plans'; }
const hand = new Vector4(0, 0, 0, 0), aim = { x: 0, y: 0, on: 0 }, lean = { x: 0, y: 0 }, seen = new Map();
const deep = $('#inside'), trek = voyage(deep);
let time = 4, clock = 0, gather = 0, last = 0, bank = 0, slow = 0, flat = 0;
const LOOP = 18, wanted = t => (t %= LOOP) > 2 && t < 15 ? 1 : 0, form = t => t % LOOP > 7.6 ? 1 : 0;   // seconds: they fly, they are a page, they are text, they fly again
function step(dt) {
  const want = still.matches ? 1 : wanted(clock); s.turn(still.matches ? 0 : form(clock)); clock += dt; time += dt; gather += Math.sign(want - gather) * Math.min(Math.abs(want - gather), dt / (want ? 2.1 : 1.3)); hand.w += (aim.on - hand.w) * (1 - Math.exp(-5 * dt));
  const [x, y] = s.point(aim.x, aim.y); hand.x += (x - hand.x) * (1 - Math.exp(-14 * dt)); hand.y += (y - hand.y) * (1 - Math.exp(-14 * dt)); aim.on *= Math.exp(-1.2 * dt); s.step(dt, time, gather, hand);
}
const paint = () => { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .04; s.draw(time, gather, lean); };
const settle = () => { if (s) { for (let i = 0; i < 420; i++) step(1 / 60); paint(); } table?.draw(1); trip.draw(1); };
const dress = () => { const dark = themeNow() === 'dark', ink = dark ? '#ffffff' : '#17181e'; s?.look(dark, ink); table?.look(dark, ink); trek.look(dark); if (still.matches) settle(); };
const fitHero = () => {   // the free part of the first screen: beside the texts, or between them on a tall one
  const o = hero.getBoundingClientRect(), W = hero.clientWidth, H = hero.clientHeight, a = $('.what-is').getBoundingClientRect(), b = hero.querySelector('h1').getBoundingClientRect(), c = $('.why').getBoundingClientRect();
  s?.size(W, H, W > H ? [a.right - o.left + 20, Math.max(84, H * .1), W - Math.max(16, W * .04), Math.min(b.top, c.top) - o.top - 10] : [24, a.bottom - o.top + 22, W - 24, Math.min(b.top, c.top) - o.top - 16]);
};
const size = () => { fitHero(); table?.size(box.clientWidth, box.clientHeight); trip.size(); trip.draw(1); trek.size(); if (still.matches) settle(); };
size(); dress(); table?.draw(0); addEventListener('themechange', dress);
let w0 = innerWidth, h0 = innerHeight, later = 0;
addEventListener('resize', () => { if (innerWidth === w0 && Math.abs(innerHeight - h0) < 120) return; clearTimeout(later); later = setTimeout(() => { w0 = innerWidth; h0 = innerHeight; size(); }, 120); });   // the bar of a phone browser comes and goes: that is not a new size
still.addEventListener('change', () => { size(); if (!still.matches) requestAnimationFrame(loop); });
hero.addEventListener('pointermove', e => { const r = hero.getBoundingClientRect(); aim.x = (e.clientX - r.left) / r.width * 2 - 1; aim.y = (e.clientY - r.top) / r.height * 2 - 1; aim.on = 1; });
const eyes = new IntersectionObserver(list => list.forEach(e => seen.set(e.target, e.isIntersecting))); [hero, blocks, box, deep].forEach(e => eyes.observe(e));
$('#next').onclick = () => trip.go(1); $('#back').onclick = () => trip.go(-1);
function loop(now) {
  if (still.matches) return; const gap = (now - last) / 1000 || 0, dt = Math.min(.05, gap); last = now;
  if (s && seen.get(hero)) { slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !s.light) { s.light = true; fitHero(); } bank = Math.min(bank + dt, 3 / 60); while (bank >= 1 / 60) { step(1 / 60); bank -= 1 / 60; } paint(); }
  if (seen.get(blocks)) { trip.draw(dt); if (table && seen.get(box)) { flat += dt; table.draw(trip.open, flat, dt, lean); } }
  if (seen.get(deep)) { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .05; trek.draw(dt); }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
