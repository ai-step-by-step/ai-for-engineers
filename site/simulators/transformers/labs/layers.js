lab('layers', (box, { texts }) => {
  const list = box.querySelector('.bars'), answer = box.querySelector('.answer'), after = box.querySelector('.after');
  const percent = p => `${Math.round(100 * p)}%`;
  pick(box.querySelector('.pick'), texts.map((x, i) => [i, `${x.text}…`]), n => {
    const x = texts[n];
    list.replaceChildren(); verdict(box, true, ''); after.textContent = '';
    answer.replaceChildren(el('p', { textContent: 'Which token wins after the last layer?' }), ...x.options.map(word => button(word.trim(), b => {
      press(answer, b);
      bars(list, x.steps.map(([w, p], i) => ({ name: `Layer ${i + 1}: ${w.trim()}`, score: 100 * p, sent: true, right: w === x.end, digits: 0 })), 100);
      list.querySelectorAll('.score').forEach(s => { s.textContent += '%'; });
      verdict(box, word === x.end, `${word === x.end ? 'Yes' : 'No'}: “${x.end.trim()}”, in first place since layer ${x.since}.`);
      after.textContent = `At the end: ${x.last.map(([w, p]) => `${w.trim()} ${percent(p)}`).join(', ')}.`;
    })));
  }, null);
});
