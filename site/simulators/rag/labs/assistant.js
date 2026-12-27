// One rule for each kind of question. Python made every result before; here we only choose and add.
lab('assistant', (box, data) => {
  const LOOK = { exact: 'Exact lookup', keyword: 'Keyword search', semantic: 'Semantic search', limit: 'Semantic, only if it is similar enough', hybrid: 'Hybrid search', filtered: 'Hybrid, with filters', tool: 'Call the monitoring tool', model: 'Ask the model directly' };
  const NOTHING = { ask: 'Say it, and ask for more details', closest: 'Use the most similar ones', model: 'Ask the model directly' };
  const RULES = [['code', 'It has an error code', LOOK, 'hybrid'], ['problem', 'It describes a problem', LOOK, 'hybrid'], ['service', 'It has a service and a problem', LOOK, 'hybrid'], ['status', 'It asks for the status of now', LOOK, 'hybrid'], ['nothing', 'Nothing was found', NOTHING, 'closest'], ['texts', 'The guides', { plain: 'As they are', symptoms: 'With a section of symptoms' }, 'plain']];
  const KINDS = { code: 'an error code', problem: 'a problem', service: 'a service and a problem', status: 'the status of now' }, MARK = { right: ['✓', 'It had what it needed'], asked: ['?', 'It asked, and the document exists'], unsupported: ['!', 'It would answer without evidence'] };
  const rules = Object.fromEntries(RULES.map(([id, , , start]) => [id, start]));
  let set = 'test', before = null, now = null, chosen = null;
  const tally = el('div', { className: 'tally', role: 'status' }), kinds = el('ul', { className: 'kinds' }), one = el('div', { className: 'one' });

  function run() {
    const rows = data[set].map(q => { const way = q[rules.texts][rules[q.sent]], [read, end, calls] = way[way.length > 1 ? Object.keys(NOTHING).indexOf(rules.nothing) : 0]; return { ...q, read, end, calls }; });
    const count = end => rows.filter(r => r.end === end).length;
    before = now; now = { set, right: count('right'), asked: count('asked'), unsupported: count('unsupported'), calls: rows.reduce((n, r) => n + r.calls, 0) };
    const change = k => { const d = before?.set === set ? now[k] - before[k] : 0; return d ? el('i', { textContent: `${d > 0 ? '+' : '−'}${Math.abs(d)}` }) : null; };
    tally.replaceChildren(...[['right', `of ${rows.length} had what they needed`], ['asked', 'asked, and the document exists'], ['unsupported', 'would answer without evidence'], ['calls', 'calls to a model']].map(([k, words]) => el('div', {}, el('b', {}, String(now[k]), change(k)), words)));
    if (!rows.some(r => r.text === chosen)) chosen = (rows.find(r => r.end !== 'right') || rows[0]).text;
    kinds.replaceChildren(...RULES.slice(0, 4).map(([id, name]) => {
      const mine = rows.filter(r => r.sent === id), lost = rows.filter(r => r.kind === id && r.sent !== id).length;
      return el('li', {}, el('span', { textContent: name }), el('div', { className: 'dots' }, ...mine.map(r => el('button', { type: 'button', className: r.end, textContent: MARK[r.end][0], title: r.text, 'aria-label': `${r.text}. ${MARK[r.end][1]}`, 'aria-pressed': r.text === chosen, onclick: e => { chosen = r.text; kinds.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === e.currentTarget)); show(r); } }))), el('span', { textContent: [mine.length || !lost ? `${mine.filter(r => r.end === 'right').length} of ${mine.length}` : '', lost ? `${lost} went to another rule` : ''].filter(Boolean).join(', ') }));
    }));
    show(rows.find(r => r.text === chosen));
    const fewer = before?.set === set ? before.calls - now.calls : 0, same = fewer && before.right === now.right;
    const good = set === 'test' && now.right >= 28 && now.unsupported <= 2;
    advice.textContent = set === 'fresh' ? 'These are the ones that nobody used to choose the rules. If they are worse, that is the honest number.' : good ? 'With these rules and guides, few combinations do better. Now say why each rule is there, and run the questions that we set apart.' : now.unsupported === 0 ? 'It never answers without evidence. The price is what it asks and could have answered. In which product would you accept that?' : same ? `The same score, with ${Math.abs(fewer)} ${fewer > 0 ? 'fewer' : 'more'} calls to a model. ${rules.code === 'exact' && rules.nothing === 'closest' ? 'The code that does not exist still gets the most similar text: look at the rule “Nothing was found”.' : 'Is it worth it?'}` : 'Choose a failure, and ask: is it the rule, the search, or the document?';
  }
  function show(r) {
    const lost = r.kind !== 'nothing' && r.kind !== r.sent;
    const end = r.end === 'right' ? r.kind === 'nothing' ? 'No document has the answer, and it said so.' : 'It had what it needed.' : r.kind === 'nothing' && r.read.length ? 'No document has the answer. The search returned something, so your rule for “nothing was found” did not run.' : r.end === 'asked' ? 'It asked for more details, and the document exists.' : 'The model would answer without the right document.';
    one.replaceChildren(el('p', { className: 'q', textContent: r.text }), el('p', { className: r.end === 'right' ? 'good' : r.end === 'asked' ? '' : 'bad', textContent: end }), el('p', { textContent: r.read.length ? `It read: ${r.read.join(' · ')}.` : 'It read nothing.' }), el('p', { textContent: `Your rule for: ${KINDS[r.sent]}${lost ? `. And it was ${KINDS[r.kind]}, so the code sent it to the wrong rule` : ''}.` }));
  }
  const advice = el('b');
  const side = el('div', { className: 'd rules' }, ...RULES.map(([id, name, options, start]) => el('label', { className: 'rule' }, el('span', { textContent: name }), el('select', { onchange: e => { rules[id] = e.target.value; run(); } }, ...Object.entries(options).map(([value, words]) => el('option', { value, textContent: words, selected: value === start }))))));
  box.replaceChildren(tabs(['The 34 questions', 'The 13 that we set apart'], i => { set = i ? 'fresh' : 'test'; run(); }), el('div', { className: 'g' }, side, el('div', { className: 'm' }, tally, kinds, one)));
  box.after(el('div', { className: 'sum' }, advice, el('p', { textContent: 'Each mark is a question. Choose one to see what the assistant read. No model writes here: we look at what a model would read.' })));
  run();
});
