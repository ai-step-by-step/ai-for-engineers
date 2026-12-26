// The second document: four real ways to read it (second.py), and what a small model answered with each text (ask2.py).
{
  const box = $('#second'), Q = 'What is the largest payment to Brazil?';
  const NAMES = ['Country', 'Last hour', 'Arrives in', 'Largest'], ROWS = [['Mexico', '16:30', '1 day', '50,000'], ['Spain', '14:00', '2 days', '80,000'], ['Brazil', '15:00', '3 days', '20,000'], ['Japan', '11:30', '4 days', '60,000'], ['Canada', '17:00', '1 day', '90,000']];
  const WAYS = [
    { name: 'In the order of the file', how: 'It takes the words in the order in which they were saved.', text: 'Country\nMexico\nSpain\nBrazil\nJapan\nCanada\nLast hour\n16:30\n14:00\n15:00\n11:30\n17:00\nArrives in\n1 day\n2 days\n3 days\n4 days\n1 day\nLargest payment\n50,000\n80,000\n20,000\n60,000\n90,000',
      answers: [['The largest payment to Brazil is 80,000.', 'bad', 'With the whole text']], why: '80,000 is the one of Spain. This file was saved column by column, so “Brazil” and “20,000” are far from each other. Choose another one.' },
    { name: 'By position on the page', how: 'It joins the words that are at the same height.', text: ['Country Last hour Arrives in Largest payment', ...ROWS.map(r => r.join(' '))].join('\n'),
      answers: [['The largest payment to Brazil was $20,000.', 'good', 'With the whole page. There is no “$” on it: the model added it.'], ['The document does not provide information about the largest payment to Brazil.', 'bad', 'With the row of Brazil alone']], why: 'It works while the names travel with the rows. It is the same problem as before: one cut, and they are lost. Is there a text where each value has its name?' },
    { name: 'By the lines of the table', how: 'It looks for lines, and it takes what is between them. It is the one that worked with the first document.', text: '', answers: [], why: 'There is nothing to give. This table has no lines between its cells, so the program found no table. It gave no error either.' },
    { name: 'By the gaps between the words', how: 'It looks for the empty space between the columns. Then we write each value with its name.', text: null, answers: [['The largest payment to Brazil was made last hour at 15:00 and arrives in 3 days, with a total of 20,000 people involved.', 'bad', 'With the whole table']], why: 'Good choice: here each value has its name, and still the answer is wrong. One name came out badly. Compare with the page, and tap that name.' }];
  function begin() {
    const say = el('p', { role: 'status', tabIndex: -1 }), go = el('button', { type: 'button', className: 'do' }), out = el('pre', { className: 'raw' }), how = el('p', { className: 'how' }), chat = el('div', { className: 'chat', hidden: true }), seen = new Set(); let now = 0, choosing = false;
    const tabs = el('div', { className: 'tabs', role: 'group', 'aria-label': 'Ways to read the page' }, ...WAYS.map((w, i) => el('button', { type: 'button', textContent: w.name, onclick: () => show(i) })));
    const names = (last, press) => { out.replaceChildren(...ROWS.flatMap((r, n) => [...r.flatMap((v, c) => { const t = c === 3 ? last : NAMES[c]; return [press ? el('button', { type: 'button', textContent: t, onclick: e => press(c, e.target) }) : el('b', { textContent: t, className: c === 3 && last !== 'Largest' ? 'new' : '' }), `: ${v}. `]; }), n < 4 ? '\n' : ''])); };
    function show(i) {
      now = i; const w = WAYS[i]; seen.add(i); [...tabs.children].forEach((b, n) => { b.setAttribute('aria-pressed', n === i); b.classList.toggle('seen', seen.has(n) && !choosing); });
      how.textContent = w.how; if (w.text === null) names('Largest'); else out.textContent = w.text || '(nothing came out)';
      if (choosing) { chat.hidden = true; ask(); return; }
      const left = 4 - seen.size; say.textContent = left ? `Compare this text with the page. Can you still tell which payment belongs to Brazil? ${left} more to open.` : 'You have seen the four. Now choose the one that you would give to the assistant.'; go.hidden = left > 0;
      go.textContent = 'Choose'; go.onclick = () => { choosing = true; show(now); };
    }
    function ask() { say.textContent = `Someone will ask: “${Q}” Which text do you give to the assistant?`; go.hidden = false; go.textContent = 'Give it this one'; go.onclick = give; }
    function talk(rows) { chat.hidden = false; chat.replaceChildren(); const add = (icon, text, kind, small) => { chat.insertAdjacentHTML('beforeend', icon); chat.append(el('p', { className: kind }, text, small ? el('small', { textContent: small }) : null)); }; add(YOU, Q, ''); rows.forEach(([t, k, s]) => add(BOT, t, k, s)); }
    function give() {
      const w = WAYS[now]; go.hidden = true; say.textContent = w.why; say.focus({ preventScroll: true }); if (w.answers.length) talk(w.answers);
      if (now !== 3) return;
      tabs.hidden = true;
      names('Largest', (c, b) => { out.querySelectorAll('.miss').forEach(x => { x.className = ''; }); if (c !== 3) { b.className = 'miss'; say.textContent = `“${NAMES[c]}” is the same on the page. Try another name.`; return; }
        names('Largest'); out.querySelectorAll('b').forEach((x, n) => { if (n % 4 === 3) x.className = 'hit'; }); say.textContent = 'Yes. The page says “Largest payment”. The program cut the name, and the model invented the people. Nothing gave an error.'; go.hidden = false; go.focus({ preventScroll: true }); go.textContent = 'Correct the name'; go.onclick = () => {
          names('Largest payment'); talk([[...WAYS[3].answers[0].slice(0, 2), 'Before, with the name “Largest”'], ['The largest payment to Brazil was 20,000.', 'good', 'Now, with the name “Largest payment”']]); say.textContent = 'One word was missing in the names, and the answer changed. You found it because you looked at the page.'; go.textContent = 'Start again'; go.onclick = begin; }; });
    }
    box.replaceChildren(el('div', { className: 'now' }, say, go), el('div', { className: 'desk' }, el('div', { className: 'side' }, el('h3', { textContent: 'The page' }), el('img', { src: 'bank.png', alt: 'A table without lines between its cells. Country, last hour, arrives in, largest payment. Mexico 16:30, 1 day, 50,000. Spain 14:00, 2 days, 80,000. Brazil 15:00, 3 days, 20,000. Japan 11:30, 4 days, 60,000. Canada 17:00, 1 day, 90,000.' })), el('div', { className: 'side' }, el('h3', { textContent: 'Four ways to read it' }), tabs, how, out)), chat);
    show(0);
  }
  begin();
}
