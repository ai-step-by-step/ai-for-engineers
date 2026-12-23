// Python ran the checks: this only shows the draft, and the result after the reader decides.
lab('checks', (box, drafts) => {
  const answer = box.querySelector('.answer'), rules = box.querySelector('.rules'), why = box.querySelector('.why'), numbers = box.querySelector('.numbers');
  pick(box.querySelector('.pick'), drafts.map((_, i) => [i, `Draft ${i + 1}`]), n => {
    const d = drafts[n], passes = Object.values(d.checks).every(Boolean);
    box.querySelector('.asked').textContent = d.question;
    box.querySelector('.passages').replaceChildren(...d.passages.map((t, i) => card(t, i + 1)));
    box.querySelector('blockquote').textContent = d.draft;
    rules.replaceChildren(); numbers.replaceChildren(); why.textContent = 'Decide first: should the user see this draft?';
    answer.replaceChildren(...[['Show it', true], ['Reject it', false]].map(([words, shown]) => button(words, b => {
      press(answer, b);
      numbers.replaceChildren(...Object.entries(d.numbers).map(([who, found]) => el('div', {}, el('dt', { textContent: who }), el('dd', { textContent: found.length ? found.join(', ') : 'no numbers' }))));
      rules.replaceChildren(...Object.entries(d.checks).map(([name, ok]) => el('li', { className: ok ? 'good' : 'bad', textContent: `${ok ? '✓' : '✗'} ${name}` })));
      why.replaceChildren(el('b', { textContent: `${shown === d.good ? 'You are right' : 'Not quite'}. The code ${passes ? 'shows' : 'rejects'} it${passes === d.good ? '' : ', and that is a mistake of the code'}. ` }), d.why);
    })));
  });
});
