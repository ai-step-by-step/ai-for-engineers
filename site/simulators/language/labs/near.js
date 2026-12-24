lab('near', (box, all) => {
  const answer = box.querySelector('.answer'), list = box.querySelector('.bars'), why = box.querySelector('.why');
  pick(box.querySelector('.which'), all.map((x, i) => [i, x.word]), n => {
    const { others, note } = all[n], mixed = [...others].sort((a, b) => a[0].localeCompare(b[0]));
    verdict(box, true, ''); list.replaceChildren(); why.textContent = '';
    answer.replaceChildren(el('p', { textContent: 'The nearest one is…' }), ...mixed.map(([word, score]) => button(word, b => {
      const good = score === others[0][1]; press(answer, b);
      verdict(box, good, good ? 'Yes.' : `No: it is “${others[0][0]}”.`);
      bars(list, others.map(([name, s]) => ({ name, score: s, sent: true, right: s === others[0][1] })), 1); why.textContent = note;
    })));
  });
});
