// The recorded run on the map: in each turn the model asks, the requests go down to the places, and the text comes back up
window.LOOK = (D, chip, tell) => {
  const box = document.querySelector('#mp'), model = document.querySelector('#ch-model'), run = D.run, N = run.length, AT = [0, 5, 12.5, 19.5], MORE = 'Turn 4. It asks for nothing more. It saves its proposal, and writes.'; let ways = [], led, shown = -1, r = 11;
  MOVE(box, { rest: 6, phases: () => [...run.map(([say], i) => [AT[i], say]), [AT[N], MORE]], end: () => AT[N] + 1.5,
    measure(place, { line }, W, block) {
      r = block ? 9 : 12; const m = place(model), y = m.b; ways = run.map(([, list]) => list.map(([p]) => { const c = place(chip[p]), x = (c.l + c.r) / 2, a = Math.max(m.l + 30, Math.min(m.r - 30, x)); return line([a, y], [a, y + (c.t - y) * .55, x, y + (c.t - y) * .45, x, c.t]); }));
      const [a, b] = D.led.map(p => place(chip[p])), x = c => (c.l + c.r) / 2; led = a.r < b.l ? line([a.r, a.y], [a.r + (b.l - a.r) / 2, a.y, a.r + (b.l - a.r) / 2, b.y, b.l, b.y]) : line([x(a), a.b], [x(a), a.b + 60, x(b), b.t - 60, x(b), b.t]); },
    draw(t, { stroke, ball }) {
      let at = N; while (t < AT[at]) at--; if (at !== shown) { shown = at; tell(at); }
      run.forEach(([, list], k) => list.forEach(([p], i) => { const a = AT[k] + .3 + i * .12, go = ease(part(t, a, a + 1.3)), back = ease(part(t, a + 2, a + 3.3)), here = k === at && go > .95; chip[p].className = here ? 'now' : go > .95 ? 'seen' : ''; if (t < a) return; const w = ways[k][i], off = k < at; stroke(w, go, 'name', { width: off ? 2 : 5, alpha: off ? .3 : 1 }); if (!off) ball(...w.at(back ? 1 - back : go), back ? r * 1.25 : r, back ? 't' : 'name'); }));
      model.classList.toggle('now-on', at === N || t - AT[at] < .5 || t - AT[at] > 3.2); if (at >= N - 1) stroke(led, ease(part(t, AT[N - 1], AT[N - 1] + 1)), 'name', { width: 5 }); } });
};
