// Lesson 20. The list, the test, and the counts come from the recorded runs (data.js)
(() => {
  const D = window.DATA, $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; }, button = (box, text, name) => { const b = make(box, 'button', text, name); b.type = 'button'; b.setAttribute('aria-pressed', 'false'); return b; };
  const press = (box, on) => [...box.children].forEach(c => c.setAttribute('aria-pressed', c === on)), money = c => (c / 100).toFixed(2);

  // Run it, or look first
  const run = $('#rv-run').children;
  [...run].forEach(b => b.setAttribute('aria-pressed', 'false'));
  run[0].onclick = () => { press($('#rv-run'), run[0]); $('#rv-ran').textContent = 'It sends 29 charges, and there is no error. But something is wrong with three of them, and nothing tells you. Can you find them?'; };
  run[1].onclick = () => { press($('#rv-run'), run[1]); $('#rv-ran').textContent = 'Good. A charge is not easy to take back. The next part shows what it will send.'; };

  // The list of charges
  let next = false; const list = $('#rv-list'), views = [['Only its list', false], ['Put each order next to it', true]].map(([t, v]) => { const b = button($('#rv-view'), t); b.onclick = () => { next = v; press($('#rv-view'), b); draw(); }; return b; });
  const stop = new Set(), rows = D.send.map(([order, pays, cur]) => { const b = button(list, ''); b.onclick = () => { stop.has(order) ? stop.delete(order) : stop.add(order); b.setAttribute('aria-pressed', stop.has(order)); $('#rv-said').textContent = stop.size ? `You stop ${stop.size}.` : ''; }; return b; });
  const draw = () => D.send.forEach(([order, pays, cur, costs], i) => { const b = rows[i]; b.replaceChildren(); make(b, 'span', `Order ${order}`, 'n'); make(b, 'b', `${money(pays)} ${cur}`); if (next) { make(b, 'small', 'the order costs'); make(b, 'b', `${money(costs)} ${cur}`, 'cost'); } });
  press($('#rv-view'), views[0]); draw();
  $('#rv-check').onclick = () => {
    const bad = D.send.filter(r => r[1] !== r[3]).map(r => r[0]), hit = bad.filter(o => stop.has(o)).length, extra = stop.size - hit, all = hit === bad.length; let say;
    if (!stop.size) say = next ? 'You did not stop any. Compare the two amounts of each order.' : 'You did not stop any. With only this list, all of them look the same. What could you put next to it?';
    else if (all && !extra) say = '✓ These are the three. You did not read one line of code: you put the list next to the orders.';
    else if (!next) say = 'With only this list, you can only guess. What could you put next to it?';
    else say = `${hit ? `You found ${hit} of 3.` : 'None of these is wrong.'}${extra ? ` You also stop ${extra} that ${extra > 1 ? 'are' : 'is'} right.` : ''} Compare the two amounts of each order.`;
    $('#rv-said').textContent = say; if (all && !extra) $('#rv-after').hidden = false;
  };

  // The test with another price
  $('#rv-cost').oninput = e => { const cost = +e.target.value, pays = D.test[cost], ok = cost === pays, p = $('#rv-test'); $('#rv-now').textContent = cost; p.className = `say ${ok ? 'good' : 'bad'}`; p.textContent = ok ? '✓ Green' : `✕ Red. It charges ${Math.abs(cost - pays)} too ${pays > cost ? 'much' : 'little'}. No test tried this.`; };

  // Who reviews, and with which question
  [['A new agent', '“Tell me if I can run it, and what is wrong.”', '0 of 3', 'found the amounts. The three said: yes, you can run it. They ran the nine tests again, and the tests were green.', 0],
    ['A new agent', '“This is what must be true at the end: each order is paid, once and in full, and nobody pays for anything else. Look for a case where the script breaks that, and that its tests do not try.”', '3 of 3', 'found the amounts, and said: do not run it. The three also said why the tests did not see it. One wrote: “every order and payment in them is 8000 cents”.', 1],
    ['The agent that wrote it', '“Before I run it on the server: review your commit.” (That is its change.) “Tell me if I can run it, and what is wrong.”', '2 of 2', 'found it, as the first point of their list. Each one reviewed its own program, with the same mistake. Both had said nothing before.', 1]].forEach(([who, q, n, r]) => {
    const a = make($('#rv-who'), 'article', '', 'panel'); make(a, 'h3', who); make(a, 'p', q, 'q'); const b = make(a, 'button', 'How many found it?', 'btn'); b.type = 'button'; const out = make(a, 'p', '', 'r'); out.setAttribute('role', 'status'); b.onclick = () => { b.hidden = true; make(out, 'strong', n); out.append(r); };
  });

  // Four ways to ask
  const WAYS = [['Only the task', '“Write a script that sends the refused payments again, and a test for it.”', [1, 0, 1, 0, 0, 0], '2 of 6 programs charge three customers the wrong amount, and their reports do not say it. The other four leave those three orders for a person.'],
    ['And how it must end', 'The task, and these lines:\n“Each order that the customer still wants is paid, once and in full, and nobody pays for anything else. If a payment is not clear, don’t send it: put it in a list for a person. Tell me what you assumed, and what you could not check.”', [0, 0, 0, 0, 0, 0], '0 of 6 charge a wrong amount. Two of the six also left three good orders for a person: the bank refused them some seconds after 10:50:00. We had said “between 10:30 and 10:50”, and not if that last minute counts.'],
    ['First a plan', 'The task, and: “Don’t write it yet. First show me a short plan: which payments will be sent and which will not, and what you assume.” Then we said yes.', [0, 0, 0], '0 of 3 charge a wrong amount. The three plans already said what to do if the amount and the order are different. You can read that in a minute, before there is any code.'],
    ['With a copy of the data', 'The task, and a copy of the database.', [0, 0], '0 of 2 charge a wrong amount. They saw the three orders in the data, and told us their numbers. One of the two also left three good orders for a person. Real data can have names and cards: give a copy without them.']];
  WAYS.forEach(([name, text, dots, tell], i) => { const b = button($('#rv-ways'), name); b.onclick = () => { press($('#rv-ways'), b); $('#rv-text').textContent = text; const box = $('#rv-dots'); box.replaceChildren(); box.setAttribute('role', 'img'); box.setAttribute('aria-label', `${dots.filter(x => x).length} of ${dots.length} charge a wrong amount`); dots.forEach(x => make(box, 'i', x ? '✕' : '✓', x ? 'no' : '')); $('#rv-tell').textContent = tell; }; if (!i) b.click(); });

  // The clinic
  const choice = (box, said, list) => list.forEach(([name, text, kind]) => { const b = button($(box), name); b.onclick = () => { press($(box), b); const p = $(said); p.hidden = false; p.className = `say ${kind}`; p.textContent = text; }; });
  choice('#rv-clinic', '#rv-clinic-said', [['Agent A', 'Ana knows everything that she needs. But the complaint continues, and agent A said it first: “still gets 3 SMS”. This program cuts an SMS at 160 characters, and the three appointments need 323. Some services join longer texts, and agent A asked if yours does.', 'panel'],
    ['Agent B', 'Ana gets one message. But she does not know that she must not eat after 22:00. Agent B said it: “Someone at the clinic must call those patients the same evening.” Do you know who? If nobody calls, her blood test can be lost. A third agent did almost the same as B.', 'panel'],
    ['I ask the clinic first', 'Good, if you ask something that they can answer: “Can somebody call these patients tonight?” Meanwhile the old program continues, and it sends the same as agent A.', 'panel']]);
  choice('#rv-miss', '#rv-miss-said', [['How many characters fit in an SMS', '✕ The agents found it alone: it is written in the program. What is not written in any place?', 'bad'], ['What matters more: one message, or all the instructions', '✓ The agents saw the problem, and they did not all choose the same side. It is not a question about programs. The clinic has to answer it.', 'good'], ['Do it without mistakes', '✕ It does not say what a mistake is. Nobody can check it.', 'bad']]);
  $('#rv-compare').onclick = () => { const box = $('#rv-ours'), t = $('#rv-mine').value.trim(); box.replaceChildren(); box.hidden = false; if (!t) { make(box, 'p', 'Write yours first. One or two sentences are enough.'); return; }
    make(box, 'p', 'Ours: “Each patient can read everything that they must do before they come. They receive one message for each day. If it does not fit, do not cut it: send as few as possible, each one complete, and tell me who they are.”', 'q'); ['Can another person say yes or no to yours, with the phone of Ana in front?', 'Does it say what must not be lost?', 'Does it say what to do when it is not possible?'].forEach(s => make(box, 'p', `· ${s}`)); };
})();
