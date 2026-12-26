// The clock of the board: it goes through the minutes of the plan that is there now (sim.js). The plan changes only when the reader changes it
window.CLOCK = (box, rows, names) => {
  let r, spot = {}, line2 = [0, 0], slim = false; const MIN = .5, field = box.querySelector('.mv-field');
  const starts = () => [...new Set(Object.values(r.at).map(a => a[0]))].sort((a, b) => a - b), list = l => l.length > 1 ? `${l.slice(0, -1).join(', ')} and ${l.at(-1)}` : l[0];
  const move = MOVE(box, { rest: 2.5, end: () => r.end * MIN + .2, phases: () => [...starts().map(m => [m * MIN, `Minute ${m}. ${list(names.filter(([id]) => r.at[id][0] === m).map(([, n]) => `“${n}”`))}${m ? '' : ' first'}.`]), [r.end * MIN, `Minute ${r.end}. All of it ended, with ${r.refused} more cards refused.`]],
    measure(place, kit, W) { slim = W < 700; for (const { id, bar } of rows) { const track = bar.parentElement, p = place(track); spot[id] = { l: p.l, w: p.w, y: p.y, h: p.h }; } const o = place(rows[0].bar.parentElement), z = place(rows[rows.length - 1].bar.parentElement); line2 = [o.t - 18, z.b + 12]; },
    draw(t, { line, stroke, ball }) {
      const m = Math.min(r.end, t / MIN), any = spot[rows[0].id], x = any.l + any.w * m / 22, R = slim ? 9 : 13;
      for (const { id, li } of rows) { const [a, b] = r.at[id], s = spot[id], u = part(m, a, b), bad = r.bad[id]; li.classList.toggle('pf-done', m >= b); li.classList.toggle('pf-on', m >= a && m < b); if (u > 0) stroke(line([s.l + s.w * a / 22 + 6, s.y + s.h / 2 - 6], [s.l + s.w * b / 22 - 6, s.y + s.h / 2 - 6]), u, bad ? 'lost' : 'name', { width: 6, dots: !!bad }); }
      for (const s of Object.values(spot)) stroke(line([x, s.y - s.h / 2 - 7], [x, s.y + s.h / 2 + 7]), 1, 'name', { width: 3 }); ball(x, line2[0], R * .8, 'name'); for (const { id } of rows) { const [a, b] = r.at[id], s = spot[id]; if (m > a && m < b) { ball(x, s.y, R * 1.7, 'bg', .8); ball(x, s.y, R * 1.2, r.bad[id] ? 'lost' : 'name'); } } } });
  return { show(run) { const first = !r; r = run; if (!first) move.restart(); }, size: move.size };
};
