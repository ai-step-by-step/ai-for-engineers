// The moving part of the home page: the block that opens, and the way of one alert. If this file fails, the texts and all the links still work.
import { Vector4 } from 'three';
import swarm from './swarm.js?v=15';
import journey from './journey.js?v=15';
const $ = q => document.querySelector(q), still = matchMedia('(prefers-reduced-motion: reduce)'), clamp = v => Math.min(1, Math.max(0, v));
const attempt = (build, canvas) => { try { return build(canvas); } catch (e) { console.info('No drawing:', e.message); canvas.hidden = true; return null; } };
await Promise.all(['500 40px Gabarito', '600 40px Gabarito'].map(f => document.fonts.load(f)));
const hero = $('#hero'), deep = $('#journey'), aim = { x: 0, y: 0, on: 0 }, lean = { x: 0, y: 0 }, seen = new Map(), s = attempt(swarm, hero.querySelector('canvas'));

// ---------- The way of one alert: the page scrolls, and the camera travels. In each seventh of the scroll there is a rest to read
function voyage(root) {
  const hold = root.querySelector('.hold'), says = [...root.querySelectorAll('.tell')], bars = [...root.querySelectorAll('.way b')], j = attempt(journey, hold.querySelector('canvas')), LAST = says.length - 1;
  const span = () => root.offsetHeight - innerHeight, where = () => clamp(-root.getBoundingClientRect().top / span()) * (LAST + .3), rest = p => { p = Math.min(LAST, Math.max(0, p - .15)); const i = Math.floor(p), f = clamp((p - i - .14) / .72); return i + f * f * (3 - 2 * f); };
  const goal = () => still.matches ? Math.round(rest(where())) : rest(where()); let shown = 0, clock = 0, now = -1, slow = 0;
  const go = d => { const i = Math.round(rest(where())) + d; scrollTo({ top: root.offsetTop + (i < 0 ? -innerHeight * .5 : i > LAST ? root.offsetHeight : (i + .15) / (LAST + .3) * span()), behavior: still.matches ? 'auto' : 'smooth' }); };
  root.querySelector('#in').onclick = () => go(1); root.querySelector('#out').onclick = () => go(-1);
  const api = {
    size() { j?.size(hold.clientWidth, hold.clientHeight); api.draw(0); },
    look(dark) { j?.look(dark ? '#050507' : '#f1f2f9', dark ? '#f6f7fb' : '#17181e', !dark); api.draw(0); },
    draw(dt) {
      const to = goal(), was = shown; shown += (to - shown) * (still.matches || !dt ? 1 : 1 - Math.exp(-5 * dt)); if (Math.abs(to - shown) < .0003) shown = to; if (!still.matches) clock += dt; const i = Math.round(shown);
      j?.draw(shown, clock, still.matches || !dt ? 0 : Math.abs(shown - was) / dt * .28, still.matches ? { x: 0, y: 0 } : lean); if (i !== now) { now = i; says.forEach((e, k) => e.classList.toggle('on', k === i)); bars.forEach((e, k) => e.classList.toggle('on', k < i)); }
      if (j && dt) { slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !j.light) { j.light = true; j.size(hold.clientWidth, hold.clientHeight); } }
    },
  };
  hold.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; aim.x = e.clientX / innerWidth * 2 - 1; aim.y = e.clientY / innerHeight * 2 - 1; });
  addEventListener('scroll', () => { if (still.matches && seen.get(root)) api.draw(0); }, { passive: true }); if (!j) root.classList.add('plain'); return api;
}
const trek = voyage(deep);

// ---------- The block. Seconds: the spheres fly, they are one block, the block opens, they fly again
const hand = new Vector4(0, 0, 0, 0), LOOP = 19, wanted = t => (t %= LOOP) > 1.2 && t < 16.5 ? 1 : 0, form = t => t % LOOP > 6.4 ? 1 : 0; let time = 4, clock = 0, gather = 0, last = 0, bank = 0, slow = 0;
function step(dt) {
  const want = still.matches ? 1 : wanted(clock); s.turn(still.matches ? 1 : form(clock)); clock += dt; time += dt; gather += Math.sign(want - gather) * Math.min(Math.abs(want - gather), dt / (want ? 2.1 : 1.3)); hand.w += (aim.on - hand.w) * (1 - Math.exp(-5 * dt));
  const [x, y] = s.point(aim.x, aim.y); hand.x += (x - hand.x) * (1 - Math.exp(-14 * dt)); hand.y += (y - hand.y) * (1 - Math.exp(-14 * dt)); aim.on *= Math.exp(-1.2 * dt); s.step(dt, time, gather, hand);
}
const paint = () => { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .04; s.draw(time, gather, lean); }, settle = () => { if (s) { for (let i = 0; i < 420; i++) step(1 / 60); paint(); } };
const dress = () => { const dark = themeNow() === 'dark'; s?.look(dark, dark ? '#7b8490' : '#2a2c34'); trek.look(dark); if (still.matches) settle(); };
const fit = () => { const o = hero.getBoundingClientRect(), W = hero.clientWidth, H = hero.clientHeight, a = $('.what-is').getBoundingClientRect(), b = hero.querySelector('h1').getBoundingClientRect(), c = $('.why').getBoundingClientRect(), low = Math.min(b.top, c.top) - o.top;
  s?.size(W, H, W > H ? [a.right - o.left - W * .02, H * .1, W - Math.max(16, W * .03), low - 6] : [20, a.bottom - o.top + 16, W - 20, low - 14]); };
const size = () => { fit(); trek.size(); if (still.matches) settle(); }; size(); dress(); addEventListener('themechange', dress);
let w0 = innerWidth, h0 = innerHeight, later = 0; addEventListener('resize', () => { if (innerWidth === w0 && Math.abs(innerHeight - h0) < 120) return; clearTimeout(later); later = setTimeout(() => { w0 = innerWidth; h0 = innerHeight; size(); }, 120); });
still.addEventListener('change', () => { size(); if (!still.matches) requestAnimationFrame(loop); });
hero.addEventListener('pointermove', e => { const r = hero.getBoundingClientRect(); aim.x = (e.clientX - r.left) / r.width * 2 - 1; aim.y = (e.clientY - r.top) / r.height * 2 - 1; aim.on = 1; });
const eyes = new IntersectionObserver(list => list.forEach(e => seen.set(e.target, e.isIntersecting))); [hero, deep].forEach(e => eyes.observe(e));
function loop(now) {
  if (still.matches) return; const dt = Math.min(.05, (now - last) / 1000 || 0); last = now;
  if (s && seen.get(hero)) { slow = Math.max(0, slow + (dt > .03 ? 1 : -.5)); if (slow > 60 && !s.light) { s.light = true; fit(); } bank = Math.min(bank + dt, 3 / 60); while (bank >= 1 / 60) { step(1 / 60); bank -= 1 / 60; } paint(); }
  if (seen.get(deep)) { for (const a of ['x', 'y']) lean[a] += (aim[a] - lean[a]) * .05; trek.draw(dt); }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
