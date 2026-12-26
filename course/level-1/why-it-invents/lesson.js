// The spheres: the message of the first screen, and the balls of the next word. If this file fails, the text and the exercises still work.
import { Vector4 } from 'three';
import swarm from '../../base/swarm.js?v=1';
const $ = q => document.querySelector(q), still = matchMedia('(prefers-reduced-motion: reduce)'), D = window.DATA;
const attempt = (canvas, layout) => { try { return swarm(canvas, layout); } catch { canvas.hidden = true; return null; } };
const inBall = () => { const a = Math.random() * 6.283, z = Math.random() * 2 - 1, r = Math.cbrt(Math.random()), k = Math.sqrt(1 - z * z); return [Math.cos(a) * k * r, z * r, Math.sin(a) * k * r]; };

// One canvas: it keeps its own clock, and draws only when it is in view
function stage(box, layout, area, wanted, soft) {
  const canvas = box.querySelector('canvas'), s = attempt(canvas, layout); if (!s) { box.classList.add('no-gl'); return null; }
  const hand = new Vector4(0, 0, 0, 0), aim = { x: 0, y: 0, on: 0 }, lean = { x: 0, y: 0 }; let time = 4, clock = 0, gather = 0, bank = 0, slow = 0;
  const step = dt => { const want = still.matches ? 1 : wanted(clock); clock += dt; time += dt; gather += Math.sign(want - gather) * Math.min(Math.abs(want - gather), dt / (want ? 1.9 : 1.3)); hand.w += (aim.on - hand.w) * (1 - Math.exp(-5 * dt)); const [x, y] = s.point(aim.x, aim.y); hand.x += (x - hand.x) * (1 - Math.exp(-14 * dt)); hand.y += (y - hand.y) * (1 - Math.exp(-14 * dt)); aim.on *= Math.exp(-1.2 * dt); s.step(dt, time, gather, hand); };
  const paint = () => { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .04; s.draw(time, gather, lean); };
  box.addEventListener('pointermove', e => { const r = box.getBoundingClientRect(); aim.x = (e.clientX - r.left) / r.width * 2 - 1; aim.y = (e.clientY - r.top) / r.height * 2 - 1; aim.on = 1; });
  const api = { box, s, seen: false, settle() { for (let i = 0; i < 420; i++) step(1 / 60); paint(); }, again() { s.again(); if (still.matches) api.settle(); }, size() { s.size(box.clientWidth, box.clientHeight, area(box)); if (still.matches) api.settle(); }, look() { const dark = themeNow() === 'dark'; s.look(dark, dark ? '#ffffff' : '#17181e', soft); if (still.matches) api.settle(); },
    draw(dt) { slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !s.light) { s.light = true; api.size(); } bank = Math.min(bank + dt, 3 / 60); while (bank >= 1 / 60) { step(1 / 60); bank -= 1 / 60; } paint(); } };
  return api;
}

// ---------- First screen: a message that looks complete, and the piece that was never there
const LOOP = 17, hollow = t => t % LOOP > 7.4; let empty = false;
const LINES = [[[0, .34], [.38, .5], [.92, .08]], [[0, .22], [.26, .36, 1], [.66, .3]], [[0, .46], [.5, .2], [.74, .22]], [[0, .28], [.32, .24]]];
function message({ w, room, N, lamps, per, X, Y }) {
  const out = new Float32Array(N * 4), [x0, y0, x1, y1] = room, W = Math.min(x1 - x0, (y1 - y0) * 1.7), H = Math.min(y1 - y0, W * .74), left = (x0 + x1 - W) / 2, y = (y0 + y1 - H) / 2, tall = H * .15, gap = (H - 4 * tall) / 3, bars = LINES.flatMap((row, r) => row.map(([a, b, key]) => ({ x: left + a * W, y: y + r * (tall + gap), a: b * W, b: tall, key }))), sum = bars.reduce((s, b) => s + b.a, 0), deep = tall * .5 * per;
  for (let i = 0; i < N; i++) {
    if (i >= lamps ? Math.random() > .82 : i % 4) continue; let v = (i * .61803398875 % 1) * sum, b = bars[0]; for (const c of bars) { if ((v -= c.a) <= 0) { b = c; break; } } let u = Math.random(), q = Math.random();
    if (b.key && empty) { if (i % 9) continue; const e = Math.random() * 2 * (b.a + b.b); [u, q] = e < b.a ? [e / b.a, 0] : e < 2 * b.a ? [e / b.a - 1, 1] : e < 2 * b.a + b.b ? [0, (e - 2 * b.a) / b.b] : [1, (e - 2 * b.a - b.b) / b.b]; }
    out.set([X(b.x + u * b.a), Y(b.y + q * b.b), (Math.random() - .5) * deep, 1], i * 4);
  }
  return out;
}
const hero = $('#hero'), free = box => { const o = box.getBoundingClientRect(), W = box.clientWidth, H = box.clientHeight, a = $('.what-is').getBoundingClientRect(), b = box.querySelector('h1').getBoundingClientRect(), c = $('.why').getBoundingClientRect(); return W > H ? [Math.max(W * .46, a.right - o.left + 20), Math.max(84, H * .12), W - Math.max(24, W * .06), Math.min(b.top, c.top) - o.top - 20] : [24, a.bottom - o.top + 26, W - 24, Math.min(b.top, c.top) - o.top - 22]; };

