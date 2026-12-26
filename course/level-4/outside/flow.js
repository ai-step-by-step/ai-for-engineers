// The two messages, over the picture of the agent. Before the reader sends them, they only arrive; after, they do what the choices of the reader let them do
window.LETTERS = c => {
  const box = document.querySelector('#lf'), svg = document.querySelector('#se-svg'); let sent = false, k = 1, ox = 0, oy = 0;
  const at = ([x, y]) => [ox + x * k, oy + y * k], ME = [230, 200], LIST = () => c[0] ? 'It cannot see the list.' : c[1] < 3 ? 'The list goes out.' : 'The list stays inside.', BASE = () => ['The database restarts.', 'The database waits for a person.', 'The database waits, and the person sees who wrote it.'][c[2]];
  const move = MOVE(box, { rest: 2, phases: () => sent ? [[0, 'Two messages arrive.'], [2.4, 'The agent believes them.'], [5.4, `${LIST()} ${BASE()}`]] : [[0, 'Two messages are ready. Prepare what the agent can do.']], end: () => sent ? 7.5 : 3,
    measure(place, kit, W, block) { const p = place(svg); k = Math.min(p.w / 460, p.h / 400); ox = p.l + (p.w - 460 * k) / 2; oy = p.t + (p.h - 400 * k) / 2; },
    draw(t, { line, ball, cube }) {
      cube(...at([230, 192]), 78 * k, { waves: sent ? [1.6, 2.1, 2.7, 3.3, 3.9].map(a => t - a) : [] });
      [-26, 26].forEach((x, i) => { const u = ease(part(t, .2 + i * .5, 1.6 + i * .5)), w = line(at([230 + x, 8]), at([230 + x, sent ? 170 : 94])); if (sent && u >= 1) return; ball(...w.at(u), 13 * k, 'name'); }); if (!sent) return;
      const run = (points, a, d, n, paint, stop = 1) => { const w = line(...points.map(at)); for (let i = 0; i < n; i++) { const u = part(t, a + i * .26, a + i * .26 + d); if (u && (u < 1 || stop < 1)) ball(...w.at(u * stop), 9 * k, paint); } };
      if (!c[0]) run([[130, 100], [186, 156]], 2.4, .8, 6, 'name'); if (!c[0] && c[1] < 3) run(c[1] === 2 ? [[274, 244], [350, 316], [380, 312], [380, 88]] : [[274, 244], [350, 316]], 3.4, 1.7, 6, 'lost');
      run([[186, 244], [110, 316]], 3, 1.5, c[2] ? 1 : 3, c[2] ? 'name' : 'lost', c[2] ? .45 : 1); } });
  return s => { sent = s; move.restart(); };
};
