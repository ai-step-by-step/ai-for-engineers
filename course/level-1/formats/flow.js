// The twelve answers go to the program, and each check that is on can stop them. It plays again after each change
window.ROAD = () => {
  const box = document.querySelector('#gf'), posts = [...document.querySelectorAll('#fm-posts li')]; let stops = [], on = new Set(), X = [], top = 0, H = 0, r = 9;
  const pass = () => stops.filter(s => s < 0).length, move = MOVE(box, { rest: 2.5, phases: () => [[0, on.size ? `Twelve answers. Checks that are on: ${on.size} of 5.` : 'Twelve answers. No check is on.'], [5, on.size ? `${pass()} of 12 get to the program.` : 'The 12 get to the program. Nobody has looked at them.']], end: () => 6.4,
    measure(place, kit, W, block) { const p = posts.map(place); X = p.map(q => (q.l + q.r) / 2); top = p[0].b + 16; H = box.querySelector('.mv-field').clientHeight - top; r = block ? 7 : 10; },
    draw(t, { line, stroke, ball }) {
      const gap = H / 12; posts.forEach((e, k) => { const lit = on.has(k) || k === 5; e.classList.toggle('on', lit); stroke(line([X[k], top], [X[k], top + H]), 1, lit ? 't' : 'l', { width: lit ? 4 : 2 }); });
      stops.forEach((s, i) => { const y = top + gap * (i + .5), to = s < 0 ? X[5] - r - 6 : X[s] - r - 6, x = r + (to - r) * part(t, .3 + (i * 5 % 12) * .11, .3 + (i * 5 % 12) * .11 + 3.4 * (to / X[5])), out = s >= 0 && x >= to - .5; stroke(line([r, y], [x, y]), 1, out ? 'lost' : 'name', { width: 3, alpha: .55, dots: out }); ball(x, y, r, out ? 'lost' : 'name'); }); } });
  return (s, checks) => { const first = !stops.length; stops = s; on = checks; if (!first) move.restart(); };
};
