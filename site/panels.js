// What the practices of the design “panels” share. A practice is a box in the page, its data (computed by Python when the page is built), and one function.
const DATA = {};
const el = (tag, props = {}, ...children) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) k in e ? e[k] = v : e.setAttribute(k, v); e.append(...children.filter(c => c !== null && c !== undefined)); return e; };
const lab = (id, play) => { const box = document.getElementById(id); if (box) play(box, DATA[id]); };
document.querySelector('.steps [aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
const press = (box, chosen) => box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === chosen));

// The number with its comma, a table, a text with some parts marked, and one line that is right or not.
const number = n => n.toLocaleString('en-US');
const table = (head, rows) => el('div', { className: 'table', tabindex: 0 }, el('table', {}, el('thead', {}, el('tr', {}, ...head.map(t => el('th', { textContent: t })))), el('tbody', {}, ...rows.map(row => el('tr', {}, ...row.map(t => el('td', { textContent: t })))))));
const marked = (text, needs) => { const out = []; let rest = text; for (;;) { const at = needs.map(n => [rest.indexOf(n), n]).filter(x => x[0] >= 0).sort((a, b) => a[0] - b[0])[0]; if (!at) return [...out, rest]; out.push(rest.slice(0, at[0]), el('mark', { textContent: at[1] })); rest = rest.slice(at[0] + at[1].length); } };
const piece = (text, needs = []) => el('p', { className: 'piece', tabindex: 0 }, ...marked(text, needs));
const mark = (ok, text) => el('p', { className: ok ? 'good' : 'bad', textContent: `${ok ? '✓' : '✗'} ${text}` });
const more = (title, ...inside) => el('details', {}, el('summary', { textContent: title }), ...inside);

// The line of options above a practice. change receives the number of the option.
function tabs(names, change, start = 0) {
  const box = el('div', { className: 'tabs', role: 'group' }, ...names.map((name, i) => el('button', { type: 'button', textContent: name, 'aria-pressed': i === start, onclick: e => { press(box, e.currentTarget); change(i); } })));
  return box;
}

// Options with a title: only one, or with type 'checkbox' any number. choose(value) changes it from the code.
function choices(title, options, change, type = 'radio') {
  const name = `c${choices.count = (choices.count || 0) + 1}`, inputs = options.map(([value]) => el('input', { type, name, value, onchange: e => change(value, e.target.checked) }));
  const box = el('fieldset', { className: 'o' }, el('legend', { textContent: title }), el('div', {}, ...options.map(([, words], i) => el('label', {}, inputs[i], words))));
  box.choose = value => inputs.forEach(i => { i.checked = i.value === value; });
  return box;
}

// The path of a question: nodes {id: [name, words, column, row]} and lines "AB". draw({on, off, words, state, lines}) lights a part of it.
function path(nodes, lines, { columns = 4, height = 276, node = 70, press: click } = {}) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), box = el('div', { className: 'dg' }), shown = {};
  const rows = Math.max(...Object.values(nodes).map(n => n[3])) || 1;
  svg.setAttribute('aria-hidden', 'true'); box.append(svg);
  for (const [id, [name, words]] of Object.entries(nodes)) { shown[id] = el(click ? 'button' : 'div', click ? { type: 'button', onclick: () => click(id) } : {}, el('b', { textContent: name }), el('span', { textContent: words })); box.append(shown[id]); }
  let last;
  function draw(state) {
    last = state; const width = box.clientWidth, phone = width < 560, P = {}; if (!width) return;
    const on = id => state.on.has(id), h = phone ? 62 : node, w = phone ? (width - 16) / 2 : Math.min(186, (width - (columns - 1) * (width < 800 ? 26 : 44)) / columns);
    if (phone) {   // from top to bottom, and only what is on
      let y = 0;
      for (let c = 0; c < columns; c++) { const here = Object.keys(nodes).filter(id => on(id) && nodes[id][2] === c); here.forEach((id, i) => { P[id] = [here.length === 1 ? (width - w) / 2 : (i % 2) * (w + 16), y + Math.floor(i / 2) * (h + 12)]; }); if (here.length) y += Math.ceil(here.length / 2) * (h + 12) + 28; }
      box.style.height = `${y - 40}px`;
    } else { for (const [id, n] of Object.entries(nodes)) P[id] = [n[2] * (width - w) / (columns - 1), (state.rows?.[id] ?? n[3]) * (height - h) / rows]; box.style.height = `${height}px`; }
    for (const [id, e] of Object.entries(shown)) {
      const words = state.words?.[id], hide = !on(id) && (phone || state.off?.has(id));
      e.className = `nd ${on(id) ? 'on' : ''} ${hide ? 'off' : ''} ${on(id) && state.state?.[id] || ''}`;
      if (P[id]) e.style.cssText = `left:${P[id][0]}px;top:${P[id][1]}px;width:${w}px;height:${h}px;--dl:${state.still ? 0 : nodes[id][2] * .37}s`;
      e.lastChild.textContent = words ?? nodes[id][1];
      if (click) { e.disabled = !on(id); e.setAttribute('aria-pressed', state.chosen === id); }
    }
    svg.replaceChildren();
    const line = (a, z, lit) => {
      if (!P[a] || !P[z] || !lit && (phone || state.off?.has(a) || state.off?.has(z))) return;
      const A = P[a], B = P[z]; let d;
      if (Math.abs(A[1] - B[1]) < 2) { const right = A[0] < B[0], y = A[1] + h / 2; d = `M${right ? A[0] + w : A[0]} ${y}L${right ? B[0] : B[0] + w} ${y}`; }
      else if (phone || Math.abs(A[0] - B[0]) < 2 || B[0] < A[0]) { const down = A[1] < B[1], x0 = A[0] + w / 2, x1 = B[0] + w / 2, y0 = down ? A[1] + h : A[1], y1 = down ? B[1] : B[1] + h, m = (y0 + y1) / 2; d = `M${x0} ${y0}C${x0} ${m} ${x1} ${m} ${x1} ${y1}`; }
      else { const x0 = A[0] + w, x1 = B[0], y0 = A[1] + h / 2, y1 = B[1] + h / 2, m = (x0 + x1) / 2; d = `M${x0} ${y0}C${m} ${y0} ${m} ${y1} ${x1} ${y1}`; }
      const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('class', `eg ${lit ? 'on' : ''}`);
      if (lit) { p.setAttribute('pathLength', 1); p.style.setProperty('--dl', state.still ? '0s' : `${.1 + nodes[a][2] * .38}s`); }
      svg.append(p);
    };
    for (const l of lines) if (!state.lines.includes(l)) line(...l, false);
    for (const l of state.lines) line(...l, true);
  }
  let width = 0;
  new ResizeObserver(() => { if (last && box.clientWidth !== width) { width = box.clientWidth; draw({ ...last, still: true }); } }).observe(box);
  return { box, draw: state => { width = box.clientWidth; draw(state); }, again: () => draw(last) };
}

