// The documents, and the copy that the assistant searches. The reader changes the documents, runs a job, and looks at the copy.
lab('updating', (box, d) => {
  const CHANGES = [['a text changes', 'Correct a rule: 60 days, and not 90'], ['a document is deleted', 'Delete a section'], ['a permission is removed', 'Let only the security team read a section'], ['the model changes', 'Use another model of embeddings']];
  const JOBS = [['add the new', 'Add what is new'], ['hash of the text', 'Compare the text'], ['hash of everything', 'Compare the text and the model, and copy the permission'], ['all again', 'Make everything again']], SHORT = ['Add what is new', 'Compare the text', 'Compare both, and copy', 'Make everything again'];
  let change = null, job = null; const tried = {};
  const sheet = el('div', { className: 'facts', role: 'status' }), jobs = el('div', { className: 'jobs' }), log = el('div', { className: 'facts' }), says = el('p', { className: 'says', role: 'status' });
  const cell = s => s ? `“${s.text}.” For: ${s.access.join(', ')}.` : 'It is not there.';
  function draw() {
    const c = d.cases[change || 'a text changes'], after = job && c.ways[job], start = d.cases['the model changes'];   // before a change, the documents are the ones of today
    const source = change ? c.source : start.source, copy = after ? after.index : start.ways['add the new'].index, model = change === 'the model changes';
    const t = table(['Section', 'In the documents', 'In the index, the copy'], Object.keys(start.source).map(n => [n, cell(source[n]), cell(copy[n])]));
    t.classList.add('copy2', 'cards'); t.querySelectorAll('tbody tr').forEach(row => [...row.children].forEach((td, i) => { td.dataset.name = ['', 'In the documents', 'In the index'][i]; })); [...t.querySelectorAll('tbody tr')].forEach((row, i) => { const n = Object.keys(start.source)[i], same = after ? source[n] ? copy[n]?.equal : !copy[n] : !change || !model && cell(source[n]) === cell(copy[n]); row.lastChild.className = same ? 'same' : 'old'; row.lastChild.textContent += model && !same ? ' Its vector is of the old model.' : ''; row.lastChild.prepend(same ? '✓ ' : '✗ '); });
    sheet.replaceChildren(t);
    jobs.replaceChildren(el('h3', { textContent: 'Now run a job that updates the copy' }), ...JOBS.map(([id, name]) => el('button', { type: 'button', className: 'step', disabled: !change, 'aria-pressed': job === id, textContent: name, onclick: () => { job = id; (tried[change] ||= {})[id] = 1; draw(); jobs.querySelector('[aria-pressed=true]').focus({ preventScroll: true }); } })));
    says.replaceChildren(...!change ? ['The copy is equal to the documents. Change something.'] : !job ? [el('b', { textContent: 'The assistant answers from the copy. ' }), 'Nobody told it about the change.'] : [el('b', { className: after.right ? 'good' : 'bad', textContent: after.right ? 'The copy is equal again. ' : 'The job finished without an error, and the copy is old. ' }), `It made ${after.embedded} ${after.embedded === 1 ? 'vector' : 'vectors'} again, of ${d.sections} sections.${after.right && change === 'the model changes' ? ' While it runs, old and new vectors are mixed. With people using it, build a second index, compare, and switch.' : ''}`]);
    const n = Object.values(tried).reduce((a, x) => a + Object.keys(x).length, 0);
    log.replaceChildren(el('h3', { textContent: `What you have tried: ${n} of 16` }), table(['The change', ...SHORT], CHANGES.map(([id, name]) => [name, ...JOBS.map(([j]) => tried[id]?.[j] ? `${d.all[id][j][0] ? '✓' : '✗ old'}, ${d.all[id][j][1]}` : '·')])));
    log.lastChild.classList.add('tried', 'cards');
    log.querySelectorAll('tbody tr').forEach(row => [...row.children].forEach((td, i) => { td.dataset.name = ['', ...SHORT][i]; }));
  }
  const first = choices('Change something in the documents', CHANGES, id => { change = id; job = null; draw(); });
  box.replaceChildren(el('div', { className: 'bar wrap' }, first), sheet, says, jobs, log);
  draw();
});
