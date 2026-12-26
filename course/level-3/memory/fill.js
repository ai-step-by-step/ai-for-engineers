// The 38 real messages fill what the model can read, and then they must fit in six lines. The texts are in data.js
(() => {
  const { $, make } = KIT, box = $('#cf-box'), talk = window.DATA.talk, N = talk.length, chips = talk.map(([who, text]) => { const c = make(box, 'div', '', `cf-chip cf-${who.toLowerCase()}`); make(c, 'b', who); c.append(` ${text.split('\n')[0]}`); return c; }), slots = [...Array(6).keys()].map(i => make(box, 'div', String(i + 1), 'cf-slot'));
  const EACH = .12, FLY = .75, FULL = N * EACH + FLY, PRESS = FULL + 1.3, SIX = PRESS + 2, END = SIX + 1; let at = [], to = [], W = 0, H = 0;
  function measure(place, _, w) {
    W = w; const slim = w < 760, high = slim ? 32 : 46, gap = slim ? 6 : 8, rows = slim ? 13 : 7; w -= 6; H = rows * (high + gap) + gap; box.style.height = `${H}px`; at = [];
    for (let r = 0; r < rows; r++) { const row = talk.filter((_, i) => Math.floor(i * rows / N) === r), size = row.map(([, t]) => 5 + Math.sqrt(t.length)), sum = size.reduce((a, b) => a + b, 0), room = w - gap * (row.length + 1); let x = gap; row.forEach((_, i) => { const wide = size[i] / sum * room; at.push([x, gap + r * (high + gap), wide]); x += wide + gap; }); }
    const cols = slim ? 1 : 2, line = slim ? 46 : 64, wide = Math.min(w - 24, slim ? w : 1000) / cols - 10, left = (w - cols * (wide + 10)) / 2, top = (H - 6 / cols * (line + 12)) / 2; to = slots.map((_, i) => [left + i % cols * (wide + 10), top + Math.floor(i / cols) * (line + 12), wide, line]);
    chips.forEach((c, i) => { c.style.width = `${at[i][2]}px`; c.style.height = `${high}px`; }); slots.forEach((s, i) => { s.style.cssText = `left:${to[i][0]}px;top:${to[i][1]}px;width:${to[i][2]}px;height:${line}px`; });
  }
  function draw(t) {
    chips.forEach((c, i) => { const [x, y, w] = at[i], a = i * EACH, u = 1 - (1 - part(t, a, a + FLY)) ** 3, p = ease(part(t, PRESS + (i % 9) * .05, PRESS + 1.25 + (i % 9) * .05)), q = to[i % 6], fx = q[0] + (q[2] - w) / 2, shake = t > FULL && t < PRESS ? Math.sin(t * 38 + i) * 1.6 : 0; c.style.transform = `translate(${x + (1 - u) * (W * .9 + 80) + (fx - x) * p + shake}px,${y - (1 - u) * 120 + (q[1] + q[3] / 2 - 20 - y) * p}px) rotate(${(1 - u) * 14}deg) scale(${1 - p * .7},${1 - p * .5})`; c.style.opacity = Math.min(1, u * 5) * (1 - part(p, .72, 1)); });
    slots.forEach((s, i) => { const u = ease(part(t, PRESS + .9 + i * .1, PRESS + 1.5 + i * .1)); s.style.opacity = u; s.style.transform = `scale(${.8 + u * .2})`; }); box.classList.toggle('full', t > FULL && t < PRESS + .5);
  }
  MOVE($('#cf'), { phases: () => [[0, 'The conversation grows. The model reads all of it, each time.'], [FULL - .1, 'Now it is full. Not one more message fits.'], [PRESS, 'It becomes a short summary, and the rest disappears. Which six lines would you keep?']], end: () => END, measure, draw, rest: 3.5 });
})();
