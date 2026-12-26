// Three nights run forward to the same ending, and then the way back starts. The step where each one began is marked only when the reader has found it
window.BACK = (names, nights, found) => {
  const box = document.querySelector('#tf'), list = box.querySelector('#tf-names'), cells = names.map((n, i) => { const li = document.createElement('li'); li.innerHTML = `<b>${i + 1}</b>`; li.append(n); list.append(li); return li; }); let X = [], Y = [], slim = false, r = 13;
  const all = () => found.size === nights.length, FOR = .85, HALF = names.length * FOR + 1, LONG = 1.15;
  const move = MOVE(box, { rest: 3, end: () => HALF + (names.length - 1) * LONG + 1.4,
    phases: () => [[0, 'Three nights, step by step.'], [(names.length - 1) * FOR, 'They all end in the same place: the alert is closed.'], [HALF, all() ? 'Go back until the first step that gave something wrong.' : 'To find where each one began, go back from the ending. What did this step receive? What did it give?'], ...(all() ? [[HALF + 5 * LONG + .2, 'Three nights, three different first steps.']] : [])],
    measure(place, kit, W, block) { slim = block; r = slim ? 9 : 15; const H = box.querySelector('.mv-field').clientHeight, p = cells.map(place); if (slim) { X = [0, 1, 2].map(i => W - 150 + i * 56); Y = p.map(k => k.y); } else { X = p.map(k => (k.l + k.r) / 2); const top = p[0].b + 46; Y = [0, 1, 2].map(i => top + i * (H - top - 30) / 2); } },
    draw(t, { line, stroke, ball }) {
      const N = names.length - 1, at = (n, i) => slim ? [X[n] + (i === N ? (1 - n) * 56 : 0), Y[i]] : [X[i], i === N ? Y[1] : Y[n]], back = Math.max(0, t - HALF) / LONG; let lit = -1;
      nights.forEach((night, n) => { const P = names.map((_, i) => at(n, i)), w = line(...P), u = Math.min(N, Math.max(0, t - n * .12) / FOR), k = Math.floor(u), f = Math.min(N, k + ease(part(u - k, .1, .9))), known = found.has(n), stop = known ? night.began : 0, g = N - Math.min(N - stop, Math.floor(back) + ease(part(back - Math.floor(back), 0, .6)));
        const far = v => { const i = Math.floor(v); return (w.sum[i] + ((w.sum[Math.min(N, i + 1)] - w.sum[i]) * (v - i))) / w.long; };
        stroke(w, 1, 'l', { width: 2 }); stroke(w, far(f), 'name', { width: 6, alpha: back ? .35 : 1 });
        if (back) stroke(line(...[...P].slice(Math.ceil(g)).reverse(), w.at(far(g))), 1, known ? 'lost' : 't', { width: 6, dots: known });
        P.forEach((p, i) => { ball(...p, r * .62, f >= i ? 'name' : 'l'); }); const p = w.at(far(back ? g : f)); if (back && known && g <= stop + .01) { ball(...p, r * 1.7, 'lost'); ball(...p, r * .9, 't'); } else ball(...p, r * 1.25, 't'); lit = back ? Math.round(g) : Math.round(f); });
      cells.forEach((c, i) => c.classList.toggle('on', (all() && back ? nights.some(n => n.began === i) && back > names.length - 1 - i : i === lit))); } });
  return () => { if (all()) document.querySelector('#three-r').after(box); move.restart(); };
};