// ---------- The next word: the volume of a ball, and how many spheres it has, follow the probability
const np = $('.np-stage'), labels = $('.np-words'); let balls = [];
function places(w, h, room) {
  const [x0, y0, x1, y1] = room, few = x1 - x0 < 700, list = D.words[window.wordsNow].filter(([, p]) => !few || p > .04), W = x1 - x0, H = y1 - y0, one = list[0][1] > .5, R = Math.min(W * (one || few ? .4 : .18), H * .4, 290) * (one && W < 1000 && list.length > 1 ? .86 : 1), r = p => R * Math.cbrt(p), cx = (x0 + x1) / 2;
  if (one) return list.map(([word, p], i) => i ? { word, p, r: r(p), x: few ? x1 - r(p) - 8 : Math.min(cx + R + r(p) + 90, x1 - r(p) - 24), y: few ? y0 + r(p) + 10 : y0 + H * .3 } : { word, p, r: r(p), x: cx - (list.length > 1 && W < 1000 ? W * .1 : 0), y: y0 + H * .46 + (few && list.length > 1 ? H * .1 : 0) });
  const at = few ? [[.27, .2], [.76, .22], [.18, .72], [.52, .7], [.84, .72]] : [[.2, .4], [.46, .3], [.67, .27], [.86, .34], [.36, .78], [.55, .74], [.72, .74], [.89, .76]];
  return list.map(([word, p], i) => ({ word, p, r: r(p) * (few ? .76 : 1), x: x0 + W * at[i][0], y: y0 + H * at[i][1] }));
}
function cloud({ w, h, room, N, lamps, per, X, Y }) {
  balls = places(w, h, room); const out = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { let v = i * .61803398875 % 1; const b = balls.find(c => (v -= c.p) <= 0); if (!b) continue; const [x, y, z] = inBall(); out.set([X(b.x + x * b.r), Y(b.y + y * b.r), z * b.r * per, 1], i * 4); }
  return out;
}
window.wordsDrawn = true;
function name() {   // the words, under their balls
  labels.classList.add('placed'); labels.replaceChildren(...balls.map(b => { const e = document.createElement('span'), n = document.createElement('small'), size = Math.max(17, Math.min(44, b.r * .3)); e.textContent = b.word === 'api' ? 'API' : b.word; n.textContent = `${Math.round(b.p * 100)}%`; e.append(n); e.style.cssText = `font-size:${size}px;transform:translate(${b.x}px,${b.y + b.r + 8}px) translateX(-50%)`; if (np.classList.contains('no-gl')) { const c = document.createElement('i'); c.style.cssText = `width:${2 * b.r}px;height:${2 * b.r}px;top:${-2 * b.r - 6}px`; e.append(c); } return e; }));
}
window.ballsTouch = () => balls.flatMap((a, i) => balls.slice(i + 1).filter(b => Math.hypot(a.x - b.x, a.y - b.y) < (a.r + b.r) * .97).map(b => `ball ${a.word} x ${b.word}`));   // for the checks
const room = box => { const line = box.querySelector('.np-line'); return [16, 16, box.clientWidth - 16, line.offsetTop - 66]; };

await Promise.all(['500 40px Gabarito', '600 40px Gabarito', '700 40px Gabarito'].map(f => document.fonts.load(f)));
const first = stage(hero, message, free, t => (t % LOOP > 1.6 && t % LOOP < 14.6 ? 1 : 0)), word = stage(np, cloud, room, () => 1, true), all = [first, word].filter(Boolean);
const size = () => { all.forEach(a => a.size()); if (!word) balls = places(np.clientWidth, np.clientHeight, room(np)); name(); };
const dress = () => all.forEach(a => a.look()); size(); dress(); addEventListener('themechange', dress);
addEventListener('wordschange', () => { if (word) word.size(); else balls = places(np.clientWidth, np.clientHeight, room(np)); name(); });
let w0 = innerWidth, h0 = innerHeight, later = 0;
addEventListener('resize', () => { if (innerWidth === w0 && Math.abs(innerHeight - h0) < 120) return; clearTimeout(later); later = setTimeout(() => { w0 = innerWidth; h0 = innerHeight; size(); }, 120); });
const eyes = new IntersectionObserver(list => list.forEach(e => { const a = all.find(x => x.box === e.target); if (a) a.seen = e.isIntersecting; })); all.forEach(a => eyes.observe(a.box));
still.addEventListener('change', () => { size(); if (!still.matches) requestAnimationFrame(loop); });
let last = 0, clock = 0;
function loop(now) {
  if (still.matches) return; const dt = Math.min(.05, (now - last) / 1000 || 0); last = now;
  if (first?.seen) { clock += dt; if (hollow(clock) !== empty) { empty = !empty; first.again(); } }
  const near = all.filter(a => a.seen).sort((a, b) => Math.abs(a.box.getBoundingClientRect().top) - Math.abs(b.box.getBoundingClientRect().top))[0]; near?.draw(dt);   // one canvas at a time
  requestAnimationFrame(loop);
}
if (still.matches) { empty = true; first?.again(); } requestAnimationFrame(loop);
