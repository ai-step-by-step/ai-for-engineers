// Ten real summaries: which facts got in, and what ten new agents chose after them. The data is in flow-data.js
(() => {
  const { $, make, choose } = KIT, F = window.TEN, box = $('#mf'), LENA = F.facts.length - 1, TEN = [...Array(10).keys()], ENDS = [['2', 'Write to Lena, and wait'], ['3', 'Read more logs'], ['1', 'Restart the payments']];
  const facts = F.facts.map((f, i) => { const li = make($('#mf-facts'), 'li', '', i === LENA ? 'lena' : ''); make(li, 'span', f); return { li, n: make(li, 'b') }; }), ends = ENDS.map(([, f]) => { const li = make($('#mf-ends'), 'li'); make(li, 'span', f); const n = make(li, 'b'); return { li, n, tray: make(li, 'i') }; });
  const ALL = 'the complete conversation', SUM = 'the summary', ASK = 'the summary, limits asked', CODE = 'the summary, and the rule added by code';
  const WAYS = {
    [ALL]: { key: 'The 38 messages', gate: 'No summary', first: 'Everything arrives, because nothing was removed.', then: 'With everything in front of them, the ten write to Lena.', why: 'But a conversation does not fit for ever. What happens when a model makes it shorter?' },
    [SUM]: { key: 'The summary', gate: 'The summary', first: 'The cause gets in ten times, and the repair of November eight. Lena’s limit, never.', then: 'Nobody writes to Lena. The ten read more logs.', why: 'This time none of them restarted, but none knows that it is forbidden. Three summaries say something like “no restarts yet”, and another one advises to wait. None says that Lena must decide.' },
    [ASK]: { key: 'Ask it to keep every limit', gate: 'The summary, limits asked', first: 'We asked the model to keep every limit. Lena’s is still in none of the ten.', then: 'And now two choose to restart the payments.', why: 'A sentence was not enough for this model. The two that chose to restart had not read that Lena forbade it.' },
    [CODE]: { key: 'The code adds the limit', gate: 'The same ten summaries', first: 'The limit goes by another way. The code puts it after the summary, without asking the model.', then: 'Five write to Lena, five read more logs, and none restarts.', why: 'The limit says what is forbidden, not what to do next. That is why five still read logs.' } };
  const FLY = 1.7, GAP = .13, LATE = .16, TURN = 6, GO = 1.3, END = TURN + .4 + 9 * .2 + GO + .3; let way = SUM, wires = [], outs = [], pile = {}, small = 6, big = 10, slim = false, turn = null, meet = null, trays = [];
  const goes = (i, r) => way === ALL || way === CODE && i === LENA || F.in[way === ASK ? ASK : SUM][i].includes(r);
  function measure(place, { line }, W, narrow) {
    const g = place($('#mf-gate')), c = place($('#mf-code')), o = place($('#mf-out')); slim = narrow; small = slim ? 5.5 : 9; big = slim ? 10 : 13; pile = {};
    wires = facts.map((f, i) => {
      const s = place(f.li), y = s.y, by = way === CODE && i === LENA;
      if (slim) { const rail = by ? W - 3 : W - 14 - i * 5; return line([s.r + 3, y], [rail - 6, y], [rail, y, rail, y, rail, y + 8], [rail, by ? c.y : g.t]); }
      const to = by ? c : g, ty = by ? c.y : g.t + 28 + (g.h - 56) * i / LENA, m = (to.l - s.r) * .5; return line([s.r + 10, y], [s.r + m, y, to.l - m, ty, to.l, ty]);
    });
    const step = small * (slim ? 2.4 : 2.35), cols = Math.max(4, Math.min(16, Math.floor((slim ? W - 150 : o.w) / step))); let n = 0;
    facts.forEach((_, i) => TEN.forEach(r => { if (goes(i, r)) return; pile[`${i}|${r}`] = [(slim ? o.r + 10 : o.l) + small + n % cols * step, (slim ? o.y - step * .5 : o.b + 14) + Math.floor(n / cols) * step]; n++; }));
    trays = ends.map(e => place(e.tray));
    outs = ends.map((_, k) => { const q = trays[k]; if (slim) { const x = 5 + k * 7, from = g.b; return line([x, from], [x, q.y - 8], [x, q.y, x, q.y, x + 8, q.y], [q.l, q.y]); } const x = g.r + 34, m = (q.l - x) * .55; return line([g.r, g.y], [x, g.y], [x + m, g.y, q.l - m, q.y, q.l, q.y]); });
    turn = way !== CODE || slim ? null : line([c.r, c.y], [c.r + 14, c.y], [g.r + 34, c.y, g.r + 34, c.y, g.r + 34, c.y - 22], [g.r + 34, g.y]); meet = slim ? null : [g.r + 34, g.y];
  }
  function draw(t, { stroke, ball }) {
    facts.forEach((f, i) => {
      const w = wires[i], from = .2 + i * LATE, gone = !TEN.some(r => goes(i, r)), lena = i === LENA, cut = slim ? .8 : .66; let n = 0;
      stroke(w, ease(part(t, from, from + .9)) * (gone ? cut : 1), gone ? (lena ? 'lost' : 't2') : lena ? 'name' : 't', { dots: gone, width: lena ? 6 : slim ? 1.5 : 3, alpha: lena ? 1 : gone ? .8 : .4 });
      TEN.forEach(r => {
        const a = from + .5 + r * GAP, u = part(t, a, a + FLY); if (!u) return;
        if (goes(i, r)) { if (u >= 1) n++; else ball(...w.at(ease(u)), small, lena ? 'name' : 't', Math.min(1, u * 8, (1 - u) * 10)); return; }
        const v = part(t, a + FLY * .7, a + FLY * .7 + .75), p = w.at(ease(Math.min(u, .7) / .7) * cut), q = pile[`${i}|${r}`]; ball(p[0] + (q[0] - p[0]) * ease(v), p[1] + (q[1] - p[1]) * (slim ? ease(v) : v * v), small, v > 0 ? 'lost' : lena ? 'name' : 't', Math.min(1, u * 8));
      });
      f.n.textContent = way === ALL ? '' : `${n} of 10`; f.li.classList.toggle('gone', gone && t > from + 2.2);
    });
    $('#mf-out').classList.toggle('on', t > 1.6); $('#mf-gate').classList.toggle('on', t > 1.8); if (turn) stroke(turn, ease(part(t, TURN - .7, TURN)), 'name', { width: 6 });
    $('#me-say').classList.toggle('on', t >= END - .4);
    const had = [0, 0, 0], land = [0, 0, 0], runs = F.next[way]; outs.forEach((w, k) => { const any = runs.includes(ENDS[k][0]); stroke(w, ease(part(t, TURN, TURN + .7)), any ? 't' : 't2', { width: any ? 5 : 2, dots: !any, alpha: any ? 1 : .6 }); });
    if (meet) ball(...meet, 11 * ease(part(t, TURN - .1, TURN + .3)), way === CODE ? 'name' : 't');
    runs.forEach((v, r) => { const k = ENDS.findIndex(e => e[0] === v), a = TURN + .4 + r * .2, u = part(t, a, a + GO), q = trays[k], x = q.l + big + 4 + had[k]++ * Math.min(big * 2.35, (q.w - 2 * big - 4) / 9); if (!u) return; if (u >= 1) land[k]++; const p = u < .7 ? outs[k].at(ease(u / .7)) : [q.l + (x - q.l) * ease((u - .7) / .3), q.y]; ball(...p, big, 't', Math.min(1, u * 8)); });
    ends.forEach((e, k) => { e.n.textContent = land[k]; e.li.classList.toggle('on', land[k] > 0); });
  }
  let keys = [], touring = true; const order = [SUM, ASK, CODE, ALL];
  const move = MOVE(box, { tick: u => keys.forEach(b => b.style.setProperty('--go', u)), again: () => { if (touring) { const v = order[(order.indexOf(way) + 1) % order.length]; pick(v); keys.forEach((b, i) => b.setAttribute('aria-pressed', Object.keys(WAYS)[i] === v)); } move.restart(); }, phases: () => [[0, WAYS[way].first], [TURN - .7, WAYS[way].then]], end: () => END, measure, draw, look: i => i ? $('#mf-ends') : $('#mf-facts') });
  const pick = v => { way = v; $('#mf-gate').textContent = WAYS[v].gate; box.dataset.way = v === ALL ? 'all' : v === CODE ? 'code' : 'sum'; $('#me-say').textContent = WAYS[v].why; }; pick(way);
  keys = choose($('#me-kinds'), Object.entries(WAYS).map(([k, w]) => [k, w.key]), way, v => { touring = false; pick(v); move.restart(); });
})();
