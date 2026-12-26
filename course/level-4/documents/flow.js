// The real search: each sphere is one of the 36 guides, at its measured distance from the question. First the closest one goes to the model; then the code takes out the old ones, and the search is the same
window.SEARCH = (D, names) => {
  const $ = q => document.querySelector(q), box = $('#df'), G = D.guides, files = Object.keys(G); let Q = D.qs[0], chosen = false, seats = {}, slim = false, r = 11, base = 0, top = 0, door = [0, 0], out = 0, turn = 0;
  const order = () => Q.order.map(o => o[0]), title = n => G[n][0], valid = () => order().filter(n => !G[n][2]);
  const SAY = () => { const right = valid()[0] === Q.new; return [[0, `${files.length} guides, some of them old. The search compares each one with the question.`], [4, `The closest one goes to the model. It is the old one: “${title(Q.old)}”.`], [7.6, `Again. Now the code first takes out the ${files.filter(n => G[n][2]).length} old ones.`], [11, right ? `The closest one is now the valid one: “${title(Q.new)}”.` : `The closest one is about something else: “${title(valid()[0])}”. The right one is third, so one result is not enough.`]]; };
  const move = MOVE(box, { rest: 3, phases: SAY, end: () => 14, again() { if (!chosen) { turn = (turn + 1) % D.qs.length; Q = D.qs[turn]; } move.restart(); },
    measure(place, kit, W, block) {
      slim = block; r = slim ? 9 : W < 1200 ? 13 : 15; const q = place($('#df-q')), m = place($('#df-model')), H = box.querySelector('.mv-field').clientHeight, o = place($('.df-old')); base = q.b + (slim ? 150 : 200); out = o.t - r - 6; door = slim ? [W / 2, m.t] : [m.l, m.y];
      const right = slim ? W - r * 2 : m.l - 130, near = Object.fromEntries(Q.order), low = Math.min(...Q.order.map(x => x[1])), high = Math.max(...Q.order.map(x => x[1])), put = []; seats = {};
      files.forEach((n, i) => { const x = r * 1.6 + (right - r * 3) * (near[n] - low) / (high - low); let k = 0, y = base; while (put.some(([a, b]) => Math.hypot(a - x, b - y) < r * 2.15)) { k++; y = base + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * r * .5; } put.push([x, y]); const cols = slim ? 18 : 36, gap = Math.min((slim ? W : m.l - 40) / cols, r * 2.6); seats[n] = { x, y, sx: r * 1.4 + (i % cols) * gap, sy: q.b + (slim ? 40 : 60) + Math.floor(i / cols) * r * 2.6, drop: [x, out - (i % 2) * r * 1.1] }; }); top = right; },
    draw(t, { line, stroke, ball }) {
      $('#df-q').textContent = `“${Q.q}”`; stroke(line([0, base], [top, base]), 1, 'l', { width: 2 }); const a = Q.order[0][0], b = valid()[0], second = t >= 7.6; let reads = '';
      Q.order.forEach(([n], i) => { const s = seats[n], old = G[n][2], paint = n === Q.new ? 'name' : old ? 'lost' : 't2', go = ease(part(t, .5 + i * .045, 1.9 + i * .045)); let x = s.sx + (s.x - s.sx) * go, y = s.sy + (s.y - s.sy) * go - Math.sin(go * Math.PI) * 24, z = n === Q.new || n === Q.old ? r * 1.35 : r;
        const pick = (from, to) => { const u = ease(part(t, from, to)); if (!u) return; const w = line([s.x, s.y], slim ? [s.x, s.y + 70, door[0], door[1] - 70, door[0], door[1]] : [s.x + (door[0] - s.x) * .5, s.y, s.x + (door[0] - s.x) * .5, door[1], door[0], door[1]]); stroke(w, u, old ? 'lost' : 'name', { width: 7, dots: !!old }); [x, y] = w.at(u); if (u > .95) reads = title(n); };
        if (!second && n === a) pick(4.4, 5.8); if (second && old) { const u = ease(part(t, 8 + i * .03, 9.4 + i * .03)); x += (s.drop[0] - x) * u; y += (s.drop[1] - y) * u; } if (second && n === b) pick(11.3, 12.7);
        ball(x, y, z, paint); });
      const m = $('#df-model'); m.classList.toggle('now-on', !!reads); if ($('#df-reads').textContent !== reads) $('#df-reads').textContent = reads; $('.df-old').style.opacity = part(t, 8, 9); } });
  return i => { chosen = true; turn = i; Q = D.qs[i]; move.restart(); };
};
