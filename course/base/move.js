// What the moving diagrams share: one canvas under the words, one clock, and its buttons. Each diagram is a pure function of the time, so it can go back, stop, and appear finished.
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = v => { v = clamp(v); return v * v * (3 - 2 * v); }, part = (t, a, b) => clamp((t - a) / (b - a));
const ICON = { Pause: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 2h4v16H4zM12 2h4v16h-4z"/></svg>', Play: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 1l14 9-14 9z"/></svg>' };
/** The agent, everywhere: a cube of thin lines with neurons inside, the one of the organization page. Each cell: [x, y, how near], in a hexagon that goes from -1 to 1; then the links. The first cell is the door */
const CUBE = (() => {
  const nets = [{ cells: [[.02, -.56, -.2], [-.52, -.2, .3], [.55, -.12, 0], [-.16, .1, .9], [-.46, .44, .2], [.36, .36, .6], [.05, .68, 0]], links: [[0, 1], [0, 2], [0, 3], [1, 3], [1, 4], [2, 3], [2, 5], [3, 5], [3, 4], [4, 6], [5, 6], [3, 6]], size: .105 },
    { cells: [[.02, -.64, -.8], [-.42, -.44, -.2], [.42, -.42, -.5], [-.68, -.1, .3], [-.22, -.06, .9], [.25, -.02, .2], [.68, -.02, -.1], [-.52, .34, .5], [.5, .36, .9], [-.17, .5, -.5], [.18, .68, .5]], links: [[0, 1], [0, 2], [0, 4], [0, 5], [1, 3], [1, 4], [2, 5], [2, 6], [3, 4], [3, 7], [4, 5], [4, 7], [4, 9], [5, 6], [5, 8], [5, 10], [6, 8], [7, 9], [9, 10], [8, 10]], size: .066 }];
  for (const n of nets) { const far = n.far = { 0: 0 }, line = [0]; for (const i of line) for (const [a, b] of n.links) for (const [u, v] of [[a, b], [b, a]]) if (u === i && !(v in far)) { far[v] = far[i] + 1; line.push(v); } }
  const flat = (x, y, z) => [(x - z) / Math.SQRT2 / 1.504, (-y * .9063 + (x + z) / Math.SQRT2 * .4226) / 1.504], rim = [[-1, 1, -1], [1, 1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1], [-1, 1, 1]].map(p => flat(...p));
  return { nets, rim, near: flat(1, 1, 1), back: flat(-1, -1, -1) };
})();
window.MOVE = (box, { phases, end, measure, draw, look = () => null, start = true, rest = 3, again, tick = () => {} }) => {
  if (!box.querySelector('.mv-foot')) box.insertAdjacentHTML('beforeend', '<div class="mv-foot"><p class="mv-say"></p><div class="mv-bar"><button type="button">Back</button><button type="button">Pause</button><button type="button">Next</button></div></div>');
  const field = box.querySelector('.mv-field'), canvas = box.querySelector('canvas'), x = canvas.getContext('2d'), still = matchMedia('(prefers-reduced-motion: reduce)'), probe = document.createElement('i'), color = {}, say = box.querySelector('.mv-say'), [back, play, next] = box.querySelectorAll('.mv-bar button');
  probe.hidden = true; box.append(probe);
  let t = 0, playing = false, seen = false, last = 0, W = 0, H = 0, shown = '', begun = false, waited = 0;
  const paints = () => { for (const k of ['bg', 'p', 'l', 't', 't2', 'name', 'lost']) { probe.style.color = `var(--${k})`; color[k] = getComputedStyle(probe).color; } };
  /** a line that knows its length: points [x, y], and curves [x1, y1, x2, y2, x, y] */
  const line = (...parts) => {
    const pts = []; for (const p of parts) { if (p.length === 2) { pts.push(p); continue; } const [ax, ay] = pts[pts.length - 1], [bx, by, cx, cy, dx, dy] = p; for (let i = 1; i <= 24; i++) { const u = i / 24, v = 1 - u; pts.push([v * v * v * ax + 3 * v * v * u * bx + 3 * v * u * u * cx + u * u * u * dx, v * v * v * ay + 3 * v * v * u * by + 3 * v * u * u * cy + u * u * u * dy]); } }
    const sum = [0]; for (let i = 1; i < pts.length; i++) sum.push(sum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); const long = sum[sum.length - 1];
    return { pts, sum, long, at(u) { const d = clamp(u) * long; let i = 1; while (i < sum.length - 1 && sum[i] < d) i++; const k = (d - sum[i - 1]) / (sum[i] - sum[i - 1] || 1), a = pts[i - 1], b = pts[i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; } };
  };
  const stroke = (w, u, paint, { width = 2.5, dots = false, alpha = 1 } = {}) => { if (u <= 0 || !w.long) return; x.save(); x.globalAlpha = alpha; x.strokeStyle = color[paint]; x.lineWidth = width; x.lineCap = 'round'; x.lineJoin = 'round'; if (dots) x.setLineDash([.1, dots === true ? width * 2.8 : dots]); x.beginPath(); x.moveTo(...w.pts[0]); const d = clamp(u) * w.long; for (let i = 1; i < w.pts.length && w.sum[i] < d; i++) x.lineTo(...w.pts[i]); x.lineTo(...w.at(u)); x.stroke(); x.restore(); };
  /** a matte sphere; lost: a broken ring, so that it does not depend on the color */
  const ball = (px, py, r, paint = 't', alpha = 1) => {
    if (alpha <= 0 || r <= 0) return; x.save(); x.globalAlpha = alpha; x.beginPath(); x.arc(px, py, r, 0, 7);
    if (paint === 'lost') { x.strokeStyle = color.lost; x.lineWidth = Math.max(1.6, r * .3); x.setLineDash([r * .75, r * .55]); x.stroke(); } else { x.fillStyle = color[paint]; x.fill(); const g = x.createRadialGradient(px - r * .35, py - r * .4, r * .1, px, py, r * 1.05); g.addColorStop(0, 'rgba(255,255,255,.3)'); g.addColorStop(.55, 'rgba(128,128,128,0)'); g.addColorStop(1, 'rgba(0,0,0,.4)'); x.fillStyle = g; x.fill(); }
    x.restore();
  };
  /** the agent. waves: how many seconds ago each signal came in; it goes from neuron to neuron. Under 45 px it has fewer neurons, without branches */
  const cube = (px, py, R, { alpha = 1, waves = [], paint = 'name' } = {}) => {
    if (alpha <= 0 || R <= 0) return; const big = R >= 45, N = CUBE.nets[+big], at = ([a, b]) => [px + a * R, py + b * R], thin = Math.max(1.3, Math.min(3, R * .028)), hot = d => Math.max(0, ...waves.map(w => { w -= d * .15; return w < 0 ? 0 : w < .1 ? w / .1 : 1 - part(w, .2, .5); }));
    const draw = (pts, width, ink, a, shut) => { x.globalAlpha = alpha * a; x.strokeStyle = color[ink]; x.lineWidth = width; x.beginPath(); pts.forEach((p, i) => i ? x.lineTo(...at(p)) : x.moveTo(...at(p))); if (shut) x.closePath(); x.stroke(); };
    x.save(); x.lineCap = x.lineJoin = 'round'; x.globalAlpha = alpha; x.fillStyle = color.p; x.beginPath(); CUBE.rim.forEach(p => x.lineTo(...at(p))); x.closePath(); x.fill(); if (big) for (const i of [2, 0, 4]) draw([CUBE.back, CUBE.rim[i]], thin * .6, 't', .3);
    N.links.forEach(([a, b], k) => { const p = N.cells[a], q = N.cells[b], m = k % 2 ? .16 : -.16, bend = Array.from({ length: 9 }, (_, i) => { const u = i / 8, v = 1 - u, o = 2 * u * v; return [p[0] * (v * v + o / 2) + q[0] * (u * u + o / 2) - (q[1] - p[1]) * m * o, p[1] * (v * v + o / 2) + q[1] * (u * u + o / 2) + (q[0] - p[0]) * m * o]; }), h = hot(Math.min(N.far[a], N.far[b]) + .5); draw(bend, thin * .8, 't2', .6); if (h) draw(bend, thin * 1.7, paint, h); });
    N.cells.forEach(([a, b, near], n) => { const h = hot(N.far[n]), r = R * N.size * (1 + .22 * near) * (1 + .3 * h); if (big) for (let j = 0; j < 5; j++) { const w = n * 1.7 + j * 1.2566, l = r / R * (2.1 + .25 * ((n + j) % 3)); draw([[a, b], [a + l * Math.cos(w), b + l * Math.sin(w)]], thin * .7, 't', .6 + .4 * h); } x.globalAlpha = alpha * (.66 + .34 * h); x.fillStyle = color.t; x.beginPath(); x.arc(...at([a, b]), r, 0, 7); x.fill(); });
    draw(CUBE.rim, thin * 1.25, 't', 1, true); for (const i of [1, 5, 3]) draw([CUBE.near, CUBE.rim[i]], thin, 't', big ? .55 : .4); x.restore();
  };
  const kit = { line, stroke, ball, cube }, place = e => { const o = field.getBoundingClientRect(), r = e.getBoundingClientRect(); return { l: r.left - o.left, r: r.right - o.left, t: r.top - o.top, b: r.bottom - o.top, y: (r.top + r.bottom) / 2 - o.top, w: r.width, h: r.height }; };
  const at = () => { const p = phases(); let i = p.length - 1; while (i && p[i][0] > t) i--; return i; }, stop = i => { const p = phases(); return i + 1 < p.length ? p[i + 1][0] - .01 : end(); };
  function paint() {
    if (!W || !begun) return; const k = canvas.width / W; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, canvas.width, canvas.height); x.setTransform(k, 0, 0, k, 0, 0); draw(t, kit); tick(t / end());
    const p = phases(), i = at(), done = t >= end() - .02, key = [p[i][1], i, done, playing, !i && t < .3].join('|'); if (key === shown) return; shown = key;
    say.textContent = p[i][1]; back.setAttribute('aria-disabled', still.matches ? !i : !i && t < .3); next.setAttribute('aria-disabled', i === p.length - 1 && done); { const w = playing ? 'Pause' : 'Play'; play.innerHTML = ICON[w] + w; } play.hidden = still.matches;
  }
  function size() { const r = field.getBoundingClientRect(); W = r.width; H = r.height; if (!W || !begun) return; const k = Math.min(2, devicePixelRatio || 1); canvas.width = Math.round(W * k); canvas.height = Math.round(H * k); paints(); measure(place, kit, W, getComputedStyle(field).display === 'block'); paint(); }
  function restart() { begun = true; waited = 0; shown = ''; t = still.matches ? end() : 0; playing = !still.matches; size(); }
  const jump = (to, on, go) => { t = to; playing = on; paint(); const e = go && getComputedStyle(field).display === 'block' && look(at()); if (e) e.scrollIntoView({ block: 'center', behavior: still.matches ? 'auto' : 'smooth' }); };
  /** On a phone the parts are one under the other: a new part waits until the reader can see it */
  const hidden = i => { const e = getComputedStyle(field).display === 'block' && look(i); if (!e) return false; const r = e.getBoundingClientRect(); const low = innerHeight - box.querySelector('.mv-foot').offsetHeight; return Math.min(r.bottom, r.top + 130) > low || r.bottom < 0; };
  back.onclick = () => { if (back.ariaDisabled === 'true') return; const i = at(), p = phases(); if (still.matches) jump(stop(Math.max(0, i - 1)), false, true); else jump(p[t - p[i][0] > .9 ? i : Math.max(0, i - 1)][0], true, true); };
  next.onclick = () => { if (next.ariaDisabled === 'true') return; const i = at(), p = phases(); if (still.matches) jump(stop(Math.min(p.length - 1, i + 1)), false, true); else if (i + 1 < p.length) jump(p[i + 1][0], true, true); else jump(end(), false); };
  play.onclick = () => { if (playing) jump(t, false); else jump(t >= end() - .02 ? 0 : t, true); };
  new ResizeObserver(size).observe(field); new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen && start && !begun) restart(); }, { threshold: .15 }).observe(field);
  addEventListener('themechange', size); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', size); document.fonts.ready.then(size); document.fonts.addEventListener('loadingdone', size); for (const e of field.querySelectorAll('ol, .rf-cells, .mv-grow')) new ResizeObserver(size).observe(e); still.addEventListener('change', () => { if (begun) jump(end(), false); });
  requestAnimationFrame(function loop(now) { const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; if (playing && seen && begun) { const p = phases(), i = at(); let to = Math.min(end(), t + dt); if (i + 1 < p.length && to >= p[i + 1][0] && hidden(i + 1)) to = t; t = to; if (t >= end()) { waited += dt; if (waited > rest && !(getComputedStyle(field).display === 'block' && field.getBoundingClientRect().top < -innerHeight * .3)) { waited = 0; (again ?? restart)(); } } else waited = 0; paint(); } requestAnimationFrame(loop); });
  const api = { restart, size }; return api;
};
/** The usual case: spheres that travel between parts of the page. plan(slim) gives { phases: [[time, sentence, where to look]], end, trips, on, words }.
 * A trip: { a, b, from, to } and paint, width, dots, keep (the line stays), stay (the sphere stays), rail (a faint line before it), size, off (when it disappears). from and to: a selector, an element, or [one of them, side, x, y].
 * on: [[element, class, from, to]]. words: [[element, [[time, text]...]]]. extra(t, kit, places) draws more. */
