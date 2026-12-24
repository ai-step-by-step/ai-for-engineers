lab('assistant', (box, { asks }) => {
  const list = box.querySelector('.passages'), answer = box.querySelector('.answer'), after = box.querySelector('.after');
  pick(box.querySelector('.pick'), asks.map((x, i) => [i, x.ask]), n => {
    const x = asks[n], shown = x.first === 'instruct' ? [x.instruct, x.base] : [x.base, x.instruct];
    verdict(box, true, ''); after.textContent = '';
    list.replaceChildren(...shown.map((text, i) => el('li', {}, el('div', { className: 'where' }, el('b', { textContent: `Model ${'AB'[i]}` })), el('p', { textContent: text }))));
    answer.replaceChildren(el('p', { textContent: 'Which one is the assistant?' }), ...['A', 'B'].map((name, i) => button(`Model ${name}`, b => {
      const right = (i === 0) === (x.first === 'instruct');
      press(answer, b);
      verdict(box, right, `${right ? 'Yes' : 'No'}: the assistant is model ${x.first === 'instruct' ? 'A' : 'B'}.`);
      after.textContent = x.note;
    })));
  });
});
