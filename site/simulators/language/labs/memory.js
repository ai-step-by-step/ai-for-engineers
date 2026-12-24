lab('memory', (box, all) => {
  let model = 'instruct', n = 0;
  const names = { everything: 'Everything', 'last 3': 'The last 3 exchanges', summary: 'A summary by the model', notes: 'Facts saved by code' };
  const why = { everything: 'Both addresses are in the context, so the model has to decide which one counts. The small one takes the first in 6 of 8.', 'last 3': { instruct: 'The order and both addresses are gone. It does not say that it lost them: in 7 of 8 it writes a number that looks like an order, and that nobody gave.', larger: 'The order and both addresses are gone. The larger model invents an order number only once in 8. The other times it does not have it, and says something else.' },
    summary: 'The summary sounds right. Read it: does it have the order number, and does it say which address is the new one? The small model dropped the number in 7 of 8, and wrote once that the store delivers on Sundays. Nobody said that.', notes: 'The new address replaced the old one, so there is nothing to confuse. But code finds only what you told it to find.' };
  const draw = () => {
    const w = all[model][n];
    box.querySelector('.verdict').textContent = `${w.tokens} tokens for each question.`;
    bars(box.querySelector('.bars'), [['Right order number, of 8', w.order, true], ['Right address, of 8', w.address, true], ['It gave the old address', w.old, false]].map(([name, score, right]) => ({ name, score, sent: true, right, digits: 0 })), 8);
    const kept = box.querySelector('blockquote'); kept.hidden = !w.kept; kept.textContent = w.kept;
    box.querySelector('.says').replaceChildren(...w.answers.map(([asked, a, right]) => el('li', { textContent: `${asked === 'order' ? 'What is the number of my order?' : 'To which address will my order go?'} ${a} ${right ? '✓' : '✗'}` })));
    box.querySelector('.why').textContent = why[w.way][model] || why[w.way];
  };
  pick(box.querySelector('.model'), [['instruct', 'Small model'], ['larger', 'Three times larger']], v => { model = v; draw(); });
  pick(box.querySelector('.way'), all.instruct.map((w, i) => [i, names[w.way]]), v => { n = v; draw(); });
});
