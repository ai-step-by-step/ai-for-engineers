// A diagram that follows one value and its name. Each line joins the same words from one stage to the next.
const path = document.getElementById('path'), $ = q => path.querySelector(q), all = q => [...path.querySelectorAll(q)], still = matchMedia('(prefers-reduced-motion: reduce)'), narrow = matchMedia('(max-width: 1200px)'), flow = $('.flow'), wires = $('.wires'), NS = 'http://www.w3.org/2000/svg';
const clamp = v => Math.min(1, Math.max(0, v)), ease = v => { v = clamp(v); return v * v * (3 - 2 * v); };
// Lines: [step, from, to, kind]. Kinds: n name, v value, x value without its name.
const STEPS = [
  { say: 'On the page, “1 hour” is under its name. Your eyes join them.', show: ['from'], lines: [['page-n', 'page-v', 'n']] },
  { say: 'A simple program writes the words in order. The name goes on another line.', show: ['a1'], lines: [['page-n', 'a1-n', 'n'], ['page-v', 'a1-v', 'v']] },
  { say: 'The text is cut into pieces. Here the name stays behind.', show: ['a2'], lines: [['a1-v', 'a2-v', 'x'], ['a1-w', 'a2-w', 'x']], cut: 'a1' },
  { say: 'The model gets two times with no names, and answers with both.', show: ['a3'], lines: [['a2-v', 'a3-v', 'x'], ['a2-w', 'a3-w', 'x']] },
  { say: 'The repair: write each value next to its name.', show: ['b1'], lines: [['page-n', 'b1-n', 'n'], ['page-v', 'b1-v', 'v']] },
  { say: 'The text is cut the same way, but the cut no longer separates them.', show: ['b2'], lines: [['b1-n', 'b2-n', 'n'], ['b1-v', 'b2-v', 'v']], cut: 'b1' },
  { say: 'The model reads the name, and the answer is right.', show: ['b3'], lines: [['b2-v', 'b3-v', 'v']] },
];
const LOWER = ['b1-v', 'b2-v', 'a1-w', 'a2-w'];   // two lines under the same row
const DRAW = 1.7, HOLD = 2.9, make = (tag, cls) => { const e = document.createElementNS(NS, tag); e.setAttribute('class', cls); wires.append(e); return e; };
const lines = STEPS.flatMap((s, step) => s.lines.map(([from, to, kind], i) => ({ step, from, to, kind, late: i * .16, base: make('path', 'p' + kind), beads: [0, 1, 2].map(() => make('circle', 'p' + kind)) }))), dots = STEPS.map(() => $('.dots').appendChild(document.createElement('b')));
let step = 0, clock = 0, time = 0, playing = !still.matches && !narrow.matches, seen = false, last = 0;

