// The forms of the moving diagrams of the guides, the notebooks, and the instructions for agents, over the engine move.js. Each page says in its own file what moves and what it means.
(() => {
  const make = (box, form, inside, style = '') => { box.classList.add('mv'); box.insertAdjacentHTML('afterbegin', `<div class="mv-field ${form}" style="${style}"><canvas aria-hidden="true"></canvas>${inside}</div>`); return box.querySelector('.mv-field'); };
  const write = (e, words) => { if (e.textContent !== words) e.textContent = words; }, sum = l => l.reduce((a, b) => a + b, 0), mix = (a, b, u) => a + (b - a) * u;
  const key = (box, items) => { if (items) box.insertAdjacentHTML('beforeend', `<ul class="mv-key">${items.map(([paint, words]) => `<li><i class="k-${paint}"></i>${words}</li>`).join('')}</ul>`); };
  /** The size of the spheres so that `most` of them fit in a place of w by h, and the seat of number k, from the bottom */
  const pile = (most, w, h, big = 24) => { let r = big, c; for (; r > 2.5; r -= .5) { c = Math.max(1, Math.floor(w / (r * 2.2))); if (Math.ceil(most / c) * r * 2.2 <= h) break; } return { r, seat: (p, floor, k, n) => { const wide = Math.min(c, n); return [(p.l + p.r) / 2 + (k % c - (wide - 1) / 2) * r * 2.2, floor - r - Math.floor(k / c) * r * 2.2]; } }; };

  /** Spheres that fall into groups. In each round, only the ones that change of group move.
   * bins: [[name, paint]]; rounds: [{ name, say, counts }] */
  const pour = (box, { bins, rounds, high = 400, hold = 2.4, keys }) => {
    const field = make(box, 'mo-pour', `<p class="mo-name"></p><div class="mo-bins" style="--n:${bins.length}">${bins.map(([name]) => `<div><b>0</b><span>${name}</span></div>`).join('')}</div>`, `--high:${high}px`), N = Math.max(...rounds.map(r => sum(r.counts))), D = 2.1 + hold, name = box.querySelector('.mo-name'), cells = [...box.querySelectorAll('.mo-bins>div')]; let before = null;
    const at = rounds.map(({ counts }) => { const left = [...counts], to = Array(N).fill(-1); before?.forEach((b, i) => { if (b >= 0 && left[b] > 0) { to[i] = b; left[b]--; } }); let b = 0; for (let i = 0; i < N; i++) { if (to[i] >= 0) continue; while (b < left.length && !left[b]) b++; if (b < left.length) { to[i] = b; left[b]--; } } before = to; const n = bins.map(() => 0); return to.map(b => b < 0 ? null : [b, n[b]++]); });
    let P, places, floor, W, top;
    MOVE(box, { rest: 3, phases: () => rounds.map((r, k) => [k * D, r.say]), end: () => rounds.length * D,
      measure(place, kit, w) { W = w; places = cells.map(place); top = place(name).b + 14; floor = Math.min(...places.map(p => p.t)) - 14; P = pile(Math.max(...rounds.flatMap(r => r.counts)), Math.min(...places.map(p => p.w)) - 6, floor - top - 40); },
      draw(t, { ball, stroke, line }) {
        const k = Math.min(rounds.length - 1, Math.floor(t / D)), u0 = t - k * D, landed = bins.map(() => 0), per = Math.floor(W / (P.r * 2.3)); write(name, rounds[k].name ?? '');
        places.forEach(p => stroke(line([p.l, floor + 4], [p.r, floor + 4]), 1, 'l', { width: 2 }));
        const spot = (j, i) => j >= 0 && at[j][i] ? P.seat(places[at[j][i][0]], floor, at[j][i][1], rounds[j].counts[at[j][i][0]]) : [P.r + (i % per) * P.r * 2.3, top + P.r + Math.floor(i / per) * P.r * 2.3];
        for (let i = 0; i < N; i++) { const s = (i * 7 % N) / N, u = ease(part(u0, .5 + s * .7, 1.3 + s * .7)), a = spot(k - 1, i), b = spot(k, i), to = at[k][i], from = k ? at[k - 1][i] : null, now = u > .5 ? to : from; if (u === 1 && to) landed[to[0]]++; else if (from && u < 1 && to?.[0] === from[0]) landed[to[0]]++; ball(mix(a[0], b[0], u), mix(a[1], b[1], u) - Math.sin(u * Math.PI) * (a[0] === b[0] ? 0 : 26), P.r, now ? bins[now[0]][1] : 't2', now ? 1 : .55); }
        cells.forEach((e, b) => write(e.firstChild, String(landed[b]))); } }); key(box, keys);
  };

  /** Spheres that travel to the end, and doors that stop some of them. posts: the names, and the last one is the end; paints: one for each sphere; rounds: [{ name, say, stop: [for each sphere, the number of its door, or -1], on }] */
  const gates = (box, { posts, paints, rounds, high = 430, keys, after }) => {
    make(box, 'mo-gates', `<p class="mo-name"></p><ol class="mo-posts" style="--n:${posts.length}">${posts.map(p => `<li><b>${p}</b><span></span></li>`).join('')}</ol>`, `--high:${high}px`); const name = box.querySelector('.mo-name'), li = [...box.querySelectorAll('.mo-posts li')], N = paints.length, D = 6.2; let X, top, H, r, out;
    MOVE(box, { rest: 3, phases: () => rounds.map((x, k) => [k * D, x.say]), end: () => rounds.length * D,
      measure(place, kit, W) { const p = li.map(place); X = p.map(q => (q.l + q.r) / 2); top = Math.max(...p.map(q => q.b)) + 16; H = box.querySelector('.mv-field').clientHeight - top - 4; out = p.at(-1); r = Math.min(W < 600 ? 7 : 11, H / N * .42); },
      draw(t, { line, stroke, ball }) {
        const k = Math.min(rounds.length - 1, Math.floor(t / D)), R = rounds[k], u0 = t - k * D, gap = H / N, held = posts.map(() => 0); write(name, R.name ?? '');
        li.forEach((e, j) => { const lit = j === posts.length - 1 || (R.on ? R.on.includes(j) : true); e.classList.toggle('on', lit); stroke(line([X[j], top], [X[j], top + H]), 1, lit ? 't' : 'l', { width: lit ? 4 : 2 }); });
        paints.forEach((paint, i) => { const s = R.stop[i], y = top + gap * (i + .5), to = (s < 0 ? X.at(-1) : X[s]) - r - 6, a = .3 + (i * 5 % N) / N * 1.3, x = mix(r, to, part(u0, a, a + 3 * (to / X.at(-1)))), done = x >= to - .5, kind = R.paint?.[i] ?? paint; if (done) held[s < 0 ? posts.length - 1 : s]++; stroke(line([r, y], [x, y]), 1, kind, { width: 3, alpha: .5, dots: kind === 'lost' }); ball(x, y, r, kind); });
        li.forEach((e, j) => write(e.lastChild, after ? after(held[j], j, k) : held[j] ? String(held[j]) : '')); } }); key(box, after ? keys : [...keys ?? [], ['t', 'A door, and how many it stops']]);
  };

  /** Two lists of the same things: each one goes from its place in the first to its place in the second. rows: [[before, after, paint]] */
  const cross = (box, { left, right, rows, says, most, marks = [], high = 520, keys }) => {
    make(box, 'mo-cross', `<p class="mo-l">${left}</p><p class="mo-r">${right}</p>${marks.map(([, words], i) => `<p class="mo-mark" data-m="${i}">${words}</p>`).join('')}`, `--high:${high}px`); let L, R, top, H, r, pitch;
    MOVE(box, { rest: 3, phases: () => says, end: () => says.at(-1)[0] + 3,
      measure(place, kit, W) { const l = place(box.querySelector('.mo-l')), F = box.querySelector('.mv-field').clientHeight; top = l.b + 48; H = F - top - 14; const c = {}; for (const [a, b] of rows) { c['a' + a] = (c['a' + a] ?? 0) + 1; c['b' + b] = (c['b' + b] ?? 0) + 1; } r = Math.min(W < 600 ? 6 : 10, H / (most - 1) * .48); pitch = Math.min(r * 2.15, W * .36 / Math.max(...Object.values(c))); L = W < 600 ? W * .3 : W * .24; R = W - r * 2; const y = p => top + H * (p - 1) / (most - 1); marks.forEach(([p], i) => { box.querySelector(`[data-m="${i}"]`).style.top = `${y(p) - 14}px`; }); },
      draw(t, { line, stroke, ball }) { const seen = {}, y = p => top + H * (Math.min(p, most) - 1) / (most - 1), side = (p, w) => { const k = seen[w + p] = (seen[w + p] ?? 0) + 1; return (k - 1) * pitch; };
        rows.forEach(([a, b, paint, when = 1], i) => { const xa = L + side(a, 'a'), xb = R - side(b, 'b'), w = line([xa, y(a)], [mix(xa, xb, .45), y(a), mix(xa, xb, .55), y(b), xb, y(b)]), u = ease(part(t, when + i * .05, when + 1.6 + i * .05)); stroke(w, u, paint, { width: paint === 't2' || paint === 'l' ? 2 : paint === 't' ? 3 : 5, alpha: paint === 't2' ? .5 : 1, dots: paint === 'lost' }); ball(...w.at(u), r, paint); }); } }); key(box, keys);
  };

  /** Lines that grow from left to right. series: [{ name, paint, values }], from 0 to 1 of the height; says: [[how far, sentence]]; ticks: words under the line */
  const curve = (box, { series, ticks, axis = '', says, high = 440, long = 9, marks = [], keys }) => {
    make(box, 'mo-curve', `${series.map((s, i) => `<p class="mo-end" data-s="${i}">${s.name}<b></b></p>`).join('')}<div class="mo-ticks">${ticks.map(x => `<span>${x}</span>`).join('')}<em>${axis}</em></div>`, `--high:${high}px`); const ends = [...box.querySelectorAll('.mo-end')]; let W, H, wide, ways, top = 34, small;
    MOVE(box, { rest: 3, phases: () => says.map(([u, words]) => [u * long, words]), end: () => long + 1.4,
      measure(place, { line }, w) { W = w; small = w < 600; const f = place(box.querySelector('.mo-ticks')); H = f.t - 16; wide = W - (small ? 92 : 230); const X = i => 10 + (wide - 10) * i / (ticks.length - 1); ways = series.map(s => line(...s.values.map((v, i) => [X(i), top + (H - top) * (1 - v)]))); box.querySelectorAll('.mo-ticks span').forEach((e, i) => { e.style.left = `${Math.max(X(i), e.offsetWidth / 2)}px`; e.hidden = small && ticks.length > 6 && i % 2 === 1; }); box.querySelector('.mo-ticks em').style.left = `${wide + 26}px`; },
      draw(t, { line, stroke, ball }) { const u = clamp(t / long), x = 10 + (wide - 10) * u; stroke(line([0, H], [wide, H]), 1, 'l', { width: 2 }); marks.forEach(([at, paint]) => { const X = 10 + (wide - 10) * at; if (u >= at) stroke(line([X, top], [X, H]), 1, paint, { width: 3, dots: true }); });
        const ys = series.map((s, i) => { const n = s.values.length - 1, k = Math.min(n - 1, Math.floor(u * n)), P = ways[i].pts, now = u * n >= n ? n : k, y = s.steps ? P[now][1] : mix(P[k][1], P[k + 1][1], u * n - k), done = line(...s.steps ? P.slice(0, now + 1).flatMap((p, j) => j ? [[p[0], P[j - 1][1]], p] : [p]) : P.slice(0, k + 1), [x, y]); stroke(done, 1, s.paint, { width: 5, dots: s.paint === 'lost' }); ball(x, y, small ? 8 : 12, s.paint); write(ends[i].lastChild, s.show ? s.show(s.values[s.steps ? now : Math.round(u * n)], s.steps ? now : Math.round(u * n)) : ''); return y; });
        const order = ys.map((y, i) => [y, i]).sort((a, b) => a[0] - b[0]); const at = {}; let low = -99, up = H - 4; for (const [y, i] of order) { const h = ends[i].offsetHeight; at[i] = Math.max(low, y - h / 2); low = at[i] + h + 6; } for (const [, i] of order.reverse()) { const h = ends[i].offsetHeight; at[i] = Math.max(0, Math.min(at[i], up - h)); up = at[i] - 6; ends[i].style.transform = `translate(${x + (small ? 14 : 26)}px,${at[i]}px)`; } } }); key(box, keys);
  };

  /** Which words look at which ones. scenes: [{ say, from, looks: [weight of each word], name }]. On a phone the words are in a column */
  const arcs = (box, { tokens, scenes, D = 4.6, keys }) => {
    make(box, 'mo-arcs', `<p class="mo-name"></p><ol>${tokens.map(x => `<li>${x}</li>`).join('')}</ol>${scenes.some(s => s.out) ? '<div class="fl-box now-on mo-come"><small>What comes out</small><b></b></div>' : ''}`); const li = [...box.querySelectorAll('li')], name = box.querySelector('.mo-name'); let P, slim;
    MOVE(box, { rest: 3, phases: () => scenes.map((s, k) => [k * D, s.say]), end: () => scenes.length * D,
      measure(place, kit, W) { P = li.map(place); slim = P.length > 1 && P[1].t >= P[0].b - 2; },
      draw(t, { line, stroke, ball }) { const k = Math.min(scenes.length - 1, Math.floor(t / D)), s = scenes[k], u0 = t - k * D; write(name, s.name ?? ''); const come = box.querySelector('.mo-come'); if (come) { write(come.lastChild, u0 > 2.6 ? s.out : '…'); come.classList.toggle('now-on', u0 > 2.6); }
        for (const [j, looks] of s.from === undefined ? s.all.entries() : [[s.from, s.looks]]) looks.forEach((w, i) => { if (w < .02 || i === j) return; const a = P[i], b = P[j], far = Math.abs(i - j), x = p => (p.l + p.r) / 2, up = Math.min(230, 40 + far * 20), W = slim ? line([a.r + 4, a.y], [a.r + 30 + far * 14, a.y, b.r + 30 + far * 14, b.y, b.r + 4, b.y]) : line([x(a), a.t - 4], [x(a), a.t - up, x(b), b.t - up, x(b), b.t - 4]), u = ease(part(u0, .4 + i * .08, 1.7 + i * .08)), top = w === Math.max(...looks); stroke(W, u, top && s.from !== undefined ? 'name' : 't2', { width: 1.5 + w * 14, alpha: .35 + w * .65 }); if (u > 0 && u < 1 || top && s.from !== undefined) ball(...W.at(u), 5 + w * 8, top ? 'name' : 't2'); });
        li.forEach((e, i) => { e.classList.toggle('now-on', s.from === i || !!s.on?.includes(i)); e.classList.toggle('fl-dim', !!s.dim?.includes(i)); }); } }); key(box, keys);
  };

  /** Boxes, and spheres that go from one to another. boxes: { name: [small words, large words] }; areas and columns place them on a computer; steps: [{ say, go: [[from, to, { paint, words, ... }]], on: [...], text: { box: words }, lost: [...], dim: [...] }]. cube: the box that has the agent */
  const flow = (box, { boxes, areas, columns, steps, D = 3.6, cube, gap = '46px 70px', keys, phone, tall, hide = [] }) => {
    make(box, `mo-flow${phone ? ' mo-two' : ''}${tall ? ' mo-tall' : ''}`, Object.entries(boxes).map(([id, [small, words]]) => `<div class="fl-box${id === cube ? ' mo-agent' : ''}" data-b="${id}" style="grid-area:${id}">${id === cube ? '<i></i>' : ''}<div>${small ? `<small>${small}</small>` : ''}<b>${words}</b></div></div>`).join(''), `--a:${areas.map(a => `'${a}'`).join(' ')};--c:${columns};--g:${gap};--pa:${(phone ?? []).map(a => `'${a}'`).join(' ')}`);
    const again = all => { all.forEach((x, i) => { const next = all.find((y, j) => j > i && y.way === x.way); if (next) x.off = next.a; }); return all; };   // a second time on the same way: the first line goes
    const s = id => `[data-b=${id}]`, came = [], tight = () => innerWidth <= 1040; steps.forEach((x, k) => (x.go ?? []).forEach(([, to], j) => { if (to === cube) came.push(k * D + 1.7 + j * .5); }));
    FLOW(box, slim => ({ phases: steps.map((x, k) => [k * D, x.say, s(x.look ?? x.go?.at(-1)?.[1] ?? x.on?.[0])]), end: steps.length * D,
      trips: again(steps.flatMap((x, k) => (x.go ?? []).map(([a, b, more = {}], j) => ({ way: a + b, from: more.out && !slim && !tight() ? [s(a), more.out] : s(a), to: more.in && !slim && !tight() ? [s(b), more.in] : s(b), a: k * D + .4 + j * .5, b: k * D + 1.7 + j * .5, keep: true, ...more })))),
      on: [...steps.flatMap((x, k) => [...(x.on ?? []).map(b => [s(b), 'now-on', k * D + 1.6, (k + 1) * D + (k === steps.length - 1 ? 9 : 0)]), ...(x.lost ?? []).map(b => { const next = steps.findIndex((y, j) => j > k && (y.text?.[b] || y.on?.includes(b))); return [s(b), 'fl-lost', k * D + 1.6, next < 0 ? 1e4 : next * D + 1.6]; }), ...(x.dim ?? []).map(b => [s(b), 'fl-dim', k * D, (k + 1) * D + (k === steps.length - 1 ? 9 : 0)])]), ...hide.map(b => [s(b), 'fl-hide', 0, Math.max(0, steps.findIndex(x => (x.go ?? []).some(g => g[1] === b) || x.on?.includes(b))) * D + 1.5])],
      words: Object.keys(boxes).map(id => [`${s(id)} b`, [[0, boxes[id][1].replace(/<.*?>/g, '')], ...steps.flatMap((x, k) => x.text?.[id] ? [[k * D + 1.6, x.text[id]]] : [])]]).filter(([, w]) => w.length > 1) }),
    { extra(t, kit, put) { if (!cube) return; const p = put(box.querySelector(`${s(cube)} i`)); kit.cube((p.l + p.r) / 2, p.y, p.h / 2 - 2, { waves: came.map(a => t - a).filter(a => a > 0 && a < 1.6), paint: 'name' }); } }); key(box, keys);
  };
  window.MOVES = { make, write, mix, sum, key, pile, pour, gates, cross, curve, arcs, flow };
})();
