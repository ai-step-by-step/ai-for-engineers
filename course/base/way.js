// The path of a level, above its list: a sphere goes from lesson to lesson, to the challenge. Its names come from the list, so it has no words of its own. Each level has its own road.
(() => {
  const box = document.getElementById('mv'), field = box.querySelector('.mv-field'), wave = u => .5 - .5 * Math.cos(u * Math.PI * 2);
  const ROADS = {   // from 0 to 1: across, and down
    1: u => [u, .12 + .76 * wave(u * 1.5)],                                                              // word after word
    2: u => { const a = Math.PI * (4 * u - 1); return [.14 + .72 * u - .14 * Math.sin(a), .5 + .4 * Math.cos(a)]; },   // the loop of an agent
    3: u => { const d = u * 3.6; return d < 1 ? [d, .08] : d < 1.8 ? [1, .08 + (d - 1) / .8 * .84] : d < 2.8 ? [2.8 - d, .92] : [0, .92 - (d - 2.8) / .8 * .5]; },   // around the frame
    4: u => { const n = 3, k = Math.min(n - 1, Math.floor(u * n)), f = u * n - k; return f < .6 ? [(k + f / .6) / n, k % 2 ? .88 : .12] : [(k + 1) / n, k === n - 1 ? .12 : (k % 2 ? .88 - .76 * (f - .6) / .4 : .12 + .76 * (f - .6) / .4)]; },   // from system to system
    5: u => [u, .5 + .42 * Math.sin(u * Math.PI * 4) * (1 - u * .92)],                                         // several ways that come together
    6: u => { const n = last, k = Math.min(n - 1, Math.floor(u * n)), f = u * n - k; return [(k + Math.min(1, f / .65)) / n, .92 - .84 * (k + Math.max(0, (f - .65) / .35)) / n]; } };   // up, one step at a time
  const stops = [...document.querySelectorAll('.ix a')].filter(a => !/(-notebook|-guide|extraction)\/$/.test(a.getAttribute('href'))).map(a => ({ kind: a.querySelector('small').textContent, name: a.querySelector('b').textContent, about: a.querySelector('span').textContent }));
  const last = stops.length - 1, STEP = 2.6, road = ROADS[box.dataset.level];
  stops.forEach(s => { const e = s.label = document.createElement('i'); e.className = 'way-n'; e.setAttribute('aria-hidden', 'true'); e.textContent = s.kind.match(/^\S+ (\d+)$/)?.[1] ?? s.kind; field.append(e); });
  const phases = stops.map((s, i) => [i ? i * STEP - STEP + 1.1 : 0, `${s.kind}. ${s.name}${/[?!]$/.test(s.name) ? '' : '.'} ${s.about}`]), end = last * STEP + 1.6;
  let way, at, size;
  MOVE(box, { phases: () => phases, end: () => end,
    measure(place, { line }, W) {
      size = W < 600 ? 20 : 24; const H = field.clientHeight, side = Math.min(90, W * .13), top = 56, n = 240, points = Array.from({ length: n + 1 }, (_, i) => { const [x, y] = road(i / n); return [side + x * (W - side * 2), top + y * (H - top - 46)]; });
      way = line(...points); at = stops.map((_, i) => way.at(last ? i / last : 0));
      // each name goes to the free place nearest to its own point: not on the road, where the cube passes, and not on another name
      const put = []; stops.forEach((s, i) => { const [x, y] = at[i], w = s.label.offsetWidth, h = s.label.offsetHeight, far = 30; let best, low = 1e9;
        [[0, -1], [0, 1], [-1, -1], [1, -1], [1, 0], [-1, 0], [-1, 1], [1, 1]].forEach(([a, b], k) => { const l = x + a * (far + w / 2) - w / 2, t = y + b * (far + h / 2) - h / 2, in_ = (p, m) => p[0] > l - m && p[0] < l + w + m && p[1] > t - m && p[1] < t + h + m;
          const bad = k + way.pts.filter(p => in_(p, 25)).length * 6 + at.filter((p, j) => j !== i && in_(p, 30)).length * 40 + put.filter(q => q[0] < l + w + 6 && q[0] + q[2] > l - 6 && q[1] < t + h + 4 && q[1] + q[3] > t - 4).length * 200 + (l < 0 || l + w > W || t < 0 || t + h > H ? 400 : 0); if (bad < low) { low = bad; best = [l, t, w, h]; } });
        put.push(best); s.label.style.left = `${Math.max(0, Math.min(W - best[2], best[0]))}px`; s.label.style.top = `${best[1]}px`; });
    },
    draw(t, { stroke, ball, cube }) {
      const k = Math.min(last, Math.floor(t / STEP)), f = Math.min(1, Math.max(0, (t - k * STEP - 1.1) / (STEP - 1.1))), go = last ? Math.min(1, (k + (k < last ? f * f * (3 - 2 * f) : 0)) / last) : 1;
      stroke(way, 1, 'l', { width: 3 }); stroke(way, go, 'name', { width: 6 });
      stops.forEach((s, i) => { const here = go * last >= i - .001, big = here ? 11 : 8; ball(...at[i], big, here ? 'name' : 't2'); s.label.classList.toggle('on', here); });
      cube(...way.at(go), size);
    } });
})();