// A decision: a question, a choice, and a reason. Only then the evidence, and the reader can compare the other choices.
// d: names, asks, question(i), ways, title, reasons, agent, start, path, view(i, way, open), how(way), left(i, way), answer(i, way), judge(i, way, reason) with why: true, false, 'also' (true, and another reason decides), or 'against', wide(i, way), sum(i, way), note
function decision(box, d) {
  let i = d.first || 0, way = d.start, reason = null, open = false;
  const drawing = path(...d.path), caption = el('span', { role: 'status' }), evidence = el('div', { className: 'ev' }), wide = el('div', { className: 'wide', hidden: true });
  const question = el('b'), agent = el('p', { textContent: d.agent }), left = el('div', { className: 'rs' }), right = el('div', { className: 'an' }), big = el('b');
  const ways = choices(d.title, d.ways, v => { way = v; draw(); }), reasons = choices('Why?', d.reasons, v => { reason = v; open ? tell() : ready(); });
  const go = el('button', { type: 'button', className: 'go', onclick: () => { open = true; side.append(reasons); evidence.replaceChildren(left, right); draw(); left.tabIndex = -1; left.focus({ preventScroll: true }); } });
  const side = el('div', { className: 'd' }, el('p', { className: 'asks' }, d.asks, question), ways, agent);
  const ready = () => { go.disabled = !reason; go.textContent = reason ? 'See the evidence' : 'Choose a reason first'; };
  const name = () => d.ways.find(w => w[0] === way)[1];
  function tell() {
    const j = d.judge(i, way, reason);
    right.replaceChildren(...d.answer(i, way), el('div', { className: 'v' }, el('h3', { textContent: j.title, className: j.good ? 'good' : 'bad' }), el('p', { textContent: j.text }), el('p', {}, el('b', { textContent: j.why === 'against' ? 'It is true, and it speaks against your choice. ' : j.why === 'also' ? 'It is true, and it is not what decides here. ' : j.why ? 'Your reason is the one that decides. ' : 'Your reason is weak. ' }), j.because)));
  }
  function draw() {
    question.textContent = d.question(i); caption.textContent = d.how(way); agent.hidden = open; wide.hidden = !open || !d.wide;
    drawing.draw(d.view(i, way, open));
    if (open) { left.replaceChildren(...d.left(i, way)); tell(); if (d.wide) wide.replaceChildren(d.wide(i, way)); }
    else ready();
    reasons.querySelector('legend').textContent = `Why ${name()[0].toLowerCase()}${name().slice(1)}?`;
    big.textContent = open ? d.sum(i, way) : 'A choice and a reason, and then the evidence.';
  }
  function begin(n) {
    i = n; way = d.start; reason = null; open = false; ways.choose(way); reasons.choose(null);
    evidence.replaceChildren(el('div', { className: 'wait' }, reasons, go)); draw();
  }
  box.replaceChildren(tabs(d.names, begin, i), el('div', { className: 'g' }, side, el('div', { className: 'm' }, el('div', { className: 'fl' }, drawing.box, el('div', { className: 'cap' }, caption, el('button', { type: 'button', textContent: 'Replay', onclick: drawing.again }))), evidence)), wide);
  box.after(el('div', { className: 'sum' }, big, el('p', { textContent: d.note })));
  begin(i);
}
