// Nine ways to write the same action run to the wall that the reader chose. The results are the recorded ones
window.WALL = (() => {
  const box = document.querySelector('#nf'), field = box.querySelector('.mv-field'); let passed = [], lanes = [], rows = [], top = 0, foot = 0, r = 12, move;
  const make = () => MOVE(box, { rest: 3, phases: () => { const n = passed.filter(p => !p).length; return [[0, 'Nine ways to write the same action.'], [3.2, n === 9 ? 'None of the nine gets to the real payments.' : `${9 - n} of the nine ${n === 8 ? 'gets' : 'get'} to the real payments.`]]; }, end: () => 5,
    measure(place, kit, W, block) { r = block ? 10 : 13; rows = [...field.querySelectorAll('li')]; lanes = rows.map(e => place(e.querySelector('i'))); top = lanes[0].t - 14; foot = lanes.at(-1).b + 14; },
    draw(t, { line, stroke, ball }) {
      const mid = (lanes[0].l + lanes[0].r) / 2, any = passed.some(p => !p); if (innerWidth > 760) stroke(line([mid, top], [mid, foot]), 1, any ? 't' : 'l', { width: 8 });
      lanes.forEach((p, i) => { const ok = passed[i], a = .3 + i * .16, u = part(t, a, a + 1.9), end = ok ? p.r - r : mid - r - 6, x = p.l + r + (p.r - r * 2 - p.l) * ease(u), at = Math.min(x, end), out = !ok && x >= end; if (innerWidth <= 760) stroke(line([mid, p.y - 16], [mid, p.y + 16]), 1, any ? 't' : 'l', { width: 6 }); stroke(line([p.l + r, p.y], [at, p.y]), 1, out ? 'lost' : 'name', { width: 4, dots: out }); ball(at, p.y, r, out ? 'lost' : 'name'); rows[i].querySelector('span').style.opacity = part(t, a + 1.7, a + 2); }); } });
  return (name, p) => { passed = p; if (move) move.restart(); else move = make(); };
})();
