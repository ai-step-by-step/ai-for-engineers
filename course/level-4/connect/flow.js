// The trip of one question, with its message at each step. When it ends, the other way begins, until the reader chooses one
window.QUESTION = (STEPS, light) => {
  const PLACES = [['The model', 'Your program', 'Payments'], ['The model', 'Your program', 'MCP server', 'Payments']], EACH = 5.5, box = document.querySelector('#qf'), names = document.querySelector('#cn-names'), msg = document.querySelector('#cn-msg'); let way = 0, chosen = false, X = [], y = 0, r = 15, W = 0;
  const lay = () => { names.replaceChildren(...PLACES[way].map(n => { const s = document.createElement('span'); s.className = 'fl-box'; s.textContent = n; return s; })); light(way); }; lay();
  const move = MOVE(box, { rest: 3, phases: () => STEPS[way].map(([, , say], i) => [i * EACH, say]), end: () => STEPS[way].length * EACH, again() { if (!chosen) { way = 1 - way; lay(); } move.restart(); },
    measure(place, kit, w, block) { W = w; r = block ? 11 : 17; const p = [...names.children].map(place); X = p.map(q => (q.l + q.r) / 2); y = p[0].b + 44; },
    draw(t, { line, stroke, ball }) { const list = STEPS[way], i = Math.min(list.length - 1, Math.floor(t / EACH)), [a, b, , text] = list[i], u = ease(part(t, i * EACH + .3, i * EACH + 1.9)), back = b < a, w = line([X[a], y], [X[b], y]); stroke(line([X[0], y], [X.at(-1), y]), 1, 'l', { width: 3 }); X.forEach(x => ball(x, y, 6, 't2')); stroke(w, u, back ? 't' : 'name', { width: 7 }); ball(...w.at(u), r, back ? 't' : 'name'); [...names.children].forEach((e, k) => e.classList.toggle('now-on', k === (u > .9 ? b : a))); if (msg.textContent !== text) msg.textContent = text; } });
  return i => { chosen = true; way = i; lay(); move.restart(); };
};
