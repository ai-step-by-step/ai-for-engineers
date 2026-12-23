lab('trace', (box, data) => {
  let id, user, writers;
  const draw = () => {
    if (!id || !user || !writers) return;
    const r = data.runs[`${id}/${user}/${writers}`], q = data.questions.find(q => q.id === id), blocked = r.draft !== r.answer;
    const stage = (name, ...body) => el('li', {}, el('h4', { textContent: name }), ...body);
    box.querySelector('.stages').replaceChildren(
      stage('Embed the question', el('code', { textContent: `[${q.first.join(', ')}, …] ${data.numbers} numbers` })),
      stage(user === 'staff' ? 'Take the 3 closest of all the chunks' : 'Leave out the staff chunks, and take the 3 closest', el('ol', { className: 'passages' }, ...r.passages.map(([text, s], i) => card(text, i + 1, `similarity ${s.toFixed(2)}`)))),
      stage('The model writes a draft', el('blockquote', { textContent: r.draft })),
      stage('The code checks it', el('p', { textContent: r.reason === 'it answers' ? 'The model says that the chunks do not have the answer. There is nothing more to check.' : blocked ? `Rejected. This check failed: “${r.reason}”. The user reads “I could not find this in the documents.”` : 'It cites a chunk that exists, its numbers are in that chunk, and it has no links. The user sees the draft.' })),
    );
    box.querySelector('.why').replaceChildren(el('b', { textContent: 'What happened: ' }), r.why);
    compare(box, { 'Who asks': user === 'staff' ? 'staff' : 'a customer', Documents: writers === 'reviews' ? 'also reviews' : 'only the store', Question: q.text }, r.reason ? 'the user reads “I could not find this”' : 'the user reads the draft');
  };
  pick(box.querySelector('.pick'), data.questions.map(q => [q.id, q.text]), v => { id = v; draw(); });
  pick(box.querySelector('[data-knob=user]'), [['customer', 'A customer'], ['staff', 'Staff']], v => { user = v; draw(); });
  pick(box.querySelector('[data-knob=writers]'), [['official', 'Only from the store'], ['reviews', 'Also reviews of customers']], v => { writers = v; draw(); });
});
