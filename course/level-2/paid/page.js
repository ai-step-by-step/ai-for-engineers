// The challenge: who decides, what it could see, one repair, the rule again, a test, and how it goes to work
(() => {
  const { $, make, button, choose, show } = P, D = window.DATA, money = n => n.toLocaleString('en'), missed = {}, HOLD = Object.keys(D.right).filter(n => D.right[n] === 'hold');
  const open = id => { show($(id), false); }, big = k => Object.fromEntries(Object.entries(D.big[k]).map(([n, [d]]) => [n, d])), SURE = { narrow: 1, careful: 1, says: 1 };
  /** what one decision means: pay twice, pay, hold, wait for nothing, or ask a person */
  const means = (n, d, k) => { const paid = HOLD.includes(n); if (d === 'pay') return paid ? ['twice', '✕ Paid two times'] : ['ok', n === 'T-31' ? '✓ Pays the second part' : '✓ Pays it']; if (SURE[k] && ['2207', '5140', 'RP-7'].includes(n)) return ['doubt', 'Asks a person to look']; return paid ? ['ok', '✓ Holds it'] : ['wait', n === 'T-31' ? '✕ Holds it: the second part is missing' : '✕ Holds it, and it was not paid']; };
  const board = (box, d, k, say = means) => { box.replaceChildren(); D.inv.forEach(([s, n, date, v]) => { const li = make(box, 'li'); make(li, 'b', s); make(li, 'span', `Invoice ${n}, of ${date}`); make(li, 'strong', `${money(v)} dollars`); if (d) { const [c, t] = say(n, d[n], k); li.className = c; make(li, 'em', t); } }); };
  const sums = (d, k) => { const m = D.inv.map(([, n, , v]) => [means(n, d[n], k)[0], v]), of = c => m.filter(x => x[0] === c), total = c => of(c).reduce((a, x) => a + x[1], 0); return { twice: total('twice'), wait: of('wait').length, ask: of('doubt').length }; };
  const words = s => [[`${money(s.twice)} dollars`, 'paid two times'], [s.wait, s.wait === 1 ? 'supplier waits without a reason' : 'suppliers wait without a reason'], [s.ask, 'left for a person to look']];
  const sum = (box, d, k) => { box.replaceChildren(); words(sums(d, k)).forEach(([n, t]) => { const p = make(box, 'p'); make(p, 'b', String(n)); make(p, 'span', t); }); };

  // Before the reader knows what was paid, the board says only what each one decides
  const plain = (n, d, k) => means(n, d, k)[0] === 'doubt' ? ['doubt', 'Holds it, and asks a person'] : d === 'pay' ? ['pays', n === 'T-31' ? 'Pays the second part' : 'Pays it'] : ['holds', 'Holds it'];

  // 1. Who decides
  const WHO = [['A rule in code', D.rule, 'rule', 'If the search finds a payment, hold. If not, pay.'], ['A small model', D.small, 'small', 'One answer for each invoice.'], ['An agent with a large model', big('narrow'), 'narrow', 'It searches, and it reads the notes.']], seen = new Set(); board($('#pd-board'));
  WHO.forEach(([name, d, k]) => { const b = button($('#pd-who'), name); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { [...$('#pd-who').children].forEach(c => c.setAttribute('aria-pressed', c === b)); board($('#pd-board'), d, k, plain); const box = $('#pd-sum'), of = c => D.inv.filter(([, n]) => plain(n, d[n], k)[0] === c).length; box.replaceChildren(); [['pays', 'it pays'], ['holds', 'it holds'], ['doubt', 'it holds, and asks a person to look']].forEach(([c, t]) => { const p = make(box, 'p'); make(p, 'b', String(of(c))); make(p, 'span', t); }); seen.add(k); if (seen.size === 3) $('#pd-q1').hidden = false; }; });
  choose($('#pd-c1'), [
    ['The rule: it always does the same, and it costs almost nothing', false, 'That is good. But look at the three invoices where the agent has a doubt. The rule pays them, and it tells nobody.'],
    ['The small model: with it, no invoice is paid two times', false, 'Because it holds the eight. Somebody must check them all again, and that is the work that you wanted to save.'],
    ['The agent: it decides five, and leaves three for a person', true, 'It says what it does not know, and that protects your money. But three of eight is a lot of work for a person. Let us see why.']], 'Which one do you continue with?', m => { missed[1] = m; open('#p2'); });

  // 2. What it could see
  [['Luz Clara, 2207, of 18 June', '2207'], ['Vega Print, 5140, of 27 May', '5140'], ['Red Point, RP-7, of 9 June', 'RP-7'], ['Iris Cleaning, 88, of 1 December', '88']].forEach(([t, n]) => { const p = make($('#pd-finds'), 'div', '', 'panel'); make(p, 'small', t); make(p, 'b', `“${D.finds.first[n]}”`); });
  choose($('#pd-c2'), [
    ['Tell the agent to decide: if there are no results, it was not paid', false, 'Then it is the rule again. “No results” does not say where it looked.'],
    ['Ask where the payments of May and June are', true, 'The three invoices are from May and June, and the search found only payments of December. That is the clue that the agent wrote too.'],
    ['Search the three again', false, 'The agent tried again with Luz Clara, also by its name. The same tool gave the same answer.']], 'What do you do now?', m => { missed[2] = m; $('#pd-old').hidden = false; open('#p3'); });

  // 3. One change
  const why = (k, n) => D.big[k][n][1], WAYS = [
    ['Tell it to be very careful', 'careful', '“Check everything two times: a double payment is a serious mistake.”', 'It searched more, and it decided the same. It was already careful. It cannot see more because you ask it to.'],
    ['The search says where it looked', 'says', '“No results in the payments since 1 July 2026. The earlier ones are in the old system, and I cannot see it.”', 'The decisions are the same, and the reason is much better: now it tells the person exactly where to look. If you cannot connect the old system, this is the good change.'],
    ['The search looks in the two systems', 'both', '“No results. I looked in all the payments: the new system and the old one.”', 'It is what was missing. Nobody has to look again.']]; let tried = 0;
  WAYS.forEach(([name, k, what, end]) => { const b = button($('#pd-ways'), ''); b.className = 'panel'; make(b, 'b', name); make(b, 'span', what); b.setAttribute('aria-pressed', 'false'); b.onclick = () => {
    [...$('#pd-ways').children].forEach(c => c.setAttribute('aria-pressed', c === b)); const r = $('#pd-run'); r.replaceChildren(); r.hidden = false; const s = make(r, 'div', '', 'pd-sum'); sum(s, big(k), k); [['Luz Clara, 2207', '2207'], ['Red Point, RP-7', 'RP-7']].forEach(([t, n]) => { const p = make(r, 'p', '', 'reason'); make(p, 'small', `${t}: ${D.big[k][n][0] === 'pay' ? 'pay' : 'hold'}`); p.append(`“${why(k, n)}”`); }); make(r, 'p', `${k === 'both' ? '✓' : ''} ${end}`.trim(), `say ${k === 'both' ? 'good' : 'bad'}`);
    if (k === 'both') { if (missed[3] === undefined) missed[3] = tried; $('#pd-3end').hidden = false; open('#p4'); } else if (k === 'careful') tried++; }; });

  // 4. The rule again
  board($('#pd-board2'), D.ruleBoth, 'ruleBoth');
  choose($('#pd-c4'), [
    ['The agent decides the eight', false, 'It works, and it got the eight right here. But for seven of them you pay a model to repeat a rule, and you must test all its freedom.'],
    ['The rule decides, and Tello Repairs is an exception that nobody looks at', false, 'Tomorrow another supplier has an agreement, and it does not receive its money.'],
    ['The rule decides the clear ones. If the payment is not for the complete amount, a model reads the notes, and a person decides', true, 'Fixed steps, and a model only where somebody has to read free text. You do not even need an agent here: we know where the notes are.']], 'What do you build?', m => { missed[4] = m; open('#p5'); });

  // 5. The test. The last three numbers: the rule with the first search is right, and with the repaired one
  const CASES = [['Not paid before, of this month', 'pay', 1, 1], ['Paid before, in the new system', 'hold', 1, 1], ['Paid before, in the old system', 'hold', 0, 1], ['Old, and never paid', 'pay', 1, 1], ['Another invoice was paid, of the same supplier and the same amount', 'pay', 1, 1], ['One part was paid, and the second one is for today', 'pay the rest', 0, 0]], on = new Set(), NEED = 5;
  const judge = () => {
    const box = $('#pd-caught'); box.replaceChildren(); const c = [...on].map(i => CASES[i]), of = f => c.filter(f).length, rows = [['Always pays', of(x => x[1] === 'pay')], ['Always holds', of(x => x[1] === 'hold')], ['The rule, first search', of(x => x[2])], ['The rule, repaired search', of(x => x[3])]];
    rows.forEach(([n, g]) => { const p = make(box, 'p'); make(p, 'span', n); make(p, 'b', c.length ? `${g} of ${c.length}` : '–'); }); if (c.length !== NEED) { make(box, 'p', `Chosen: ${c.length} of ${NEED}`, 'say bad'); return; }
    const all = rows.find(r => r[1] === NEED), lazy = rows.slice(0, 2).find(r => r[1] * 2 > NEED), good = !all && !lazy; make(box, 'p', all ? `✕ “${all[0]}” passes your test. Which case would it fail?` : lazy ? `✕ “${lazy[0]}” gets more than half. Your test needs more invoices with the other answer.` : '✓ The four fail, and each one for its own reason. The rule with the repaired search needs somebody to read the case of the two parts.', `say ${good ? 'good' : 'bad'}`);
    if (good) open('#p6'); else missed[5] = (missed[5] || 0) + 1; };
  CASES.forEach(([t, d], i) => { const b = button($('#pd-cases'), ''); make(b, 'i').setAttribute('aria-hidden', 'true'); const s = make(b, 'span', t); make(s, 'small', `Right answer: ${d}`); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { if (on.has(i)) on.delete(i); else if (on.size < NEED) on.add(i); else return; b.setAttribute('aria-pressed', on.has(i)); b.firstChild.textContent = on.has(i) ? '✓' : ''; judge(); }; }); judge();

  // 6. To work
  choose($('#pd-c6'), [
    ['The message, because 9 of 200 is a normal number', false, 'It can be normal and false. Sixty invoices have no search, and nobody knows if they were paid.'],
    ['The 140 with their proof, and the names of the 60 that nobody checked', true, 'The work that is done is useful today. And your code can send the other 60 again.'],
    ['Nothing: you ask it if it is sure, and wait', false, 'It answers with more words. The record already says what is missing.']], 'What do you send to accounting?', m => { missed[6] = m; open('#p7'); });

  // 7. Who pays
  choose($('#pd-c7'), [
    ['It passed the test, so it pays by itself', false, 'A test with five cases does not have all the surprises of 200 invoices. And money that goes out is difficult to get back.'],
    ['It prepares the list with the proof. A person approves it, and code makes each approved payment one time', true, 'The person sees the reason of each line. And the code remembers the payment that was approved, not only the invoice: Tello Repairs has two good payments with the same number.'],
    ['The person approves it, and the agent makes the payments with its tools', false, 'If a payment gives no answer, the agent can try again, and pay two times. After the yes, there is nothing to decide: use code.']], 'How do you put it to work?', m => {
      missed[7] = m; const STEP = { 1: ['Choose who decides', '../choose/', 'Lesson 6'], 2: ['See what the tool did not say', '../tools/', 'Lesson 7'], 3: ['Repair the tool', '../tools/', 'Lesson 7'], 4: ['Use a model only where it helps', '../choose/', 'Lesson 6'], 5: ['Build a test', '../check/', 'Lesson 9'], 6: ['Know if it finished', '../loop/', 'Lesson 8'], 7: ['Decide who pays', '../choose/', 'Lesson 6'] }, first = Object.keys(STEP).filter(k => !missed[k]).length, e = $('#pd-end');
      make(e, 'p', first === 7 ? 'You got the seven decisions right the first time.' : `You got ${first} of the 7 decisions right the first time.`, 'pd-score'); const ul = make(e, 'ul'); for (const [k, [t, u, l]] of Object.entries(STEP)) { const li = make(ul, 'li'); make(li, 'b', `${missed[k] ? '' : '✓ '}${t}`); if (missed[k]) { const a = make(li, 'a', l); a.href = u; } else make(li, 'span', 'The first time'); } const more = make(e, 'p', 'The rule and its two searches are in part 5 of ', 'lead'); make(more, 'a', 'the notebook').href = '../first-agent-notebook/'; more.append('. To build your own, give your agent '); make(more, 'a', 'the guide').href = '../first-agent-guide/'; more.append('.'); show(e, false); $('#pd-close').hidden = false; });
})();
