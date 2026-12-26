// The messages between the program and the bank, one after the other, from the steps that the page has just written
window.TRIP = () => {
  const box = document.querySelector('#bf'), EACH = 1.5; let steps = [], ways = [];
  const move = MOVE(box, { rest: 3.5, phases: () => steps.map(([, , said], i) => [i * EACH, said]), end: () => steps.length * EACH, look: i => steps[i]?.[0],
    measure(place, { line }) { ways = steps.map(([li, name]) => { const p = place(li), y = p.b - 10, back = name.startsWith('back'); return /own|in/.test(name) ? null : line([back ? p.r - 12 : p.l + 12, y], [back ? p.l + 12 : p.r - 12, y]); }); },
    draw(t, { stroke, ball }) { steps.forEach(([li, name], i) => { const a = i * EACH, w = ways[i], lost = name.includes('lost'), u = ease(part(t, a + .1, a + 1.2)) * (lost ? .55 : 1); li.style.opacity = part(t, a, a + .3); if (!w || t < a) return; stroke(w, 1, 'l', { width: 2 }); stroke(w, u, lost ? 'lost' : 'name', { width: 5, dots: lost }); ball(...w.at(u), lost ? 11 : 12, lost ? 'lost' : 'name'); }); } });
  return s => { const first = !steps.length; steps = s; if (!first) move.restart(); };
};
