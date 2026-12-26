// Two amounts, one dot for each order: what the team asked for, and what the command changes
(() => {
  const box = document.querySelector('#of'); let rows = [], w = 4, first = 0;
  MOVE(box, { rest: 4, phases: () => [[0, 'The team asked for the 61 orders of today.'], [2.6, 'The code looks in the system, and counts the ones that would change.'], [6.4, 'You compare two numbers. You do not need to know the command.']], end: () => 8,
    measure(place, { line }, W, block) {
      const a = place(box.querySelector('.pe-want')), b = place(box.querySelector('.pe-got')), H = box.querySelector('.mv-field').clientHeight; w = block ? 5.4 : 7.4; const gap = w * 1.6; rows = [];
      const fill = (n, p, end) => { const per = Math.floor((p.r - p.l - w) / gap); for (let y = p.b + 24, left = n; left > 0; y += gap, left -= per) rows.push(line([p.l + w, y], [p.l + w + (Math.min(per, left) - 1) * gap + .05, y])); }; fill(61, a); first = rows.length; fill(1204, b); },
    draw(t, { stroke }) { rows.forEach((l, i) => { const n = rows.length - first, u = i < first ? part(t, .4 + i * .15, 1.2 + i * .15) : part(t, 2.8 + (i - first) / n * 2.6, 3.4 + (i - first) / n * 2.6); stroke(l, u, i < first ? 't' : 'name', { width: w, dots: w * 1.6 - .1 }); }); box.querySelector('#pe-many').textContent = `${Math.round(1204 * part(t, 2.8, 5.8)).toLocaleString('en')} orders`; } });
})();
