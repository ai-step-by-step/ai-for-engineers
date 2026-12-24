// Do you need a RAG at all? Five questions, and five ways to answer them.
lab('need', (box, data) => {
  const now = data.now, CASES = [
    { name: 'A small handbook', has: '12 pages', question: 'How do I ask for a new laptop?', fact: 'One handbook of 12 pages. Everybody may read it, and it changes twice a year.', right: ['prompt', 'fits'] },
    { name: 'Thousands of guides', has: '5,000 guides', question: 'Every time I deploy a new version, users have to log in again', fact: '5,000 guides and incidents, and they change every week.', right: ['rag', 'few'] },
    { name: 'A count', has: 'About orders', question: 'How many orders were late last week?', fact: 'The orders are in a database, each with two dates.', right: ['query', 'total'] },
    { name: 'What happens now', has: 'About now', question: 'Is payment-service down right now?', fact: 'Past incidents are in the documents. The state of now is in the monitoring.', right: ['tool', 'minute'] },
    { name: 'General knowledge', has: 'About a standard', question: 'What does HTTP 503 mean?', fact: 'It is a public standard, and your company did not change it.', right: ['model', 'public'] }];
  const LINES = { model: ['QM', 'MR'], prompt: ['QA', 'AR'], rag: ['QS', 'SF', 'FR'], query: ['QD', 'DE', 'ER'], tool: ['QD', 'DE', 'ER'] };
  const HOW = { model: 'The model answers from what it learned in its training.', prompt: 'The model receives all the documents with each question.', rag: 'A search chooses a few pieces, and the model reads only those.', query: 'The model asks your database, and code calculates.', tool: 'The model asks a system for its state at this moment.' };
  const READS = {
    model: ['Nothing of your company', 'It has no source to show, and it can sound sure and be wrong.'], prompt: ['All the documents, each time', 'There is no search that can fail. You pay for all the text on each question, and it must fit.'],
    rag: ['The few pieces that the search found', 'It works with many documents. If the search misses the right one, the model cannot know.'], query: ['The result of a query', 'The number is exact, and a person can repeat the query. It needs data with a structure.'], tool: ['The state of the system', 'It is as fresh as the system. It says what happens, and not how to repair it.'] };
  const WHY = [
    { model: 'It does not know the rules of your company. It would describe how other companies do it.', prompt: 'Twelve pages fit, and there is nothing to keep in sync. Measure it, and stop here if it works.', rag: 'It would work. But you would build and operate a search to choose between pages that fit together in the prompt.', query: 'The answer is a paragraph of a handbook, and not a record.', tool: 'No system has a state that answers this.' },
    { model: 'It can give general advice about sessions. It does not know which setting your service uses.', prompt: 'If they do not fit, it is not possible. If they fit, you pay for all of them on each question, and a detail in the middle can be missed.', rag: 'The answer is in one or two guides of thousands. A search finds them, and the person can open the source.', query: 'The problem is described in sentences, and no column has it.', tool: 'A tool can say that the service works. It does not say why the users lost their session.' },
    { model: 'It never saw your orders.', prompt: 'A model that counts rows in a long text makes mistakes, and nobody can check the number.', rag: 'A search gives a few similar pieces, and a total needs all the rows. It would count the three that it found.', query: 'Compare two dates and count. The model can write the query, and the database gives the number.', tool: 'Near, if the tool runs this query. The state of now is not what they ask: it is a total of last week.' },
    { model: 'It cannot know what happens in your servers today.', prompt: 'All the documents together still speak about the past.', rag: `We tried it. The most similar document was “${now.title}”: “${now.text}” It is closed, and it is about another day.`, query: 'It works only if the state is written in a table each minute. Then it is a monitoring tool.', tool: `The monitoring says: ${now.status.state}, version ${now.status.version}, ${now.status.errors} of errors. The guide says how to repair it, and an incident can need both.` },
    { model: 'It is written in thousands of public pages. Ask for a link to the standard if the answer matters.', prompt: 'Your documents do not explain it, so they only add text to read.', rag: 'The search always returns something. It would give your incidents with a 503, and the question was what the code means.', query: 'There is nothing to calculate.', tool: 'It says if there is a 503 now, and not what it means.' }];
  const WEAK = { usual: 'What others do says nothing about this question. Which fact of this case decides?', fits: 'How much text is it, and is the answer in it?', few: 'Is the answer written in a document? And are there so many that you must choose?', total: 'Is there something to calculate over many records?', minute: 'Would the answer be different in five minutes?', public: 'Could the model have read this before your company existed?' };
  const facts = i => el('p', { textContent: CASES[i].fact });

  decision(box, {
    names: CASES.map(c => c.name), first: 1, start: 'rag', asks: 'Someone asks your assistant', title: 'Where should the answer come from?', question: i => CASES[i].question,
    ways: [['model', 'The model alone'], ['prompt', 'All the documents, in the prompt'], ['rag', 'A search, and then the model: RAG'], ['query', 'A query to a database'], ['tool', 'A tool that sees the state of now']],
    reasons: [['fits', 'All of it fits in the prompt, and everybody may read it'], ['few', 'The answer is in a few pieces of many documents'], ['total', 'The answer is a calculation over records'], ['minute', 'The answer can change in a minute'], ['public', 'It is public knowledge, and not of our company'], ['usual', 'It is how most teams use their own documents']],
    agent: 'Your agent says: “I recommend a RAG. It is how most teams use their own documents.” Do you approve it?',
    path: [{ Q: ['Question', '', 0, 1.5], M: ['No documents', 'What it learned', 1.5, 0], A: ['All of them', 'In each prompt', 1.5, 1], S: ['Search', 'In the index', 1, 2], F: ['A few pieces', 'With their source', 2, 2], D: ['Your system', '', 1, 3], E: ['A fact', '', 2, 3], R: ['Assistant', '', 3, 1.5] }, ['QM', 'QA', 'QS', 'QD'], { height: 330, node: 64 }],
    how: way => HOW[way],
    view(i, way, open) {
      const good = way === CASES[i].right[0], tool = way === 'tool';
      return { on: new Set(LINES[way].flatMap(l => [...l])), lines: LINES[way], state: open ? { R: good ? 'ok' : 'no' } : {},
        words: { Q: CASES[i].has, D: tool ? 'Monitoring' : way === 'query' ? 'A query' : 'A query, or a tool', E: tool ? 'The state of now' : way === 'query' ? 'A number' : 'Exact', R: open ? good ? 'Has the facts' : 'Lacks the facts' : 'Reads, and answers' } };
    },
    left: (i, way) => [el('h3', { textContent: 'What you know about the case' }), facts(i), el('h3', { textContent: 'What the model reads' }), el('p', { textContent: `${READS[way][0]}. ${READS[way][1]}` })],
    answer: () => [],
    judge(i, way, reason) {
      const good = way === CASES[i].right[0], why = reason === CASES[i].right[1];
      return { good, title: good ? 'Your choice fits this case' : 'I would not start here', text: WHY[i][way], why, because: why ? good ? 'If that fact changes, change the choice.' : 'Now look for the option that fits it.' : WEAK[reason] };
    },
    sum: i => ['Start with what fits in the prompt.', 'Many documents, and a few that matter: that is a RAG.', 'A total needs all the rows.', 'A document says what happened. A tool says what happens now.', 'Not every question needs your documents.'][i],
    note: 'One assistant can need more than one of these. Look at the questions that people ask, separate them by kind, and choose for each kind.',
  });
});
