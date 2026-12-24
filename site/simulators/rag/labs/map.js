// The system grows with each level, and each part is a decision with its page. The text comes from the tables of this page.
lab('map', (box, levels) => {
  const NODES = { Documents: ['Documents', 'What you have', 0, 0], Extraction: ['Extraction', 'Their text', 1, 0], Chunks: ['Chunks', 'Where to cut', 2, 0], Embeddings: ['Embeddings', 'What is similar', 3, 0], Storage: ['Storage', 'Kept up to date', 4, 0],
    Question: ['Question', 'From a person', 0, 1], Conversation: ['Conversation', 'And that one?', 1, 1], Search: ['Search', 'What to read', 2, 1], 'Re-ranking': ['Re-ranking', 'A second look', 3, 1], Answers: ['Answers', 'With sources', 4, 1],
    Operation: ['Operation', 'Each day', 2, 2], 'Real use': ['Real use', 'What fails', 3, 2], Permissions: ['Permissions', 'Who may read', 1, 2], Testing: ['Testing', 'Your questions', 4, 2] };
  const SHORT = { Documents: 'D', Extraction: 'X', Chunks: 'C', Embeddings: 'E', Storage: 'I', Question: 'Q', Conversation: 'H', Search: 'S', 'Re-ranking': 'R', Answers: 'A', Operation: 'O', 'Real use': 'U', Permissions: 'P', Testing: 'T' }, LONG = Object.fromEntries(Object.entries(SHORT).map(([a, b]) => [b, a]));
  const LINES = [['DX', 'XC', 'CE', 'ES', 'QS', 'SA', 'AT'], ['DX', 'XC', 'CE', 'EI', 'IS', 'QH', 'HS', 'SA', 'AT', 'TU'], ['DX', 'XC', 'CE', 'EI', 'IS', 'QH', 'HS', 'PS', 'SR', 'RA', 'AT', 'TU', 'UO']];
  let level = 0, chosen;
  const at = el('div', { className: 'at', role: 'status' }), side = el('div', { className: 'd' }), upTo = () => levels.slice(0, level + 1).flatMap(l => l.decisions);
  const drawing = path(Object.fromEntries(Object.entries(SHORT).map(([name, id]) => [id, NODES[name]])), [], { columns: 5, height: 276, press: id => choose(LONG[id]) });

  function choose(name) {
    chosen = name;
    const d = upTo().find(x => x.name === name), on = new Set(['D', 'Q', ...upTo().map(x => SHORT[x.name])]);
    drawing.draw({ on, off: new Set(Object.values(SHORT)), lines: LINES[level], chosen: SHORT[name], still: true, words: level ? {} : { E: 'And the index' } });
    drawing.box.querySelectorAll('button').forEach(b => { if (['Documents', 'Question'].includes(b.firstChild.textContent)) b.disabled = true; });
    side.querySelectorAll('input').forEach(i => { i.checked = i.value === name; });
    at.replaceChildren(el('h3', { textContent: d.question }), el('p', {}, el('b', { textContent: 'You choose between' }), `${d.options}.`), el('p', {}, el('b', { textContent: 'Look here when' }), `${d.when}.`), el('a', { className: 'go', href: d.href.replace('.md', '.html'), textContent: `Open ${d.name.toLowerCase()}` }));
  }
  function show(n) {
    level = n; const l = levels[n];
    side.replaceChildren(el('p', { textContent: l.about }), choices(n ? 'This level adds' : 'You decide', l.decisions.map(d => [d.name, d.name]), choose), ...l.next ? [el('p', {}, el('b', { textContent: 'Go on when ' }), l.next)] : []);
    choose(l.decisions[n ? 0 : 3].name);
  }
  box.replaceChildren(tabs(levels.map((l, i) => `${i + 1}. ${l.name}`), show), el('div', { className: 'g' }, side, el('div', { className: 'm' }, el('div', { className: 'fl' }, drawing.box), at)));
  show(0);
});