function lay() {   // measure the words and draw each line under them, out of the box and into the next one
  const o = flow.getBoundingClientRect(), slim = narrow.matches; wires.setAttribute('viewBox', `0 0 ${o.width} ${o.height}`);
  const spot = k => { const e = $(`[data-at="${k}"]`), rects = e.getClientRects(); if (!rects.length) return null; const r = rects[rects.length - 1], b = e.closest('.box').getBoundingClientRect(); return { l: r.left - o.left, r: r.right - o.left, t: r.top - o.top, y: r.bottom - o.top + 1 + (LOWER.includes(k) ? 5 : 0), bl: b.left - o.left, br: b.right - o.left }; };
  lines.forEach((w, n) => {
    const a = spot(w.from), b = spot(w.to); w.on = !!(a && b); w.base.style.display = w.on ? '' : 'none'; if (!w.on) { w.beads.forEach(c => { c.style.display = 'none'; }); return; } let d;
    if (w.step === 0) { const x = a.r, mid = Math.max(a.r, b.r) + 8; d = `M${a.l} ${a.y} H${x} Q${mid} ${a.y} ${mid} ${a.y + 9} V${b.y - 9} Q${mid} ${b.y} ${mid - 9} ${b.y} H${b.l}`; }
    else if (slim) { const g = b.br + (w.kind === 'n' || w.from.endsWith('w') ? 24 : 12), c = 12; d = `M${a.l} ${a.y} H${g - c} Q${g} ${a.y} ${g} ${a.y + c} V${b.y - c} Q${g} ${b.y} ${g - c} ${b.y} H${b.l}`; }
    else { const x1 = a.br, x2 = b.bl, m = (x2 - x1) * .55; d = `M${a.l} ${a.y} H${x1} C${x1 + m} ${a.y} ${x2 - m} ${b.y} ${x2} ${b.y} H${b.r}`; }
    w.base.setAttribute('d', d); w.long = w.base.getTotalLength();
  });
}
const mark = (k, c) => { const e = $(`[data-at="${k}"]`); if (e && e.className !== c) e.className = c; };
function draw() {
  const q = still.matches ? 9 : clock / DRAW, lit = {};
  STEPS.forEach((s, i) => { const on = i < step || (i === step && (i === 0 || q > .5)); s.show.forEach(id => $('.' + id).classList.toggle('off', !on)); if (s.cut) { const c = i < step || (i === step && q > .02); $(`.${s.cut} .knife`).classList.toggle('on', c); $(`.${s.cut} .chunk`).classList.toggle('behind', c); } dots[i].style.setProperty('--part', i < step ? 1 : i > step ? 0 : still.matches ? 1 : clamp(clock / (DRAW + HOLD))); });
  for (const w of lines) {
    const p = w.step < step ? 1 : w.step > step ? 0 : ease(q * 1.1 - w.late); if (p > .02) lit[w.from] ??= w.kind; if (p > .93) lit[w.to] = w.kind; if (!w.on) continue;
    const now = w.step === step, dim = now || step === 6 && w.step > 3 ? 1 : .5; w.base.style.opacity = p ? dim : 0;
    if (w.kind === 'x') { const n = Math.floor(w.long * p / 8); w.base.setAttribute('stroke-dasharray', `${'1 7 '.repeat(Math.max(1, n))}0 ${w.long + 99}`); } else w.base.setAttribute('stroke-dasharray', `${w.long * p} ${w.long + 99}`);
    w.beads.forEach((c, i) => { let f = p < 1 ? (i ? -1 : p) : ((time * 95 / w.long + i / 3) % 1); const show = p > 0 && f >= 0 && now && !(still.matches); c.style.display = show ? '' : 'none'; if (!show) return; const at = w.base.getPointAtLength(f * w.long); c.setAttribute('cx', at.x); c.setAttribute('cy', at.y); c.setAttribute('r', p < 1 ? 6 : 4 * Math.min(1, f * 9, (1 - f) * 9)); });
  }
  all('[data-at]').forEach(e => mark(e.dataset.at, lit[e.dataset.at] || '')); if (step === 0 && q > .8) { mark('page-n', 'n'); mark('page-v', 'v'); } else if (step) { mark('page-n', 'n'); mark('page-v', 'v'); }
}
function go(n, keep, moved = true) {
  step = Math.min(STEPS.length - 1, Math.max(0, n)); clock = 0; if (!keep) playing = false; const lane = step > 3 ? 'b' : 'a'; if (step && flow.dataset.lane !== lane || !step) { flow.dataset.lane = lane; } lay(); $('.now-say').textContent = STEPS[step].say; $('.bwd').disabled = !step; $('.fwd').disabled = step === STEPS.length - 1; label(); draw(); if (narrow.matches && moved) $('.' + STEPS[step].show[0]).scrollIntoView({ block: 'nearest', behavior: still.matches ? 'auto' : 'smooth' });
}
const label = () => { $('.play').textContent = playing ? 'Pause' : step === STEPS.length - 1 ? 'Again' : 'Go on'; all('.lanes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.lane === flow.dataset.lane)); };
$('.fwd').onclick = () => go(step + 1); $('.bwd').onclick = () => go(step - 1); $('.play').onclick = () => { if (still.matches) return go(step === STEPS.length - 1 ? 0 : step + 1); if (playing) { playing = false; return label(); } playing = true; if (step === STEPS.length - 1) go(0, true); else if (clock > DRAW) go(step + 1, true); label(); };
all('.lanes button').forEach(b => { b.onclick = () => go(b.dataset.lane === 'a' ? 1 : 4); });
await document.fonts.load('500 16px Gabarito'); await document.fonts.load('600 16px Gabarito'); go(still.matches ? STEPS.length - 1 : 0, true, false); if (still.matches) $('.play').hidden = true;
new ResizeObserver(() => { lay(); draw(); }).observe(flow); new IntersectionObserver(([e]) => { seen = e.isIntersecting; }).observe(flow);
requestAnimationFrame(function loop(at) { const dt = Math.min(.05, (at - last) / 1000 || 0); last = at; if (seen && !still.matches) { time += dt; const end = DRAW + HOLD; if (playing || clock < DRAW) clock += dt; if (playing && clock > end) { if (step < STEPS.length - 1) go(step + 1, true); else { playing = false; label(); } } draw(); } requestAnimationFrame(loop); });
