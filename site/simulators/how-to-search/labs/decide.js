// A choice and a reason, and only then the result. A good choice with a weak reason is not the same as knowing why.
lab('decide', (box, data) => {
  const part = name => box.querySelector(`[data-part="${name}"]`), $ = query => box.querySelector(query);
  const WAYS = { semantic: 'By meaning', keyword: 'By words', hybrid: 'Hybrid', 'by rule': 'By rule' };
  const CHOICES = [['keyword', 'By words'], ['semantic', 'By meaning'], ['hybrid', 'Hybrid: approve it'], ['by rule', 'By rule: words if there is a part number, meaning if not'], ['text', 'None yet: first improve the text of the catalog']];
  const REASONS = [['safe', 'It combines the others, so it is the safest'], ['exact', 'People write an exact term that the catalog also has'], ['other', 'People use other words than the catalog'], ['both', 'People write an exact term and other words, in the same question']];
  const CASES = [
    { name: 'The counter', text: 'A mechanic brings the old part and types the number that is written on it. The program puts the first result in the order, and nobody looks at it.', right: ['keyword', 'exact'],
      why: { keyword: 'Yes. A part number is rare, so it decides the search. It is also the simplest one: no model to operate.', semantic: 'For an embedding, two similar numbers are almost the same text. It can order the wrong part.', hybrid: 'The number was first in one list, and the other list took it down. Joining a good list with a bad one can lose what the good one had.', 'by rule': 'It has the same result, because all these questions have a number. But you would keep a rule and a model that this counter does not use.', text: 'More text does not help to find a number, and the searches that use an embedding got worse.' } },
    { name: 'The phone', text: 'People call and say what happens to their pump. They do not know the name of the part. The operator sees three results and asks more.', right: ['text', 'other'],
      why: { keyword: 'The words that they have in common are “the” or “it”. It found none.', semantic: 'The reason is good: an embedding can join different words. But here it is not enough. The catalog says what a part is, and never what happens when it breaks.', hybrid: 'It joins two lists that do not have the answer.', 'by rule': 'There are no numbers, so it is the search by meaning, with the same result.', text: 'Yes. No search finds what the text does not say. With one sentence more for each part, such as “When it wears: a leak at the shaft”, the numbers go up. They are still not good enough to work without the operator.' } },
    { name: 'The chat', text: 'Customers write the model of their pump and what happens, in one message. A person sees three results and chooses.', right: ['hybrid', 'both'],
      why: { keyword: 'It knows the pump, and not the problem.', semantic: 'It knows the problem, and confuses the pump.', hybrid: 'Yes. Each list has a part of the answer, and what is high in both goes up. It works because a person sees three: in the first place it has only 4 of 10.', 'by rule': 'The rule looks for part numbers, and here there are only names of pumps. So it is the search by meaning.', text: 'It helps, and you still have to choose: with the new text, hybrid has 10 of 10, and the others 7.' } },
  ];
  const WEAK = { safe: 'It sounds good, and it does not speak about your case. In the three cases of this page, that sentence is true, and only in one of them is hybrid better than all the others.', exact: 'Read the questions again: is there a part number, or the name of a pump, in each one?', other: 'Read the questions again: do they have a word that is written the same in the catalog?', both: 'Read the questions again: do you see the two things in each one?' };
  let now, choice, reason;

  function draw() {
    const c = CASES[now], d = data.cases[now], ready = choice && reason;
    $('.shown').hidden = !ready;
    $('.next').textContent = ready ? '' : choice ? 'Now your reason. The result comes after it.' : 'Choose a search first.';
    if (!ready) return;
    const text = choice === 'text', results = text ? d.signs : d.now, best = Math.max(...Object.values(d.now), ...Object.values(d.signs));
    $('.what').textContent = `Questions with the right part ${d.k === 1 ? 'in the first place' : `in the first ${d.k}`}, of ${d.of}${text ? ', after adding to each part how its failure is noticed' : ''}:`;
    bars($('.bars'), Object.entries(WAYS).map(([id, name]) => ({ name: text ? `${name} (before: ${d.now[id]})` : name, score: results[id], digits: 0, sent: text || id === choice, right: results[id] === best })), d.of);
    const goodChoice = choice === c.right[0], goodReason = reason === c.right[1];
    part('choice-why').className = `why ${goodChoice ? 'good' : 'bad'}`;
    part('choice-why').replaceChildren(el('b', { textContent: goodChoice ? 'Your choice works here. ' : 'I would not approve it here. ' }), c.why[choice].replace(/^Yes\. /, ''));
    part('reason-why').className = `why ${goodReason ? 'good' : 'bad'}`;
    part('reason-why').replaceChildren(el('b', { textContent: goodReason ? 'Your reason is the one that decides. ' : goodChoice ? 'But the reason is weak. ' : 'The reason is also weak. ' }), goodReason ? (goodChoice ? 'With it, you will know when to change: when people write in another way.' : 'You read the case well. What was missing is a test.') : WEAK[reason]);
    const places = text ? 'signs' : 'places';
    $('table').replaceChildren(el('tbody', {}, el('tr', {}, el('th', { textContent: 'Place of the right part' }), ...['Meaning', 'Words', 'Hybrid', 'Rule'].map(w => el('th', { textContent: w }))),
      ...d.questions.map(q => el('tr', {}, el('td', { textContent: q.text }), ...Object.keys(WAYS).map(w => el('td', { className: q[places][w] && q[places][w] <= d.k ? 'good' : 'bad', textContent: q[places][w] || 'not found' }))))));
  }

  pick(part('case'), CASES.map((c, i) => [i, c.name]), i => {
    now = i; choice = reason = null;
    $('blockquote').textContent = CASES[i].text;
    $('.examples').replaceChildren(...data.cases[i].questions.slice(0, 3).map(q => el('li', { textContent: `“${q.text}”` })));
    pick(part('choice'), CHOICES, v => { choice = v; draw(); }, null);
    pick(part('reason'), REASONS, v => { reason = v; draw(); }, null);
    draw();
  });
});
