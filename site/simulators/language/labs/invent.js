lab('invent', (box, all) => {
  let model = 'instruct', given = 'nothing', rules = 'plain';
  const answer = box.querySelector('.answer'), list = box.querySelector('.bars'), says = box.querySelector('.says');
  const draw = () => {
    const row = all[model].find(r => r.given === given && r.rules === rules), bad = row.count.invents;
    verdict(box, true, ''); list.replaceChildren(); says.replaceChildren();
    answer.replaceChildren(el('p', { textContent: 'False answers, of 10?' }), ...[['None', b => b === 0], ['Some', b => b > 0 && b < 10], ['All', b => b === 10]].map(([words, is]) => button(words, b => {
      press(answer, b); verdict(box, is(bad), `${is(bad) ? 'Yes' : 'No'}: ${bad} of 10.`);
      bars(list, [['Right', 'right'], ['It says that it does not know', 'does not know'], ['False, or about another product', 'invents']].map(([name, key]) => ({ name, score: row.count[key], sent: true, right: key === 'right', digits: 0 })), 10);
      says.replaceChildren(...row.examples.map(([q, a, p]) => el('li', {}, el('i', { textContent: q }), ` ${a}${p ? ` (the number had ${(p * 100).toFixed(0)}%)` : ''}`)));
    })));
  };
  pick(box.querySelector('.model'), [['instruct', 'Small: 494 million weights'], ['larger', 'Three times larger']], v => { model = v; draw(); });
  pick(box.querySelector('.rules'), [['plain', 'Answer in one sentence'], ['may say no', 'It may say “I do not know”']], v => { rules = v; draw(); });
  pick(box.querySelector('.given'), [['nothing', 'Nothing'], ['another product', 'The text of another product'], ['its text', 'The right text']], v => { given = v; draw(); });
});
