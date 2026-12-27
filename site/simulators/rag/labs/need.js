// Five questions that people ask an assistant, and five places where the answer can come from. The first one is solved.
lab('need', (box, data) => {
  const now = data.now, CASES = [
    { question: 'Every time I deploy a new version, users have to log in again', fact: 'There are 5,000 guides and incidents, and they change every week. The answer is in one or two of them.', right: 'rag', why: 1 },
    { question: 'How do I ask for a new laptop?', fact: 'There is one handbook of 12 pages. Everybody may read it, and it changes twice a year.', right: 'prompt', why: 0 },
    { question: 'How many orders were late last week?', fact: 'The orders are in a database, each one with two dates.', right: 'query', why: 2 },
    { question: 'Is payment-service down right now?', fact: 'The incidents of the past are in the documents. The state of now is in the monitoring.', right: 'tool', why: 3 },
    { question: 'What does HTTP 503 mean?', fact: 'It is a public standard, and your company did not change it.', right: 'model', why: 4 }];
  const WAYS = { model: ['The model alone', 'Only the question.'], prompt: ['All the documents, in the prompt', 'The question and every document, each time.'], rag: ['A search first: RAG', 'The question and the few pieces that a search found.'], query: ['A query to a database', 'The number that the database calculated.'], tool: ['A tool that asks a system', 'The state of the system at this moment.'] };
  const WHY = [
    { model: 'It does not know the rules of your company. It would describe how other companies do it.', prompt: 'Twelve pages fit, and there is nothing to keep in sync. Measure it, and stop here if it works.', rag: 'It would work. But you would build and operate a search to choose between pages that fit together in the prompt.', query: 'The answer is a paragraph of a handbook, and not a record.', tool: 'No system has a state that answers this.' },
    { model: 'It can give general advice about sessions. It does not know which setting your service uses.', prompt: 'If they do not fit, it is not possible. If they fit, you pay for all of them on each question, and a detail in the middle can be missed.', rag: 'The answer is in one or two guides of thousands. A search finds them, and the person can open the source.', query: 'The problem is described in sentences, and no column has it.', tool: 'A tool can say that the service works. It does not say why the users lost their session.' },
    { model: 'It never saw your orders.', prompt: 'A model that counts rows in a long text makes mistakes, and nobody can check the number.', rag: 'A search gives a few similar pieces, and a total needs all the rows. It would count the three that it found.', query: 'Compare two dates and count. The model can write the query, and the database gives the number.', tool: 'Near, if the tool runs this query. The state of now is not what they ask: it is a total of last week.' },
    { model: 'It cannot know what happens in your servers today.', prompt: 'All the documents together still speak about the past.', rag: `We tried it. The most similar document was “${now.title}”: “${now.text}” It is closed, and it is about another day.`, query: 'It works only if the state is written in a table each minute. Then it is a monitoring tool.', tool: `The monitoring says: ${now.status.state}, version ${now.status.version}, ${now.status.errors} of errors. The guide says how to repair it, and an incident can need both.` },
    { model: 'It is written in thousands of public pages. Ask for a link to the standard if the answer matters.', prompt: 'Your documents do not explain it, so they only add text to read.', rag: 'The search always returns something. It would give your incidents with a 503, and the question was what the code means.', query: 'There is nothing to calculate.', tool: 'It says if there is a 503 now, and not what it means.' }];
  const chosen = CASES.map((c, i) => i ? null : c.right); let at = 0;
  const list = picks(i => { at = i; draw(); }, 'The questions'), side = el('div', { className: 'm' }), sums = el('p', { className: 'sums', role: 'status' });
  function draw() {
    const c = CASES[at], way = chosen[at], good = way === c.right;
    list.draw(CASES.map((x, i) => [chosen[i] ? chosen[i] === x.right ? 'right' : '' : 'new', chosen[i] ? chosen[i] === x.right ? '✓' : '✗' : '?', x.question]), at);
    const ways = choices('Where should the answer come from?', Object.entries(WAYS).map(([id, [name]]) => [id, name]), id => { chosen[at] = id; draw(); side.querySelector('input:checked').focus({ preventScroll: true }); });
    ways.choose(way);
    side.replaceChildren(el('div', { className: 'facts' }, el('h3', { textContent: c.question }), el('p', { textContent: c.fact })), el('div', { className: 'wrap pad' }, ways),
      el('div', { className: 'facts end', role: 'status' }, ...way ? [el('h3', { textContent: 'The model receives' }), el('p', { textContent: WAYS[way][1] }), el('h3', { className: good ? 'good' : 'bad', textContent: good ? '✓ It fits this question' : '✗ We would not start here' }), el('p', { textContent: WHY[c.why][way] })] : [el('p', { textContent: 'Choose one, and see what the model would receive.' })]));
    const left = chosen.filter((w, i) => w !== CASES[i].right).length;
    sums.replaceChildren(el('b', { textContent: left ? left === 4 && chosen.filter(Boolean).length === 1 ? 'The first one is solved. Place the other four.' : `${left} to place.` : 'Five questions, and five places.' }), left ? '' : ' One assistant can need several of them. Separate the questions of your people by kind, and choose for each kind.');
  }
  box.replaceChildren(el('div', { className: 'g' }, el('div', {}, list), side), sums);
  draw();
});
