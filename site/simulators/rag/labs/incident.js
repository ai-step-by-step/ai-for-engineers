// An incident with a green dashboard. The reader opens the checks, names the cause, stops the harm, and chooses what will ring next time.
lab('incident', (box, d) => {
  const { arrives: A, right: R, no: X, of: N } = d, list = items => el('ol', {}, ...items.map(t => el('li', { textContent: t })));
  const CASES = ['model', 'prompt', 'job'], COLUMNS = ['A new model', 'Stricter instructions', 'The job stopped'], after = ['Another Monday: the same green, another cause', 'The third one'];
  const MAIL = { model: 'It answers about something else.', prompt: 'It says that it did not find it. The handbook has it.', job: 'It told a customer 90 days. Finance says that it is 60 now. Another person, who paid 75 days ago, is waiting for our answer.' };
  const SUSPECTS = [['prompt', 'The instructions', 'Stricter ones, so that the assistant does not invent.'], ['job', 'The index', 'Finance edits the handbook, and the job of the night copies it.'], ['model', 'The model of embeddings', 'A new one for the questions, for more languages. Its vectors have 384 numbers, like the old ones.']];

  // What each check shows, and what it cannot say
  const CHECKS = [
    ['What did the model read for that question?', k => [list(d.reads[k]), el('p', { textContent: `The answer is in “${d.need[k]}”. ` + { model: 'It is not there.', prompt: `It arrived, and it says: “${d.sentence}”`, job: `It arrived, and it says: “${d.job.index}”` }[k] })]],
    [`Does the right section arrive, in ${N} fixed questions?`, k => [table(['On Thursday', 'Today'], [[`${A.before} of ${N}`, `${k === 'model' ? A.model : A.before} of ${N}`]]), el('p', { textContent: k === 'model' ? 'The search lost almost all of them.' : 'The search is as good as before.' })]],
    ['Are the answers right, in the same questions?', k => k === 'model' ? [el('p', { textContent: 'We did not measure it for this incident. When the right section does not arrive, look at the search before the answers.' })]
      : [table(['', 'On Thursday', 'Today'], k === 'prompt' ? [['Right', R[0], R[1]], ['“I did not find it”', X[0], X[1]]] : [['Right', R[0], 'Not measured'], ['“I did not find it”', X[0], 'Not measured']]), el('p', { textContent: k === 'prompt' ? 'It also stopped some wrong answers. That was the reason for the change.' : 'We did not ask them again: the index and the instructions are the same as on Thursday, so we expect the same. The expected answers have the old rule too.' })]],
    ['Is the index equal to the documents?', k => [table(['Sections', 'Different'], [[d.sections, k === 'job' ? d.job.different : 0]]), el('p', { textContent: k === 'job' ? `The handbook says: “${d.job.source}” The index says: “${d.job.index}”` : 'Each text and each permission is the same.' })]]];

  const WRONG = {
    model: { prompt: 'New instructions change what the model does with the sections. They do not change which sections arrive, and the wrong ones arrived.', job: 'The texts of the index are equal to the documents. An old text would arrive, with an old rule. Here another text arrives.' },
    prompt: { model: 'With another model, the right section would not arrive. It arrived, and the assistant still said no.', job: 'The index is equal to the documents, and the sentence was there.' },
    job: { model: 'The search brings the right section, as on Thursday. The text of the section is old.', prompt: 'The assistant repeated what it read. What it read is old.' } };
  const CAUSE = { model: 'The index has the vectors of the old model, and the questions have the new one. Two different spaces with the same size, so nothing fails.', prompt: 'The section arrived, and the new instructions made the assistant say no. For your server it is one more good answer.', job: 'The job did not run. A program that does not run sends no errors.' };

  // What to do now. Two answers can be good, and stopping the harm is not the same as repairing
  const NOW = [['back', 'Go back to the version of Thursday'], ['links', 'Stop writing answers, and show the sections that it finds'], ['again', 'Make the index again'], ['off', 'Turn it off, and send people to a person']];
  const THEN = {
    model: { back: ['good', 'It repairs it', `The questions use the old model again, and ${A.before} of ${N} sections arrive. It is fast, and you lose the other languages for now.`], links: ['bad', 'It shows the wrong sections', `Only ${A.model} of ${N} arrive. Without a written answer, people read the wrong text themselves.`], again: ['good', 'It also repairs it', `With the vectors of the new model in the index, ${A.rebuilt} of ${N} arrive. It keeps the other languages, and it takes as long as embedding all your documents.`], off: ['half', 'It stops the harm, and repairs nothing', 'It is honest while you look. Somebody must have time for the questions.'] },
    prompt: { back: ['half', 'It works, and it brings back the old problem', `Right answers go from ${R[1]} to ${R[0]}, and the wrong ones that the change stopped return too. Look at those before you decide.`], links: ['good', 'It is useful while you repair the instructions', `The search still brings ${A.before} of ${N}. People read the source, and nobody receives a false “I did not find it”.`], again: ['bad', 'Nothing changes', 'The index was right. You spend the time, and the answers are the same.'], off: ['half', 'It stops the harm, and it costs more than it needs', 'The search works. You can show the sections and turn off less.'] },
    job: { back: ['bad', 'Nothing changes', 'You go back to the code of Thursday, with the same old index.'], links: ['bad', 'It shows the old rule, with a link', 'It looks more reliable than before, and it says 90 days.'], again: ['good', 'It repairs it', `The section says what the document says: “${d.job.source}” Then find out why the job stopped, or it will stop again.`], off: ['half', 'It stops the harm, and repairs nothing', 'It is a lot to turn off for one section. You can remove only that one until the job runs.'] } };
  const OVER = { model: `the ${N} questions bring as many right sections as before, or the number that you accepted, and the first complaint brings “${d.need.model}”`, prompt: 'the first complaint has its answer, and the wrong answers did not return', job: 'the index and the documents have 0 differences, and the refund says 60 days' };

  const ALERTS = [['errors', 'Errors and time', [0, 0, 0]], ['no', 'How many answers are “I did not find it”', [null, 1, 0]], ['search', `The right section, in ${N} questions each night`, [1, 0, 0]], ['answers', `The right answers, in ${N} questions each night`, [null, 1, 0]], ['source', 'The text and the permission of each section, against the documents', [0, 0, 1]]];

  let turn = 0;
  function play() {
    const k = CASES[turn], opened = new Set();
    const board = el('div', { className: 'board' }, ...[['Errors', '0'], ['Answers without an error', `${N} of ${N}`], ['Numbers in each vector', '384, as expected'], ['Sections in the index', `${d.sections} of ${d.sections}`]].map(([name, value]) => el('div', {}, el('span', { textContent: name }), el('b', { textContent: value }))));
    const mail = el('div', { className: 'mail' }, el('h3', { textContent: 'Monday, 9:10. A message from support' }), el('blockquote', { textContent: `“${MAIL[k]}”` }), el('p', { textContent: `They asked: ${d.asked[k]}` }), k === 'prompt' ? el('p', { textContent: `It said: ${d.said}` }) : null);
    const changes = el('div', {}, el('h3', { textContent: 'What was planned for Friday. Nobody wrote what went out' }), el('dl', {}, ...SUSPECTS.flatMap(([, name, words]) => [el('dt', { textContent: name }), el('dd', { textContent: words })])));
    const count = el('span', { role: 'status', textContent: 'None opened' });
    const checks = el('div', { className: 'checks' }, el('div', { className: 'cap' }, el('h3', { textContent: 'What do you look at?' }), count), ...CHECKS.map(([name, show], i) => el('details', { ontoggle: () => { opened.add(i); count.textContent = `${opened.size} of ${CHECKS.length} opened`; } }, el('summary', { textContent: name }), ...show(k))));

    // Each step appears after the one before. The reader can change an answer, and see what the other one does
    const step = (title, options, done) => { const out = el('div', { className: 'v', role: 'status', hidden: true }), o = choices(title, options, id => { out.hidden = false; out.replaceChildren(...done(id)); }); return el('div', { className: 'wait' }, o, out); };
    const verdict = (kind, title, ...words) => [el('h3', { className: kind === 'good' ? 'good' : kind === 'bad' ? 'bad' : '', textContent: title }), ...words.map(textContent => el('p', { textContent }))];

    const rings = el('div', { className: 'rings' }), chosen = new Set(['errors']);
    function ring() {
      const mine = ALERTS.filter(([id]) => chosen.has(id)), seen = COLUMNS.filter((_, c) => mine.some(a => a[2][c]));
      rings.replaceChildren(table(['It rings with', ...COLUMNS], mine.map(([, name, r]) => [name, ...r.map(x => x === null ? 'Not measured' : x ? 'Yes' : 'No')])), el('p', { role: 'status' }, el('b', { textContent: `${mine.length} ${mine.length === 1 ? 'alert' : 'alerts'}, and ${seen.length} of the 3 incidents. ` }), seen.length === 3 ? 'Now give each one a number and a name. An alert that nobody owns is one more green light.' : 'Which one would find what is missing?'));
    }
    const watch = choices('What must ring next time, before a person writes to you?', ALERTS.map(([id, name]) => [id, name]), (id, on) => { on ? chosen.add(id) : chosen.delete(id); ring(); }, 'checkbox');
    watch.querySelector('input').checked = true; ring();
    const last = el('div', { hidden: true }, el('div', { className: 'wait' }, watch, rings), turn < 2 ? el('div', { className: 'cap again' }, el('span', { textContent: 'The dashboard will not help you with the next one either.' }), el('button', { type: 'button', textContent: after[turn], onclick: () => { turn++; play(); box.scrollIntoView(); box.querySelector('h3').focus(); } })) : null);
    const now = step('What do you do now?', NOW, id => { last.hidden = false; const [kind, title, words] = THEN[k][id]; return verdict(kind, title, words, `It is over when ${OVER[k]}.`); });
    now.hidden = true;
    const cause = step('What broke?', SUSPECTS.map(([id, name]) => [id, name]), id => {
      if (id !== k) return verdict('bad', 'The evidence says something else', WRONG[k][id]);
      now.hidden = false; return verdict('good', 'Yes', CAUSE[k], opened.size ? '' : 'You did not open a check. This time you were right; the next Monday looks the same.').filter(x => x.textContent);
    });
    mail.firstChild.tabIndex = -1;
    box.replaceChildren(board, el('div', { className: 'g' }, el('div', { className: 'd' }, mail, changes), checks), cause, now, last);
  }
  play();
});
