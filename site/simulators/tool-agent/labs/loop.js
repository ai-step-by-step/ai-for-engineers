lab('loop', (box, runs) => {
  const answer = box.querySelector('.answer'), steps = box.querySelector('.steps'), says = box.querySelector('.says'), done = box.querySelector('.done'), why = box.querySelector('.why');
  const kinds = { nothing: 'It answers, without tools', read: 'It only reads', try: 'It tries to act, and gets a no', act: 'It acts' };
  pick(box.querySelector('.which'), runs.map((r, i) => [i, r.message]), n => {
    const r = runs[n]; verdict(box, true, ''); steps.replaceChildren(); says.textContent = done.textContent = why.textContent = '';
    answer.replaceChildren(...Object.entries(kinds).map(([kind, words]) => button(words, b => {
      press(answer, b); verdict(box, kind === r.kind, kind === r.kind ? 'Yes.' : `No: ${kinds[r.kind].toLowerCase()}.`);
      steps.replaceChildren(...r.steps.flatMap(([tool, args, result, error]) => [el('li', {}, el('b', { textContent: 'Model: ' }), el('code', { textContent: `${tool}(${args})` })), el('li', {}, el('b', { textContent: error ? 'Code, no: ' : 'Code: ' }), result)]));
      says.replaceChildren(el('b', { textContent: 'Answer: ' }), r.answer); done.replaceChildren(el('b', { textContent: 'Record of actions: ' }), r.done.join(', ') || 'none'); why.textContent = r.note;
    })));
  });
});
