// The story of one complaint: what was saved, the repair, what the repair broke, and the error that nobody reported.
lab('using', (box, d) => {
  const steps = [], add = (title, ...inside) => { const h = el('h3', { textContent: title, tabIndex: -1 }), s = el('div', {}, h, ...inside); steps.push(s); box.append(s); if (steps.length > 1) h.focus({ preventScroll: true }); return s; };
  const next = (text, f) => el('button', { type: 'button', className: 'step', textContent: text, onclick: e => { e.currentTarget.remove(); f(); } });
  const list = (title, items, kind) => el('div', {}, el('h4', { className: kind, textContent: `${items.length} ${title}` }), el('ul', {}, ...items.map(textContent => el('li', { textContent }))));
  const r = d.reported, c = d.change, s = d.silent;
  box.replaceChildren();
  add('Tuesday. Somebody presses “this is wrong”', el('p', { textContent: `They asked: ${r.question}` }), el('blockquote', { className: 'quoted', textContent: r.said }), el('p', { textContent: 'You have the question and the answer. With only these two, you cannot know if the search or the model failed.' }), next('Open what was saved', saved));
  function saved() {
    add('What the model had in front', el('p', { textContent: `The search brought “${r.read.join('”, “')}”. This is what the model read:` }), piece(r.section, r.needs), el('p', { textContent: 'So the search worked. The model lost the first half of the rule: support cannot do it, and the security team can. The team writes stricter instructions: answer only with the documents, or say that you did not find it.' }), next('Ask again, with the new instructions', repaired));
  }
  function repaired() {
    add('It is repaired', el('blockquote', { className: 'quoted', textContent: r.now }), el('p', { textContent: 'We read it as right, because it sends the person to the team that can do it. It does not say that the manager must approve in writing, so a stricter reader would count it as half. Write your rule before you count. The person who complained is happy, and the team wants to publish the change today. But the instructions are the same for all the questions.' }), next('Compare the other questions', compared));
  }
  function compared() {
    add(`Right answers: from ${c.right[0]} to ${c.right[1]}, of 26`, el('p', { textContent: `Wrong answers: from ${c.wrong[0]} to ${c.wrong[1]}. These are the questions that changed:` }), el('div', { className: 'changed' }, list('repaired', c.repaired, 'good'), list('broken: it was right, and now it is not', c.broken, 'bad'), list('wrong before, and now “not found” or stopped by code', c['wrong before, and now it says no'], '')), next('Open one of the last group', silent));
  }
  function silent() {
    add('An error that nobody reported', el('p', { textContent: `Somebody asked: ${s.question} Before the change, it said:` }), el('blockquote', { className: 'quoted', textContent: s.said }), el('p', { textContent: 'The handbook says the opposite:' }), piece(s.section, s.needs), el('p', { textContent: 'It sounds right, so nobody pressed the button. Now the assistant says that it did not find it.' }));
    box.append(settle('What do you do with the change?', 'One repaired, four broken, and eight wrong answers that stopped. There is more than one good end here, and each one has a price.', [['yes', 'Publish it today'], ['no', 'Do not publish it, and look at the four first'], ['with', 'Publish it, and show the sections with each “not found”'], ['back', 'Leave it, and close the complaint']], {
      yes: ['half', 'You can defend it, if an error costs more than a lost answer', 'Eight people stop receiving a wrong answer, and four lose a right one. Tell the team which four, and put them in the work of tomorrow.'],
      no: ['half', 'You can defend it, if today nobody follows a wrong answer', 'The four are clear rules, and probably one more solved example helps. Until then, the eight wrong answers are still there.'],
      with: ['good', 'It takes the good part and pays less', 'The person who loses an answer can still open the section, and eight people stop receiving a wrong one. Two wrong answers are still there. It needs a change in the page, so ask how long it takes.'],
      back: ['bad', 'It protects the total, and not the people', 'You keep the best total, and nobody works on the rest. It stays with the answer that sends an engineer to the version that breaks the data.'] }));
  }
});
