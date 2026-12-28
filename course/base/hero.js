// The first screen of each lesson: the spheres gather in one drawing, and then in another. If this file fails, the page still works.
import { Vector4 } from 'three';
import swarm from './swarm.js?v=1';
const still = matchMedia('(prefers-reduced-motion: reduce)');

/** scenes: two or more lists of bars [x, y, width, height, weight = 1], from 0 to 1 in a box; shape: its width / height; stay: seconds of each scene */
export default async function hero(scenes, { shape = 1.5, stay = 5.5 } = {}) {
  const box = document.querySelector('.hero'), canvas = box.querySelector('canvas'), what = box.querySelector('.what-is'), h1 = box.querySelector('h1'), why = box.querySelector('.why');
  await Promise.all(['500 40px Gabarito', '600 40px Gabarito'].map(f => document.fonts.load(f))).catch(() => {});   // without the font, the drawing starts too
  let now = 0, s;
  const layout = ({ room, N, lamps, per, X, Y }) => {
    const out = new Float32Array(N * 4), [x0, y0, x1, y1] = room, W = Math.min(x1 - x0, (y1 - y0) * shape), H = W / shape, left = (x0 + x1 - W) / 2, top = (y0 + y1 - H) / 2, bars = scenes[now], area = b => b[2] * b[3] * (b[4] ?? 1), sum = bars.reduce((a, b) => a + area(b), 0);
    for (let i = 0; i < N; i++) {
      if (i >= lamps ? Math.random() > .82 : i % 4) continue; let v = (i * .61803398875 % 1) * sum, b = bars[0]; for (const c of bars) if ((v -= area(c)) <= 0) { b = c; break; }
      out.set([X(left + (b[0] + Math.random() * b[2]) * W), Y(top + (b[1] + Math.random() * b[3]) * H), (Math.random() - .5) * Math.min(b[2] * W, b[3] * H, 40) * per * .6, 1], i * 4);
    }
    return out;
  };
  try { s = swarm(canvas, layout); } catch { canvas.hidden = true; return; }
  const free = () => { const o = box.getBoundingClientRect(), W = box.clientWidth, H = box.clientHeight, a = what.getBoundingClientRect(), b = h1.getBoundingClientRect(), c = why.getBoundingClientRect(), low = Math.min(b.top, c.top) - o.top - 20; return W > H ? [Math.max(W * .46, a.right - o.left + 20), Math.max(84, H * .1), W - Math.max(24, W * .06), low] : [24, a.bottom - o.top + 24, W - 24, low]; };
  const hand = new Vector4(0, 0, 0, 0), aim = { x: 0, y: 0, on: 0 }, lean = { x: 0, y: 0 }; let time = 4, clock = 0, gather = 0, bank = 0, slow = 0, seen = true, last = 0;
  const step = dt => { clock += dt; time += dt; const want = still.matches || clock > 1.2 ? 1 : 0; gather += Math.sign(want - gather) * Math.min(Math.abs(want - gather), dt / 1.9); hand.w += (aim.on - hand.w) * (1 - Math.exp(-5 * dt)); const [x, y] = s.point(aim.x, aim.y); hand.x += (x - hand.x) * (1 - Math.exp(-14 * dt)); hand.y += (y - hand.y) * (1 - Math.exp(-14 * dt)); aim.on *= Math.exp(-1.2 * dt); s.step(dt, time, gather, hand); };
  const paint = () => { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .04; s.draw(time, gather, lean); }, settle = () => { for (let i = 0; i < 420; i++) step(1 / 60); paint(); };
  const size = () => { s.size(box.clientWidth, box.clientHeight, free()); if (still.matches) settle(); }, look = () => { const dark = themeNow() === 'dark'; s.look(dark, dark ? '#ffffff' : '#17181e'); if (still.matches) settle(); };
  box.addEventListener('pointermove', e => { const r = box.getBoundingClientRect(); aim.x = (e.clientX - r.left) / r.width * 2 - 1; aim.y = (e.clientY - r.top) / r.height * 2 - 1; aim.on = 1; });
  if (still.matches) now = scenes.length - 1; size(); look(); addEventListener('themechange', look);
  let w0 = innerWidth, h0 = innerHeight, later = 0; addEventListener('resize', () => { if (innerWidth === w0 && Math.abs(innerHeight - h0) < 120) return; clearTimeout(later); later = setTimeout(() => { w0 = innerWidth; h0 = innerHeight; size(); }, 120); });
  new IntersectionObserver(l => { seen = l[0].isIntersecting; }).observe(box);
  const loop = t => { if (still.matches) return; const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (seen) { const k = Math.floor(Math.max(0, clock - 1.2) / stay) % scenes.length; if (k !== now) { now = k; s.again(); } slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !s.light) { s.light = true; size(); } bank = Math.min(bank + dt, 3 / 60); while (bank >= 1 / 60) { step(1 / 60); bank -= 1 / 60; } paint(); } requestAnimationFrame(loop); };
  still.addEventListener('change', () => { size(); if (!still.matches) requestAnimationFrame(loop); }); requestAnimationFrame(loop);
}
