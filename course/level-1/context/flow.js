// The lines of the day. The ones inside the window fall into the model, and the others stay where they are. It plays again when the reader moves the window
window.FEED = day => {
  const box = document.querySelector('#lf'); let from = '', path = [], r = 5, W = 0, inside = 0;
  const move = MOVE(box, { rest: 2.5, phases: () => [[0, `Your code sends ${inside} of ${day.length} lines.`], [3.4, `For the model, the other ${day.length - inside} do not exist.`]], end: () => 5,
    measure(place, { line }, w, block) { W = w; r = block ? 4 : 6.5; const m = place(document.querySelector('#cx-reads')), mid = (m.l + m.r) / 2, half = m.w * .38; path = day.map(([, x, e], i) => { const a = Math.max(r, Math.min(W - r, x * W)), y = r * 2 + (i * 7 % 5) * r * 2.3, b = mid + ((i * 13 % 21) / 10 - 1) * half; return line([a, y], [a, y + (m.t - y) * .6, b, y + (m.t - y) * .4, b, m.t]); }); },
    draw(t, { ball }) { let n = 0; day.forEach(([at, , e], i) => { const on = at >= from, k = on ? n++ : 0, u = on ? ease(part(t, .5 + k / inside * 1.6, 1.7 + k / inside * 1.6)) : 0; if (u < 1) ball(...path[i].at(u), e ? r * 1.35 : r, on ? 'name' : 't2', on ? 1 : .45); }); document.querySelector('#cx-reads').classList.toggle('now-on', t > 1.6); } });
  return at => { if (at === from) return; const first = !from; from = at; inside = day.filter(d => d[0] >= from).length; if (!first) move.restart(); };
};
