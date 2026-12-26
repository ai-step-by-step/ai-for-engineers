// One recorded stop, played again: what ran before it, what was on the disk, and where the second start begins. The cases are in data.js
(() => {
  const { $, make } = KIT, ROWS = { a: $('#rf-a'), d: $('#rf-d'), b: $('#rf-b') }, HEAD = { a: ['The model proposes', 'Lena reads it', 'It does'], d: ['The plan', 'The yes', 'The end'], b: ['The model proposes', 'Lena reads it', 'It does'] }, cell = {};
  for (const [k, row] of Object.entries(ROWS)) cell[k] = HEAD[k].map(h => { const c = make(row, 'div', '', 'rf-cell'); return { c, small: make(c, 'small', h), b: make(c, 'b') }; });
  let tell = () => {}, next = () => false, script = [], marks = [], end = 1, spot = {}, r = 6, big = 20, crash = [0, 0], slim = false, again2 = '';
  const set = (row, i, small, text, cls) => ({ row, i, small: small ?? HEAD[row][i], text, cls: cls ?? '' });
  /** From the record of one case to a list of moves: [from, to, kind, ...] */
  function build(rec) {
    const cut = rec.log.findIndex(l => l[0] === 'machine'), one = rec.log.slice(0, cut), two = rec.log.slice(cut + 1), find = (l, who) => l.find(x => x[0] === who)?.[1], level = ['nothing', 'only the yes', 'the plan and the yes', 'the plan and the yes, and it looks before it acts'].indexOf(rec.saved);
    const plan = find(one, 'model'), yes = find(one, 'person'), did = find(one, 'system'); let t = .2; script = []; const move = (row, i, words) => { script.push({ a: t, b: t + .75, kind: 'go', row, i, words }); t += .75; }, drop = (i, words, kept) => { script.push({ a: t, b: t + .7, kind: kept ? 'save' : 'miss', i, words }); t += kept ? .8 : .5; };
    marks = [[0, 'The agent works.']]; move('a', 0, set('a', 0, null, plan)); drop(0, set('d', 0, null, level >= 2 ? plan : 'Not saved', level >= 2 ? 'rf-kept' : 'rf-none'), level >= 2);
    if (yes) { move('a', 1, set('a', 1, 'Lena says', 'yes')); drop(1, set('d', 1, null, level >= 1 ? 'yes' : 'Not saved', level >= 1 ? 'rf-kept' : 'rf-none'), level >= 1); }
    if (did) { move('a', 2, set('a', 2, null, did)); drop(2, set('d', 2, null, 'Not written', 'rf-none'), false); }
    const at = did ? 2 : yes ? 1 : 0; script.push({ a: t, b: t + 1.9, kind: 'stop', i: at }); marks.push([t, 'The computer stops.']); t += 2.6; marks.push([t, 'It starts again.']); again2 = level === 0 || level === 1 && !yes ? 'Nothing useful was on the disk. It begins from zero.' : level === 1 ? 'It finds a yes on the disk, and not what the yes was for.' : level === 3 ? 'It takes what is on the disk, and looks before it acts.' : 'It takes what is on the disk, and does the rest another time.';
    const other = find(two, 'model'), again = find(two, 'person'), act = find(two, 'system'), look = find(two, 'code'), wrong = !rec.right;
    const rise = (i, words) => { script.push({ a: t, b: t + .8, kind: 'read', i, words }); t += .85; };
    if (other) move('b', 0, set('b', 0, 'The model proposes again', other, wrong ? 'rf-odd' : '')); else rise(0, set('b', 0, 'From the disk', plan, 'rf-read'));
    if (again) move('b', 1, set('b', 1, yes ? 'Lena reads it again' : 'Lena says', 'yes', '')); else rise(1, set('b', 1, 'From the disk', 'yes', 'rf-read'));
    move('b', 2, look ? set('b', 2, 'It looks', 'already done', '') : set('b', 2, did ? 'It does, again' : 'It does', act, wrong ? 'rf-odd' : '')); end = t + .5;
  }
  function measure(place, { line }, W) {
    slim = W < 700; r = slim ? 9 : 14; big = slim ? 17 : 28; for (const k of 'adb') spot[k] = cell[k].map(({ c }) => { const p = place(c); return [p.l + r + 2, p.t + r + 2]; }); spot.end = place(ROWS.a).r;
    spot.line = (p, q) => line(p, q);
  }
  function draw(t, { stroke, ball, cube }) {
    const done = {}, stop = script.find(s => s.kind === 'stop'); let run = null, off = stop ? part(t, stop.a + .35, stop.a + 1.1) : 0;
    for (const k of 'ab') { const [p, , q] = spot[k]; stroke(spot.line(p, [spot.end - 4, q[1]]), 1, 'l', { width: 2, alpha: .9 }); }
    for (const s of script) {
      if (t < s.a) break; const u = part(t, s.a, s.b);
      if (s.kind === 'go') { const to = spot[s.row][s.i], from = s.i ? spot[s.row][s.i - 1] : [to[0] - 1, to[1]], w = spot.line(from, to), odd = s.words.cls.includes('rf-odd'); stroke(w, ease(u), odd ? 'lost' : 'name', { width: 7, dots: odd, alpha: s.row === 'a' ? 1 - off * .65 : 1 }); run = u < 1 ? [...w.at(ease(u)), Math.min(1, s.i ? 1 : u * 4)] : [...to, 1]; if (u >= .85) done[s.row + s.i] = s.words; }
      if (s.kind === 'save') { const w = spot.line(spot.a[s.i], spot.d[s.i]); stroke(w, ease(u), 'name', { width: 5 }); if (u < 1) ball(...w.at(ease(u)), r * 1.15, 'name'); if (u > .85) done['d' + s.i] = s.words; }
      if (s.kind === 'miss') { stroke(spot.line(spot.a[s.i], spot.d[s.i]), ease(u) * .42, 'lost', { width: 5, dots: true }); if (u > .5) done['d' + s.i] = s.words; }
      if (s.kind === 'read') { const w = spot.line(spot.d[s.i], spot.b[s.i]); stroke(w, ease(u), 'name', { width: 5 }); if (s.i) stroke(spot.line(spot.b[s.i - 1], spot.b[s.i]), ease(u), 'name', { width: 7 }); run = [...w.at(ease(u)), 1]; if (u > .85) done['b' + s.i] = s.words; }
      if (s.kind === 'stop') { // it goes on a little, and breaks into small spheres
        const from = spot.a[s.i], far = (s.i < 2 ? spot.a[s.i + 1][0] : spot.end) - from[0], u1 = part(t, s.a, s.a + .35), x = from[0] + far * .55 * ease(u1), v = part(t, s.a + .35, s.b); stroke(spot.line(from, [from[0] + far * .55, from[1]]), ease(u1), 'lost', { width: 7, dots: true }); run = v ? null : [x, from[1], 1];
        if (v && v < 1) for (let i = 0; i < (slim ? 90 : 190); i++) { const a = i * 2.39996, d = (slim ? 130 : 330) * (.15 + (Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1) * .85) * (1 - (1 - v) ** 3); ball(x + Math.cos(a) * d, from[1] + Math.sin(a) * d * .8 + 26 * v * v, (slim ? 3 : 5) * (.5 + (i * .37 % 1) * .6) * (1 - v * .4), 't', 1 - v * v); } crash = [x, from[1]];
        if (v) { const [cx, cy] = crash, z = r * .8; for (const d of [-1, 1]) stroke(spot.line([cx - z, cy - z * d], [cx + z, cy + z * d]), 1, 'lost', { width: 7 }); }
      }
    }
    for (const k of 'adb') cell[k].forEach((c, i) => { const w = done[k + i]; if (w) { const paint = w.cls === 'rf-none' ? 'lost' : w.cls.includes('rf-odd') ? 'lost' : 'name'; ball(...spot[k][i], r * .8, paint, k === 'a' ? 1 - off * .65 : 1); } const cls = `rf-cell${w ? ` on ${w.cls}` : ''}`; if (c.c.className !== cls) { c.c.className = cls; c.small.textContent = w?.small ?? HEAD[k][i]; c.b.textContent = w?.text ?? ''; } });
    ROWS.a.classList.toggle('off', off > .5); { const on = marks[2]?.[0] ?? 0; $('.rf-field').classList.toggle('rf-out', !!stop && t > stop.a + .35 && t < on); } if (run) cube(Math.max(big, run[0]), run[1], big, { alpha: run[2], waves: t < end - .4 ? [t % 1.1, t % 1.1 + 1.1] : [], paint: 't' });
    const m = marks.filter(x => t >= x[0]).pop(); if (m) tell(m[1], t >= end - .4);
  }
  const NOTE = { 'The agent works.': 'Blue goes to the disk. What does not reach it is only in the memory of the computer.', 'The computer stops.': 'Everything in the memory disappears. Only the middle row stays.', 'It starts again.': '' };
  const move = MOVE($('#rf'), { phases: () => marks.map(([a, m]) => [a, NOTE[m] || again2]), end: () => end, measure, draw, start: false, rest: 3.5, again: () => { if (!next()) move.restart(); } });
  window.REPLAY = (rec, say, then) => { tell = say; next = then; build(rec); for (const k of 'adb') cell[k].forEach(c => { c.c.className = ''; }); $('#rf').classList.add('ready'); move.restart(); };
})();
