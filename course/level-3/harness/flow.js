// The eleven lines of the record, in order. Before the answer, all of them are on one line; after it, each one goes to who did it
window.LANES = (lines, record) => {
  const box = document.querySelector('#hf'), lanes = [...box.querySelectorAll('.hf-lanes li')], ORDER = ['person', 'harness', 'model', 'tool'], N = lines.length, STEP = 1.5;
  let open = false, at = [], slim = false, r = 12;
  const start = () => open ? 1.6 : 0;
  const move = MOVE(box, { rest: 2.5, phases: () => lines.map((s, i) => [i ? start() + i * STEP : 0, `${i + 1}. ${s}`]), end: () => start() + N * STEP,
    measure(place, kit, W, block) {
      slim = block; r = slim ? 10 : W < 700 ? 7 : 15; const p = lanes.map(place), H = box.querySelector('.mv-field').clientHeight, mid = slim ? W / 2 : H / 2, a = slim ? p[0].b + 34 : open ? p[0].r + 50 : r * 2.6, b = slim ? H - 26 : W - r * 2.6;
      at = record.map(({ who }, i) => { const k = p[ORDER.indexOf(who)], u = a + (b - a) * i / (N - 1), v = slim ? (k.l + k.r) / 2 : k.y; return { u, v, mid }; }); },
    draw(t, { line, stroke, ball }) {
      const go = open ? 1 - (1 - part(t, .2, 1.3)) ** 3 : 0, pt = p => { const v = p.mid + (p.v - p.mid) * go; return slim ? [v, p.u] : [p.u, v]; }, P = at.map(pt), n = Math.max(0, (t - start()) / STEP), i = Math.min(N - 1, Math.floor(n)), k = ease(part(n - i, 0, .55));
      const path = line(...P); stroke(path, 1, 'l', { width: 3 });
      const far = i ? path.sum[i - 1] + (path.sum[i] - path.sum[i - 1]) * k : 0; stroke(path, far / path.long, 'name', { width: 7 });
      P.forEach((p, j) => { const me = record[j].who === 'model', past = j < i || j === i && k >= 1; ball(...p, r * (go && me ? 1.35 : .8), past ? 'name' : 'l'); if (go > .5 && me) stroke(line([p[0] - r * 1.9, p[1] + r * 2], [p[0] + r * 1.9, p[1] + r * 2]), (go - .5) * 2, 't', { width: 4 }); });
      const now = path.at(far / path.long); ball(...now, r * 2.4, 't', .15); ball(...now, r * 1.55, 't');
      lanes.forEach((e, j) => { e.classList.toggle('on', go > .5 && record[i].who === ORDER[j] && k > .8); e.style.opacity = go; });
    } });
  return () => { open = true; box.querySelector('.mv-field').classList.add('open'); move.restart(); };
};
