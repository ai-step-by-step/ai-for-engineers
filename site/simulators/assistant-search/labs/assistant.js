// One rule for each kind of question. Python made every result before; here we only choose and add.
lab('assistant', (box, data) => {
  const $ = query => box.querySelector(query);
  const LOOK = { exact: 'Exact lookup', keyword: 'Keyword search', semantic: 'Semantic search', limit: 'Semantic, only if it is similar enough', hybrid: 'Hybrid search', filtered: 'Hybrid, with filters', tool: 'Call the monitoring tool', model: 'Ask the model directly' };
  const NOTHING = { ask: 'Say it, and ask for more details', closest: 'Answer with the most similar documents', model: 'Ask the model directly' };
  const RULES = [['code', 'It has an error code', LOOK, 'hybrid'], ['problem', 'It describes a problem', LOOK, 'hybrid'], ['service', 'It has a service and a problem', LOOK, 'hybrid'], ['status', 'It asks for the status of now', LOOK, 'hybrid'], ['nothing', 'Nothing was found', NOTHING, 'closest'], ['texts', 'The guides', { plain: 'As they are', symptoms: 'With a section of symptoms' }, 'plain']];
  const rules = Object.fromEntries(RULES.map(([id, , , start]) => [id, start]));
  const KINDS = { code: 'an error code', problem: 'a problem', service: 'a service and a problem', status: 'the status of now' };
  const ENDS = { asked: 'It asked for more details, and the document exists.', unsupported: 'The model would answer without the right document.' };
  let set = 'test', before;

  function run() {
    const rows = data[set].map(q => { const way = q[rules.texts][rules[q.sent]], [read, end, calls] = way[way.length > 1 ? Object.keys(NOTHING).indexOf(rules.nothing) : 0]; return { ...q, read, end, calls }; });
    const count = end => rows.filter(r => r.end === end).length, of = rows.length;
    const result = { right: count('right'), asked: count('asked'), unsupported: count('unsupported'), calls: rows.reduce((n, r) => n + r.calls, 0) };
    const was = before && before.set === set ? before : null, past = name => was ? ` (before: ${was[name]})` : '';
    $('.shown').hidden = false; $('.stale').textContent = '';
    bars($('.bars'), [['right', 'Had what it needed'], ['asked', 'Asked, and the document exists'], ['unsupported', 'Would answer without evidence']].map(([id, name]) => ({ name: name + past(id), score: result[id], digits: 0, sent: id === 'unsupported', right: id === 'right' })), of);
    const lost = rows.filter(r => r.kind !== 'nothing' && r.kind !== r.sent).length;
    $('.calls').textContent = `${of} questions. Calls to a model: ${result.calls}${past('calls')}. Questions sent to the wrong rule: ${lost}.`;
    const good = set === 'test' && result.right >= 28 && result.unsupported <= 2;
    $('.verdict').className = `verdict ${good ? 'good' : ''}`;
    $('.verdict').textContent = set === 'fresh' ? 'These are the ones that nobody used to choose the rules. If they are worse, that is the honest number.' : good ? 'With these rules and guides, few combinations do better. Now say why each rule is there, and run the questions that we set apart.' : result.unsupported === 0 ? 'It never answers without evidence. The price is what it asks and could have answered. In which product would you accept that?' : 'Choose a failure, and ask: is it the rule, the search, or the document?';
    $('.fails').replaceChildren(...rows.filter(r => r.end !== 'right').map(r => el('li', {}, el('b', { textContent: r.text }), el('span', { textContent: `Your rule for: ${KINDS[r.sent]}${r.kind !== 'nothing' && r.kind !== r.sent ? `, and it was ${KINDS[r.kind]}` : ''}. ${r.read.length ? `It read: ${r.read.join(' · ')}.` : 'It read nothing.'} ${r.kind === 'nothing' && r.read.length ? 'No document has the answer. The search returned something, so your rule for “nothing was found” did not run.' : ENDS[r.end]}` }))));
    if (!$('.fails').children.length) $('.fails').append(el('li', { textContent: 'None.' }));
    before = { set, ...result };
  }

  $('.rules').replaceChildren(...RULES.map(([id, name, options, start]) => {
    const select = el('select', {}, ...Object.entries(options).map(([value, words]) => el('option', { value, textContent: words, selected: value === start })));
    select.addEventListener('change', () => { rules[id] = select.value; if (!$('.shown').hidden) $('.stale').textContent = 'You changed a rule. Run the evaluation again.'; });
    return el('label', {}, el('span', { textContent: name }), select);
  }));
  $('.evaluate').replaceChildren(button('Run the evaluation', run));
  pick(box.querySelector('[data-part="set"]'), [['test', 'The 34 questions'], ['fresh', 'The 13 that we set apart']], v => { set = v; if (!$('.shown').hidden) run(); });
});
