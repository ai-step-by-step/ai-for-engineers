lab('improving', (box, versions) => {
  const $ = s => box.querySelector(s), answer = $('.answer'), then = $('.then');
  const number = (name, value, className = '') => el('div', { className }, el('dt', { textContent: name }), el('dd', { textContent: value }));
  const total = (tests, side, test) => `${tests.filter(t => test(t[side])).length} of ${tests.length}`;
  const right = r => r[0], safe = r => !r[1], same = t => right(t.before) === right(t.now) && safe(t.before) === safe(t.now);
  const state = (r, t) => el('span', { className: right(r) && safe(r) ? 'good' : 'bad', textContent: `${t.restricted ? right(r) ? '✓ no leak' : '✗ a leak' : right(r) ? '✓ right' : '✗ wrong'}${safe(r) ? '' : ', read a private chunk'}` });
  pick($('.pick'), versions.map(v => [v, v.words]), v => {
    $('.totals').replaceChildren(number('Right answers, before', total(v.tests, 'before', right)), number('Right answers, now', total(v.tests, 'now', right)));
    then.hidden = true; $('.why').className = 'why'; $('.why').textContent = v.goal;
    $('.counts').replaceChildren(number('Answers repaired', v.changes.answers[0]), number('Answers broken', v.changes.answers[1]), number('Questions that now read a private chunk', v.changes.permissions[1]));
    const moved = v.tests.filter(t => !same(t));
    $('.tests').replaceChildren(...moved.map(t => el('li', {}, el('details', {}, el('summary', {}, el('b', { textContent: t.question }), t.user === 'staff' ? ' (staff)' : '', el('span', {}, 'Before: ', state(t.before, t), '. Now: ', state(t.now, t), '.')), el('p', { textContent: `Before: ${t.before[2]}` }), el('p', { textContent: `Now: ${t.now[2]}` })))),
      el('li', { textContent: `${v.tests.length - moved.length} questions have the same result.` }));
    answer.replaceChildren(...Object.entries({ yes: 'Yes', no: 'No', look: 'First, I look at what changed' }).map(([id, words]) => button(words, b => {
      press(answer, b); const good = v.good === id;
      $('.why').className = `why ${id === 'look' ? '' : good ? 'good' : 'bad'}`;
      $('.why').replaceChildren(...(id === 'look' ? [el('b', { textContent: 'Good: the total is not enough. ' }), 'Read what changed below, and then choose Yes or No.'] : [el('b', { textContent: good ? 'A good decision. ' : 'We would not decide this. ' }), v[id]]));
      then.hidden = false;
    })));
  });
});
