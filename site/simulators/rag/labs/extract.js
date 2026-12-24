// One PDF, and the text that comes out with each way. The texts are saved from a real run.
lab('extract', (box, data) => {
  const HOW = { file: 'The letters that the PDF has inside, in the order of the file.', position: 'Words at the same height make a line.', ocr: 'A program looks at an image of the page and recognizes the letters.', each: 'Text of the file, tables as rows with names, and OCR only for a page without text.' };
  const CASES = [{ name: 'A table', q: 'How long do we keep the logs of the plan Regulated?', fact: 1, page: 0, has: 'A table', find: /Regulated/, right: ['each', 'names'] }, { name: 'Two columns', q: 'What happens when a customer passes the limit?', fact: 2, page: 0, has: 'Two columns', find: /The gateway answers/, right: ['file', 'order'] }, { name: 'A scanned page', q: 'How long do we keep the logs of customer 204?', fact: 5, page: 1, has: 'Only an image', find: /Customer 204/, right: ['each', 'image'] }];
  const WHY = [
    { file: 'The row is there: “3,000 25 MB 400 days 1 hour”. The names of the columns are in another line. If a cut separates them, 400 days of what?', position: 'The same: the row is complete, and the values have no name.', ocr: 'It reads each number well, and it does not know that it is a table.', each: 'Each value has the name of its column, so the row is clear alone, in any chunk.' },
    { file: 'The file has the columns one after the other, so the sentences are complete. It depends on the program that made the PDF: look at yours.', position: 'It mixed the two columns: the line about the limit continues with one about files. A model can read a rule that nobody wrote.', ocr: 'It saw the columns and kept the order. But for a page that already has its text, it is a slower way that can change a letter.', each: 'It works too: here it uses the text of the file. You need the other rules for the other pages.' },
    { file: 'The page is empty, and there was no error. The search can never find it.', position: 'There are no words in the page, only an image. It is empty.', ocr: 'It works: the page is an image, and OCR reads it. It also runs on the pages that did not need it.', each: 'OCR runs only for this page, because it has no text. The others keep their exact letters.' }];
  const WEAK = { safe: 'It sounds good. Which failure of this page does it avoid?', names: 'Does the answer depend on the name of a column?', order: 'Is the problem here the order of the sentences?', image: 'Is there text inside this page of the file?' };
  const excerpt = (i, way) => {
    const lines = data.pages[way][CASES[i].page].split('\n').filter(l => l.trim()), at = lines.reduce((found, l, n) => CASES[i].find.test(l) ? n : found, -1);
    return at < 0 ? '' : lines.slice(Math.max(0, at - (i === 1 ? 1 : 4)), at + (i === 1 ? 6 : 1)).join('\n');
  };
  const ok = (i, way) => data.facts[way][CASES[i].fact];

  decision(box, {
    names: CASES.map(c => c.name), start: 'position', asks: 'Someone asks your assistant about a PDF', title: 'How do you get its text?', question: i => CASES[i].q,
    ways: [['file', 'The text of the file'], ['position', 'By the position of the words'], ['ocr', 'Recognize the letters (OCR)'], ['each', 'A way for each thing']],
    reasons: [['names', 'A number needs the name of its column'], ['order', 'The sentences must keep their order'], ['image', 'The page has no text inside, only an image'], ['safe', 'It keeps the page as a person sees it']],
    agent: 'Your agent says: “I read each line of the page by its position, so the text looks like the PDF.” Do you approve it?',
    path: [{ D: ['The PDF', '', 0, 1], I: ['Image', 'Of each page', 1, 0], T: ['Letters', 'Inside the file', 1, 1], P: ['Tables', 'As rows', 1, 2], X: ['Text', '', 2, 1], S: ['Search', '', 3, 1] }, ['DI', 'DT', 'DP']],
    how: way => HOW[way],
    view(i, way, open) {
      const lines = { file: ['DT', 'TX', 'XS'], position: ['DT', 'TX', 'XS'], ocr: ['DI', 'IX', 'XS'], each: ['DI', 'DT', 'DP', 'IX', 'TX', 'PX', 'XS'] }[way], good = ok(i, way);
      return { on: new Set(lines.flatMap(l => [...l])), lines, words: { D: CASES[i].has, T: way === 'position' ? 'By their height' : 'Inside the file', X: open ? excerpt(i, way) ? 'Comes out' : 'Empty' : 'What comes out', S: open ? good ? 'Can find it' : 'Cannot find it' : 'Receives it' }, state: open ? { S: good ? 'ok' : 'no' } : {} };
    },
    left: (i, way) => [el('h3', { textContent: 'The text that comes out' }), el('p', { className: 'piece', tabindex: 0, textContent: excerpt(i, way) || '(nothing)' })],
    answer: (i, way) => [el('h3', { textContent: 'What must be together' }), el('p', { className: ok(i, way) ? 'good' : 'bad', textContent: `${ok(i, way) ? '✓' : '✗'} “${data.words[CASES[i].fact]}”` })],
    judge(i, way, reason) {
      const good = way === CASES[i].right[0], why = reason === CASES[i].right[1];
      return { good, title: good ? 'Your choice works here' : ok(i, way) ? 'It works, but look at what it costs' : 'I would not approve it here', text: WHY[i][way], why, because: why ? good ? 'With it, you will know when to change.' : 'Now look for the way that fits it.' : WEAK[reason] };
    },
    sum: (i, way) => `One page is not a proof: this way kept ${data.facts[way].filter(Boolean).length} of ${data.names.length} facts of the PDF.`,
    note: 'One PDF of two pages, made for this example. The texts are the real result of each program.',
  });
});
