lab('context', (box, { found, names }) => {
  let lines = found[0].lines, place = found[0].place;
  const answer = box.querySelector('.answer'), list = box.querySelector('.bars'), after = box.querySelector('.after');
  const guesses = [['Less than half', r => r < 10], ['Half or more', r => r >= 10 && r < 18], ['Almost always', r => r >= 18]];
  const draw = () => {
    const now = found.find(x => x.lines === lines && x.place === place);
    verdict(box, true, ''); list.replaceChildren(); after.textContent = '';
    answer.replaceChildren(el('p', { textContent: 'In 20 lists, how often does it find the city?' }), ...guesses.map(([words, is]) => button(words, b => {
      press(answer, b);
      verdict(box, is(now.right), `${is(now.right) ? 'Yes' : 'No'}: ${now.right} of ${now.of}, in ${now.tokens.toLocaleString('en')} tokens.`);
      after.textContent = now.wrong ? `One of its errors: the order goes to ${now.wrong[0]}, and it answered “${now.wrong[1]}”.` : '';
      bars(list, found.filter(x => x.lines === lines).map(x => ({ name: names.find(([p]) => p === x.place)[1], score: x.right, sent: true, right: x === now, digits: 0 })), 20);
    })));
  };
  pick(box.querySelector('.size'), [...new Set(found.map(x => x.lines))].map(n => [n, `${n} orders`]), n => { lines = n; draw(); });
  pick(box.querySelector('.where-line'), names, p => { place = p; draw(); });
});
