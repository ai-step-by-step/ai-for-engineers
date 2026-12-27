// The page that a person sees, and the text that a program gets from it. Then another file, where the same ways end differently. The texts are saved from a real run.
lab('extract', (box, d) => {
  const WAYS = [['file', 'Letters of the file'], ['position', 'By position'], ['ocr', 'OCR'], ['each', 'Our mix']];
  const HOW = { file: 'It takes the letters that are inside the file, in the order of the file.', position: 'It puts together the words that are at the same height.', ocr: 'Optical character recognition: it makes an image of the page, and another program recognizes the letters.', each: 'Letters of the file. If it finds the drawn lines of a table, it also writes each row with the names of its columns, at the end. It uses OCR only for a page without text.' };
  const PAGE = [0, 0, 0, 0, 0, 1], ASKS = ['The row of the plan Regulated', 'How long Regulated keeps its logs, with the name of the column', 'What happens over the limit', 'How to keep a log longer', 'The sentence about files of 5 GB', 'The exception of customer 204'];
  let way = 0, fact = 0; const seen = new Set();
  const picture = el('img', { alt: '' }), holder = el('div', { className: 'page', tabindex: 0 }, picture), out = el('div', { className: 'piece out', tabindex: 0 }), says = el('p', { className: 'says', role: 'status' }), how = el('p');
  const list = picks(i => { fact = i; draw(true); }, 'Six facts of the file'), ways = tabs(WAYS.map(w => w[1]), i => { way = i; draw(true); });

  // When a fact is broken, the place where it is, and what happened to it
  const NEAR = [null, ['400 days', 'The number is there, and the name “Logs are kept” is in another line.'], ['request over the limit is refused until the next Old logs', 'The line continues with a title of the other column.'], ['customer exports it before', 'The sentence has a title of the other column in the middle.'],
    { file: ['ﬁles of up to 5 GB', 'It looks right to you. The PDF has one letter for “fi”, so a search for the word “files” does not find it.'], position: ['files of up to 5 GB', 'The end of the sentence is in the next line, after words of the other column.'] }, null];
  const near = id => NEAR[fact]?.[id] || (Array.isArray(NEAR[fact]) ? NEAR[fact] : null);

  // The words can continue on the next line, so a space of the fact is any space of the text
  const find = (text, words) => { const m = text.match(new RegExp(words.split(' ').map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+'))); return m ? [text.slice(0, m.index), el('mark', { textContent: m[0] }), text.slice(m.index + m[0].length)] : [text]; };
  function draw(move) {
    const id = WAYS[way][0], page = PAGE[fact], text = d.pages[id][page], ok = d.facts[id];
    const src = `assets/limits-${page + 1}.png`; if (picture.getAttribute('src') !== src) picture.src = src;
    picture.alt = page ? 'The second page, a scanned annex: two sentences about customers 118 and 204.' : 'The first page: a table with four plans, and under it a text in two columns.';
    how.textContent = HOW[id]; seen.add(`${id}${fact}`); list.draw(ASKS.map((t, i) => seen.has(`${id}${i}`) ? [ok[i] ? 'right' : '', ok[i] ? '✓' : '✗', t] : ['new', '·', t]), fact);
    out.replaceChildren(...text.trim() ? find(text, ok[fact] ? d.words[fact] : near(id)?.[0] || '\u0000') : ['(Nothing came out. There was no error.)']);
    says.replaceChildren(el('b', { className: ok[fact] ? 'good' : 'bad', textContent: ok[fact] ? 'The fact is complete in the text. ' : text.trim() ? 'The fact is broken. ' : 'The fact is lost. ' }), ok[fact] ? '' : text.trim() ? near(id)?.[1] || '' : 'Nothing came out of this page.');
    out.classList.toggle('broken', !ok[fact]);
    if (move) { const m = out.querySelector('mark'); out.scrollTop = m ? m.offsetTop - out.offsetTop - 120 : 0; }
  }

  // Another file: a way for each page, and only then what comes out
  const chosen = [null, null], results = el('div', { className: 'pair', role: 'status' });
  const RESULT = [
    { file: ['bad', 'The columns come out one after the other', 'All the countries, then all the hours. “20,000” is there, and nothing says that it is of Brazil.'], position: ['good', 'Each row is complete', 'The way that mixed two columns of text is the good one here. A row still needs its header: write the names, or keep both together.'], ocr: ['good', 'Each row is complete', 'It works here. For a page that has its letters inside, compare the numbers: OCR can change one.'], each: ['bad', 'The rule for tables found no table', 'It needs lines between the rows and the columns, and this table has none. It gave no error, and it left the columns one after the other.'] },
    { file: ['bad', 'Nothing', 'The page is an image. There was no error.'], position: ['bad', 'Nothing', 'There are no words in this page, only an image.'], ocr: ['half', 'It reads the page, and two numbers are wrong', 'The page says 13:15 and 35,000. The text says “a a” and “435,000”. A model can repeat it as a fact.'], each: ['half', 'It used OCR, and two numbers are wrong', 'The page says 13:15 and 35,000. The text says “a a” and “435,000”. A model can repeat it as a fact.'],
      none: ['good', 'It is the only safe one here', 'Ask for the original document, or let a person compare each number with the page. OCR reads this scan, and it changes two numbers without a warning.'] }];
  const other = [0, 1].map(p => {
    const text = el('div', { className: 'piece', tabindex: 0, hidden: true }), verdict = el('div', { className: 'v', hidden: true });
    const ask = choices(p ? 'And for the second page?' : 'Which way for the first page?', p ? [...WAYS, ['none', 'None of them alone']] : WAYS, id => { chosen[p] = id; const [kind, title, words] = RESULT[p][id]; text.hidden = verdict.hidden = false; text.textContent = d.next[id === 'none' ? 'ocr' : id][p].trim() || '(Nothing came out.)'; verdict.replaceChildren(el('h3', { className: kind === 'half' ? '' : kind, textContent: title }), el('p', { textContent: words })); end.hidden = !chosen.every(Boolean); });
    return el('div', {}, el('div', { className: 'page', tabindex: 0 }, el('img', { loading: 'lazy', src: `assets/bank-${p + 1}.png`, alt: p ? 'A scan of a typed note, a little turned: Spain, last hour is now 13:15. Brazil, largest payment is now 35,000. Japan, closed from 28 April to 6 May. Canada, arrives in 3 days until 18 June.' : 'A table without lines: country, last hour, arrives in, and largest payment, for five countries. A note under it.' })), ask, text, verdict);
  });
  const end = el('p', { className: 'says', hidden: true }, el('b', { textContent: 'You can change both choices. ' }), 'Look for one way that is right in the two pages. We found none.');
  results.append(...other);
  const first = el('div', {}, el('div', { className: 'facts' }, el('h3', { textContent: 'Choose a fact of the page, and look for it in the text' }), list, says), el('div', { className: 'pair' }, el('div', {}, el('h3', { textContent: 'What a person sees' }), holder), el('div', {}, el('h3', { textContent: 'What the search receives' }), ways, how, out)));
  const second = el('div', { hidden: true }, el('p', { className: 'says', textContent: 'A bank sends you this file. Its table has no lines between the rows, and its second page is a photo of a typed note. Choose a way for each page. A choice can be wrong here: you will see the text that it gives.' }), results, end);
  box.replaceChildren(tabs(['The limits of our API', 'Another file'], i => { first.hidden = i === 1; second.hidden = i === 0; }), first, second);
  draw();
});
