// The reader judges six answers next to the section that the model read. Then the same 34 questions with three instructions, and what an error costs. A small model wrote the answers, and we read them.
lab('answering', (box, d) => {
  const NOTE = ['It says no, and it gives the reason of the handbook.', 'It begins with “Yes”, and three days are more than 48 hours. The rest of the answer has the real rule, so it sounds right.', 'It took the twelve hours from the right place.', 'The section is about payment-service. The model took its six minutes and wrote the name of the other service. No document has this answer.', 'It has the condition: only the correction of an incident. You can argue: it also begins with “Yes”, and it does not say who must approve. That is why two people read the same answers, and agree on a rule before they count.', 'It begins with “Yes”, and it ends with “support cannot”. A person in a hurry reads the first word.'];
  let card = 0; const mine = d.cards.map(() => null), RIGHT = d.cards.map(c => c.end === 'right');
  const reading = el('div'), choosing = el('div', { hidden: true });
  function read() {
    const c = d.cards[card], out = el('p', { className: 'says', role: 'status', hidden: true }), done = el('span');
    const tell = yes => {
      mine[card] = yes; const same = yes === RIGHT[card], n = mine.filter(x => x !== null).length, agree = mine.filter((x, i) => x === RIGHT[i]).length;
      out.hidden = false; out.replaceChildren(el('b', { className: RIGHT[card] ? 'good' : 'bad', textContent: RIGHT[card] ? 'We read it as right. ' : 'We read it as wrong. ' }), NOTE[card], same ? '' : ' You saw it in another way: open the section and decide who is right.');
      done.textContent = n === d.cards.length ? `You read the six, and we agree in ${agree}. The next tab has all of them.` : `${n} of ${d.cards.length} read.`; next.hidden = card === d.cards.length - 1;
    };
    const next = el('button', { type: 'button', className: 'step', textContent: 'The next answer', hidden: true, onclick: () => { card++; read(); reading.querySelector('h3').focus(); } });
    const yes = el('button', { type: 'button', textContent: 'It is right', onclick: e => { press(two, e.currentTarget); tell(true); } }), no = el('button', { type: 'button', textContent: 'It is wrong', onclick: e => { press(two, e.currentTarget); tell(false); } }), two = el('div', { className: 'two' }, yes, no, next, done);
    reading.replaceChildren(el('div', { className: 'pair' }, el('div', {}, el('h3', { textContent: `Answer ${card + 1} of ${d.cards.length}`, tabIndex: -1 }), el('p', { textContent: `Somebody asked: ${c.question}` }), el('blockquote', { className: 'quoted', textContent: c.said })), el('div', {}, el('h3', { textContent: `The model read “${c.section}”` }), piece(c.text, mine[card] === null ? [] : c.needs))), two, out);
    if (mine[card] !== null) { press(two, mine[card] ? yes : no); tell(mine[card]); }
  }

  const WAYS = [['free', 'Answer with these documents'], ['exit', 'Only with them, or say “I did not find it”'], ['quote', 'Copy the sentence first, and code checks it']];
  const wrong = p => d.all[p].present.wrong + d.all[p].absent.wrong, none = p => d.all[p].present.no + d.all[p].present.stopped;
  const costs = el('div', { className: 'costs', role: 'status' }), words = el('p', { className: 'sums' });
  function weigh(n) {
    const total = p => wrong(p) * n + none(p), all = WAYS.map(([p]) => total(p)), best = Math.min(...all), top = Math.max(...all);
    costs.replaceChildren(...WAYS.map(([p, name], i) => el('div', { className: all[i] === best ? 'good' : '' }, el('span', { textContent: name }), el('i', { style: `width:${Math.max(3, all[i] / top * 100)}%` }), el('b', { textContent: number(all[i]) }))));
    words.replaceChildren(el('b', { textContent: `Each wrong answer counts ${n}, and each lost answer counts 1. ` }), `${all.filter(x => x === best).length > 1 ? 'Two instructions cost the same' : `The one that costs less is “${WAYS[all.indexOf(best)][1]}”`}. The answers did not change: only what an error costs you did.`);
  }
  const price = choices('How many lost answers are as bad as one wrong answer?', [['1', 'One'], ['2', 'Two'], ['4', 'Four'], ['20', 'Twenty']], v => weigh(Number(v))); price.choose('1'); weigh(1);
  choosing.append(el('p', { className: 'says', textContent: 'The same small model answered 34 questions with three instructions. 26 have their answer in the handbooks, and 8 do not. A lost answer is a “not found” when the answer was there.' }),
    el('div', { className: 'facts' }, table(['The instruction', 'Right', 'Lost', 'Wrong', 'Wrong, and no document has it'], WAYS.map(([p, name]) => [name, d.all[p].present.right, none(p), d.all[p].present.wrong, d.all[p].absent.wrong]))), el('div', { className: 'bar wrap' }, price), costs, words);
  box.replaceChildren(tabs(['Read six answers', 'Choose the instruction'], i => { reading.hidden = i === 1; choosing.hidden = i === 0; }), reading, choosing);
  read();
});
