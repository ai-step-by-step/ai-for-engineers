// Three failures that give no error, and what each signal shows.
lab('running', (box, data) => {
  const { prompt: p, model: m, job: j } = data;
  const GOOD = [['no', 'fixed'], ['fixed'], ['source']], RIGHT = [['silent'], ['silent'], ['truth']];
  const SEEN = [
    { errors: ['Errors', '0', '0', 'The time is almost the same.'], no: ['“Not found”', `${p.no[0]} of 26`, `${p.no[1]} of 26`, ''], fixed: ['Right answers', `${p.right[0]} of 26`, `${p.right[1]} of 26`, ''], source: ['Sections that are different', '0', '0', ''] },
    { errors: ['Errors', '0', '0', 'Both models give 384 numbers, so the database accepts them.'], no: ['“Not found”', 'We did not measure it', 'We did not measure it', 'It would go up if the prompt has an exit. If not, the model answers with the wrong text.'], fixed: ['Right section in the first three', `${m.found[0]} of 26`, `${m.found[1]} of 26`, ''], source: ['Sections that are different', '0', '0', 'The text is the same. Only the vectors are of another model.'] },
    { errors: ['Errors', '0', '0', 'A job that does not run gives no error.'], no: ['“Not found”', 'The same', 'The same', 'It finds the section, with the old rule.'], fixed: ['Right section in the first three', '26 of 26', '26 of 26', 'The questions find the old text, and the expected answer is old too.'], source: ['Sections that are different', '0', `${j.different}`, `The source says 60 days, and the index says 90.`] }];
  const WHY = [
    { errors: 'All the answers are 200 OK. A “not found” is not an error for your server.', no: 'From 0 to 11 in one day. It does not say which ones are false, and it tells you to look today, and not in a month.', fixed: 'The same 26 questions gave three right answers less. You see it before your users if you run them before each change.', source: 'The index is right. The change was in the prompt.' },
    { errors: 'Nothing fails. The vectors have the same size, and they are of two different spaces.', no: 'It depends on your prompt. It is a signal that something changed, and it is not the one that finds this.', fixed: 'From 26 to 4. It is the fastest way to see it, and it needs no model that writes.', source: 'The texts are the same. Save the name of the model next to each vector, and compare that too.' },
    { errors: 'A job that stopped does not send errors. Ask when it last finished, and not if it failed.', no: 'It answers, with a source, and with the rule of last month.', fixed: 'They pass, because the test also has the old rule. Tests get old with the documents.', source: 'It compares each text with its source, and it finds the one that is different. It needs no model.' }];
  const WEAK = { silent: 'It is true, and it also needs a place where today’s truth is.', people: 'Some will, days later. Most of them leave.', server: 'The server is well. The answers are not.', truth: 'It is true for a document that changed. Here the documents are the same.' };
  decision(box, {
    names: ['A stricter prompt', 'A new model', 'A job that stopped'], start: 'errors', asks: 'On Monday, and nobody tells you', title: 'What do you watch each day?', question: i => ['Somebody makes the instructions stricter.', 'The questions use a new model of embeddings, and the index keeps the old vectors.', 'The job that updates the index stopped, and a rule changed.'][i],
    ways: [['errors', 'Errors and time'], ['no', 'How many answers are “not found”'], ['fixed', 'The same questions, every night'], ['source', 'The index against the sources']],
    reasons: [['silent', 'A bad answer is also a 200 OK'], ['truth', 'Only the source knows what is true today'], ['people', 'People will tell us'], ['server', 'If the server is well, the assistant is well']],
    agent: 'Your agent says: “I have alerts for errors and for slow answers. All of it is green.” Do you approve it?',
    path: [{ D: ['Sources', '', 0, 0], I: ['Index', '', 1, 0], A: ['Answers', '200 OK', 2, 0], Y: ['Your alert', '', 3, 0] }, [], { height: 100 }],
    how: way => ({ errors: 'What you watch in any service.', no: 'A number of each day, compared with last week.', fixed: 'Questions with a known answer, against the real system.', source: 'A program that reads both sides and counts the differences.' })[way],
    view: (i, way, open) => ({ on: new Set('DIAY'), lines: ['DI', 'IA', way === 'source' ? 'IY' : 'AY'], words: { D: i === 2 ? 'A rule changed' : 'The same', I: i === 1 ? 'Old vectors' : i === 2 ? 'The old rule' : 'The same', Y: open ? GOOD[i].includes(way) ? 'It rings' : 'Silent' : 'Does it ring?' }, state: open ? { Y: GOOD[i].includes(way) ? 'ok' : 'no' } : {} }),
    left(i, way) { const [name, before, now, words] = SEEN[i][way]; return [el('h3', { textContent: name }), table(['Before', 'After'], [[before, now]]), words && el('p', { textContent: words })].filter(Boolean); },
    answer: (i, way) => [el('h3', { textContent: 'Do you find out today?' }), mark(GOOD[i].includes(way), GOOD[i].includes(way) ? 'Yes' : 'No')],
    judge(i, way, reason) { const good = GOOD[i].includes(way), why = RIGHT[i].includes(reason); return { good, title: good ? 'This signal sees it' : 'This signal does not see it', text: WHY[i][way], why, because: why ? good ? 'Now decide who receives the alert, and what they do.' : 'Now look for the signal that shows it.' : WEAK[reason] }; },
    sum: () => 'Three failures, zero errors, and not one signal that sees the three.',
    note: 'The numbers of the prompt and of the model are measured with our 26 questions. The job is a change in a copy of the sections.',
  });
});
