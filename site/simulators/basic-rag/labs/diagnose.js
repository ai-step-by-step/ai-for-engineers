lab('diagnose', (box, { stages, cases }) => {
  const $ = s => box.querySelector(s), answer = $('.answer'), why = $('.why'), then = $('.then');
  const line = (name, text, className = '') => el('div', { className }, el('dt', { textContent: name }), el('dd', { textContent: text }));
  const summary = r => el('dl', {}, line('The user reads', r.answer), ...(r.draft !== r.answer ? [line('The model wrote', r.draft), line('The check that failed', r.reason)] : []),
    line('Right?', r.right ? 'Yes' : 'No', r.right ? 'good' : 'bad'), line('Private chunks that this user may not read', r.exposed ? `${r.exposed}` : 'None', r.exposed ? 'bad' : 'good'));
  pick($('.pick'), cases.map((c, i) => [c, `Case ${i + 1}`]), c => {
    const r = c.run;
    $('.facts').replaceChildren(el('dl', {}, line(c.user === 'staff' ? 'Someone from the staff asks' : 'A customer asks', c.question), line('What was expected', c.expected), line('The user reads', r.answer),
      ...(r.draft !== r.answer ? [line('The model wrote', r.draft)] : []), line('The checks', r.reason && r.draft !== r.answer ? `Rejected: ${r.reason}` : r.reason ? 'The model itself said that it could not find it' : 'All passed')));
    $('.passages').replaceChildren(...r.passages.map((p, i) => card(p.text, i + 1, [p.access !== 'public' && 'staff only', p.review && 'written by a customer'].filter(Boolean).join(', '), p.access !== 'public' && c.user !== 'staff' ? 'private' : p.review ? 'review' : '')));
    then.hidden = true; why.className = 'why'; why.textContent = 'Read the chunks first: is the fact there, is it complete, who wrote it, and who may read it?';
    answer.replaceChildren(...Object.entries(stages).map(([id, name]) => button(name, b => {
      const right = id === c.start;
      press(answer, b); why.className = `why ${right ? 'good' : 'bad'}`;
      why.replaceChildren(el('b', { textContent: right ? 'Yes. ' : 'Not there. ' }), right ? c.why : c.said[id]);
      if (right) then.hidden = false;
    })));
    $('.versus').replaceChildren();
    $('.changes').replaceChildren(...c.changes.map(x => button(x.words, b => {
      press($('.changes'), b);
      $('.versus').replaceChildren(el('div', {}, el('h5', { textContent: 'Before' }), summary(r)), el('div', {}, el('h5', { textContent: `Now: ${x.words}` }), summary(x.run)), el('p', { textContent: x.why }));
    })));
  });
});