window.FLOW = (box, plan, { extra, again, start, rest, tick } = {}) => {
  if (typeof box === 'string') box = document.querySelector(box); const field = box.querySelector('.mv-field'), q = e => typeof e === 'string' ? box.querySelector(e) : e; let s, old = [], ways = [], slim = false, put;
  if (!field.querySelector('canvas')) { const c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); field.prepend(c); }
  const load = () => { slim = getComputedStyle(field).display === 'block'; for (const [e, c] of old) e.classList.remove(c); s = plan(slim); s.on = (s.on ?? []).map(([e, c, a, b = 1e9]) => [q(e), c, a, b]); s.words = (s.words ?? []).map(([e, w]) => [q(e), w]); old = s.on; };
  const end = (e, other) => { // the point, and the way out of it
    const [w, side, dx = 0, dy = 0] = Array.isArray(e) ? e : [e], r = put(q(w)), o = put(q(Array.isArray(other) ? other[0] : other)), x = (r.l + r.r) / 2, y = r.y; let k = side;
    if (!k) { const h = Math.max(o.l - r.r, r.l - o.r), v = Math.max(o.t - r.b, r.t - o.b); k = h >= v ? (o.l + o.r > r.l + r.r ? 'r' : 'l') : (o.y > r.y ? 'b' : 't'); }
    const p = { l: [r.l, y, -1, 0], r: [r.r, y, 1, 0], t: [x, r.t, 0, -1], b: [x, r.b, 0, 1], c: [x, y, 0, 0] }[k]; return [p[0] + dx, p[1] + dy, p[2], p[3]]; };
  const way = (T, line) => { const [ax, ay, au, av] = end(T.from, T.to), [bx, by, bu, bv] = end(T.to, T.from), d = T.bow ?? Math.hypot(bx - ax, by - ay) * .45; return !(au || av || bu || bv) || Math.abs(ax - bx) < 2 && !au && !bu || Math.abs(ay - by) < 2 && !av && !bv ? line([ax, ay], [bx, by]) : line([ax, ay], [ax + au * d, ay + av * d, bx + bu * d, by + bv * d, bx, by]); };
  load();
  const move = MOVE(box, { start, rest, tick, again, phases: () => s.phases, end: () => s.end, look: i => q(s.phases[i]?.[2] ?? null),
    measure(place, { line }, W, block) { if (block !== slim) { slim = block; load(); } put = place; ways = (s.trips ?? []).map(T => way(T, line)); },
    draw(t, kit) {
      const { stroke, ball } = kit, r = slim ? 8 : 11; (s.trips ?? []).forEach((T, i) => { if (T.rail !== false && !(T.off && t > T.off)) stroke(ways[i], 1, 'l', { width: 2 }); });
      (s.trips ?? []).forEach((T, i) => { if (t < T.a || T.off && t > T.off) return; const u = ease(part(t, T.a, T.b)), paint = T.paint ?? 'name', z = r * (T.size ?? 1), w = ways[i]; if (T.keep) stroke(w, u, paint, { width: T.width ?? 5, dots: T.dots ?? paint === 'lost' }); if (u < 1 || T.stay) { if (!T.keep && u < 1) for (let k = 5; k; k--) ball(...w.at(Math.max(0, u - k * .035)), z * (1 - k * .11), paint, .1 + (5 - k) * .07); ball(...w.at(u), z, paint); } });
      for (const [e, c, a, b] of s.on) e.classList.toggle(c, old.some(o => o[0] === e && o[1] === c && t >= o[2] && t < o[3])); for (const [e, w] of s.words) { let x = ''; for (const [a, k] of w) if (t >= a) x = k; if (e.textContent !== x) e.textContent = x; }
      extra?.(t, kit, put, s, slim); } });
  return { play() { load(); move.restart(); }, size: move.size };
};
