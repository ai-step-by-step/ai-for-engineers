// A race of words: each sphere is a word of the message, and all the messages are read at the same speed
window.RACE = words => {
  const box = document.querySelector('#wf'), rows = [...box.querySelectorAll('.pm-tips>div')], most = Math.max(...words), FAST = 17; let seat = [], r = 4;
  MOVE(box, { rest: 4, phases: () => [[0, 'Five messages, read at the same speed.'], [words[4] / FAST + .6, `The one that knows what a good result is ends after ${words[4]} words.`], [Math.min(...words.slice(0, 4)) / FAST + .6, 'With the famous tips, there is still text to read.']], end: () => most / FAST + 1.4,
    measure(place, kit, W, block) { const lines = block ? 4 : 3, per = Math.ceil(most / lines); seat = rows.map(e => { const p = place(e.querySelector('i')), gap = p.w / per; r = Math.min(gap * .42, p.h / lines * .4); return k => [p.l + gap * (Math.floor(k / lines) + .5), p.t + p.h / lines * (k % lines + .5)]; }); },
    draw(t, { ball }) { rows.forEach((e, i) => { const n = (t - .4) * FAST, done = n >= words[i]; e.querySelector('.b').style.opacity = done ? 1 : 0; for (let k = 0; k < words[i]; k++) { const [x, y] = seat[i](k), u = ease(n - k); if (u) ball(x + (1 - u) * 60, y, r, i === 4 ? 'name' : 't', u); } }); } });
};
