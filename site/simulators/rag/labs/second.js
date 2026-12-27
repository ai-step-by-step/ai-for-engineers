// Each line is a question: the place of its right document in the first search, and after a second look. Python made the scores.
lab('second', (box, d) => {
  const NS = 'http://www.w3.org/2000/svg', make = (tag, props) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(props)) e.setAttribute(k, v); return e; };
  let search = 'semantic', look = 0, asked = 0;
  const y = place => 34 + Math.log(place) / Math.log(d.documents) * 410, svg = make('svg', { viewBox: '0 0 700 470', preserveAspectRatio: 'none', role: 'img' }), lines = d.rows.map((_, i) => { const p = make('path', {}); p.addEventListener('click', () => { asked = i; draw(); }); return p; });
  const marks = el('div', { className: 'slope' }, svg), list = picks(i => { asked = i; draw(); }, 'The questions'), says = el('p', { className: 'says', role: 'status' }), tally = el('div', { className: 'tally' });
  list.classList.add('long');
  svg.append(make('path', { class: 'lim', d: `M60 ${(y(3) + y(4)) / 2}H640` }), ...[1, 2, 3, 5, 10, 25, 49].flatMap(n => [0, 1].map(s => { const t = make('text', { x: s ? 655 : 45, y: y(n) + 5, 'text-anchor': s ? 'start' : 'end' }); t.textContent = n; return t; })), ...lines);
  const line = (a, b) => `M60 ${a}C260 ${a} 440 ${b} 640 ${b}`;   // lines with the same places stay a little apart
  function draw() {
    const place = (r, l) => r[search][l], kind = r => place(r, look) < place(r, 0) ? 'up' : place(r, look) > place(r, 0) ? 'down' : '';
    d.rows.forEach((r, i) => { lines[i].setAttribute('d', line(y(place(r, 0) || 49) + (i % 9 - 4) * 2, y(place(r, look) || 49) + (i % 9 - 4) * 2)); lines[i].setAttribute('class', `${kind(r)} ${i === asked ? 'me' : ''}`); });
    svg.append(lines[asked]);
    const count = (l, k) => d.rows.filter(r => place(r, l) && place(r, l) <= k).length, up = d.rows.filter(r => kind(r) === 'up').length, down = d.rows.filter(r => kind(r) === 'down').length;
    svg.setAttribute('aria-label', `${up} documents go up, and ${down} go down`);
    tally.replaceChildren(...[[`${count(look, 1)}`, look ? `in place 1. Before: ${count(0, 1)}` : 'in place 1'], [`${count(look, 3)}`, look ? `in the first three. Before: ${count(0, 3)}` : 'in the first three'], [up, 'documents go up'], [down, 'documents go down']].map(([n, w]) => el('div', {}, el('b', { textContent: n }), w)));
    list.draw(d.rows.map(r => [{ up: 'right', down: '' }[kind(r)] ?? 'new', { up: '↑', down: '↓' }[kind(r)] || '=', r.question]), asked);
    const r = d.rows[asked];
    says.replaceChildren('The right document is ', el('b', { textContent: `“${r.right}”` }), `. First search: ${place(r, 0) ? `number ${place(r, 0)}` : 'not in the list'}. `, look ? `After the second look: ${place(r, look) ? `number ${place(r, look)}` : 'not in the list'}.${place(r, look) !== 1 ? ` The first one is “${r.first[search][look]}”.` : ''}` : 'Now turn on the second look.');
  }
  const first = choices('First search', [['semantic', 'By meaning'], ['hybrid', 'By meaning and by words']], v => { search = v; draw(); }), again = choices('A second model orders again', d.looks.map((n, i) => [String(i), n ? `The first ${n}` : 'Nothing']), v => { look = Number(v); draw(); });
  first.choose('semantic'); again.choose('0');
  box.replaceChildren(el('div', { className: 'bar wrap' }, first, again), tally, el('div', { className: 'g' }, el('div', {}, list), el('div', { className: 'm' }, says, marks, el('p', { className: 'sums', textContent: 'Each line is a question. At the left, the place of its right document in the first search, and at the right, after the second look. The assistant reads what is above the broken line.' }))));
  draw();
});
