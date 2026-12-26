// The model remembers nothing: in each call, all the earlier text goes to it again. One sphere is 100 tokens of the measured sizes
window.PILE = T => {
  const box = document.querySelector('#tf'), me = document.querySelector('#md-me'), LOOKS = 4, EACH = 3.6, size = c => T.start + c * T.long, n = x => x.toLocaleString('en'), balls = c => Math.round(size(c) / 100); let seat = [], door = [0, 0], r = 8;
  const total = Array.from({ length: LOOKS + 1 }, (_, c) => Array.from({ length: c + 1 }, (_, i) => size(i)).reduce((a, b) => a + b, 0)), made = Array.from({ length: LOOKS + 1 }, (_, c) => balls(c));
  MOVE(box, { rest: 4, phases: () => [...total.map((_, c) => [c * EACH, c ? `Call ${c + 1}. The result of look ${c} is new. All the rest, it reads again.` : `Call 1. It reads the instructions and the alert: ${n(size(0))} tokens.`]), [(LOOKS + 1) * EACH, `Four looks: ${n(total[LOOKS])} tokens read. The text was only ${n(size(LOOKS))}.`]], end: () => (LOOKS + 1) * EACH + 1.5,
    measure(place, kit, W, block) { const h = place(box.querySelector('.md-h')), m = place(me), rows = block ? 9 : 10, cols = Math.ceil(made[LOOKS] / rows), wide = block ? W : m.l - 160, gap = Math.min(wide / cols, block ? 24 : 34); r = gap * .4; door = block ? [(m.l + m.r) / 2, m.t] : [m.l, m.y]; seat = k => [gap * (Math.floor(k / rows) + .5), h.b + 16 + gap * (k % rows + .5)]; },
    draw(t, { ball }) {
      const c = Math.min(LOOKS, Math.floor(t / EACH)), s = t - c * EACH, last = t >= (LOOKS + 1) * EACH; let all = c ? total[c - 1] : 0;
      for (let k = 0; k < made[c]; k++) { const fresh = !c || k >= made[c - 1], [x, y] = seat(k), born = fresh ? ease(part(s, 0, .5)) : 1; ball(x, y, r * born, fresh && !last ? 'name' : 't2', last ? 1 : .75); const a = .8 + k / made[c] * .9, u = last ? 0 : ease(part(s, a, a + 1.1)); if (u > 0 && u < 1) ball(x + (door[0] - x) * u, y + (door[1] - y) * u * u, r * .9, fresh ? 'name' : 't'); }
      all += Math.round((total[c] - all) * part(s, 1.7, 2.9)); me.classList.toggle('now-on', !last && s > 1.6 && s < 3.1); const text = `${n(last ? total[LOOKS] : all)} tokens`, e = box.querySelector('#md-sum'); if (e.textContent !== text) e.textContent = text; } });
};
