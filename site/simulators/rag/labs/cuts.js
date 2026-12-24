// Three questions, and the exact text that the model reads with each cut. Python made it with the example.
lab('cuts', (box, data) => {
  const NAMES = { 200: 'every 200 characters', 400: 'every 400 characters', 800: 'every 800 characters', section: 'by section', sentence: 'by sentence', parent: 'by sentence, and give the section' };
  const HOW = { 200: 'Every 200 characters, without looking at the text.', 400: 'Every 400 characters, without looking at the text.', 800: 'Every 800 characters, without looking at the text.', section: 'The headings of the document say where to cut.', sentence: 'The search compares each sentence, and the model reads only those.', parent: 'The search compares each sentence, and the model reads the section around it.' };
  const RIGHT = ['together', 'one', 'together'], GOOD = [['section', 'parent'], ['sentence', 'parent'], ['section']];
  const WHY = [
    { 200: 'The cut fell inside a word: “signe” and “d by two people” are in two pieces, mixed with other rules. A model can join them, or not.', 400: 'The pieces are longer, and the cut fell inside the same word. The model reads the double, and the rule is still broken.', 800: 'The rule and its exception are there, with two other topics around them.', section: 'The section has the 90 days, the exception, and the form. The author already put together what goes together.', sentence: 'It gives one rule without the other. The answer sounds complete, and it is not.', parent: 'A sentence was enough to find it, and the section brings the exception. It is the least text that is complete.' },
    { 200: 'It works here, because the sentence is shorter than the cut and it fell inside.', 400: 'It works, and it reads more than the question needs.', 800: 'It works, and the model reads 2,400 characters for one sentence.', section: 'It works. For one sentence, the model reads three complete sections.', sentence: 'One sentence has the answer, so the smallest piece is enough. Now look at the other questions: this cut leaves many of them in half.', parent: 'It works. Two of the three sentences are of the same section, so the model reads two sections and not three.' },
    { 200: 'A piece of the right section arrived. It says what goes wrong if you do it at once, and the cut left the step out.', 400: 'The piece with the start of the right section arrived, and the cut fell before the step.', 800: 'It works, because the piece is so large that the step is inside. It is also the most text to read.', section: 'The right section arrived in the third place, and it has the step. With only two chunks, it would be lost.', sentence: 'The question says “back”, and it found “there is no way back”, about the keys of the bank. The sentence with the answer does not say “normal”.', parent: 'It searches by sentence, so it makes the same mistake, and it gives the complete section about the keys. The good way of the other cases fails here.' }];
  const WEAK = { small: 'Smaller is easier to find when one sentence has the answer. Read what the question needs.', overlap: 'It can repair a cut that you saw. In our 26 questions it won one with 200 characters, and lost one with 400 and with 800.', one: 'Count the sentences that the answer needs. Is there a condition, or an exception?', together: 'Here one sentence is enough. What does the rest of the text add?' };

  decision(box, {
    names: ['A rule with an exception', 'One fact', 'Other words'], start: '400', asks: 'Someone asks your assistant', title: 'How do you cut the handbooks?', question: i => data.cases[i].question,
    ways: [['200', 'Every 200 characters'], ['400', 'Every 400 characters'], ['800', 'Every 800 characters'], ['section', 'By section'], ['sentence', 'By sentence'], ['parent', 'By sentence, and give the section']],
    reasons: [['together', 'What the answer needs must arrive together'], ['one', 'One sentence has the complete answer'], ['small', 'Smaller pieces are always more precise'], ['overlap', 'An overlap can repair a bad cut later']],
    agent: 'Your agent says: “I cut every 400 characters. It is simple, and it works for any document.” Do you approve it?',
    path: [{ D: ['Handbooks', '24 sections', 0, 0], C: ['Cut', '', 1, 0], F: ['Search', 'Finds three', 2, 0], G: ['Section', 'Of each sentence', 2, 1], R: ['Assistant', '', 3, 0] }, [], { height: 176 }],
    how: way => HOW[way],
    view(i, way, open) {
      const r = data.cases[i].reads[way], parent = way === 'parent';
      return { on: new Set(['D', 'C', 'F', 'R', ...parent ? ['G'] : []]), off: new Set(['G']), lines: parent ? ['DC', 'CF', 'FG', 'GR'] : ['DC', 'CF', 'FR'], words: { C: `${data.all[way].chunks} chunks`, R: open ? { complete: 'All of it', half: 'Only a half', nothing: 'Not found' }[r.end] : 'Reads them' }, state: open ? { R: r.end === 'complete' ? 'ok' : 'no' } : {} };
    },
    left(i, way) { const c = data.cases[i]; return [el('h3', { textContent: `The model reads ${number(c.reads[way].characters)} characters` }), ...c.reads[way].texts.map(t => piece(t, c.needs))]; },
    answer(i, way) { const c = data.cases[i], all = c.reads[way].texts; return [el('h3', { textContent: 'What the answer needs' }), ...c.needs.map(n => { const ok = all.some(t => t.includes(n)); return mark(ok, `“${n}”`); })]; },
    judge(i, way, reason) {
      const done = data.cases[i].reads[way].end === 'complete', good = GOOD[i].includes(way), why = reason === RIGHT[i];
      return { good, title: good ? 'Your choice works here' : done ? 'It works, but look at what it reads' : 'I would not approve it here', text: WHY[i][way], why, because: why ? good ? 'With it, you will know when to change.' : 'Now look for the cut that fits it.' : WEAK[reason] };
    },
    wide: () => more(`All the cuts, with the ${data.of} questions`, table(['Cut', 'Chunks', 'Complete', 'Half', 'Characters'], Object.entries(data.all).sort((a, b) => a[1].complete - b[1].complete).map(([id, a]) => [NAMES[id][0].toUpperCase() + NAMES[id].slice(1), ...[a.chunks, a.complete, a.half, a.characters].map(number)]))),
    sum: (i, way) => `One question is not a proof: ${NAMES[way]}, ${data.all[way].complete} of ${data.of} answers were complete, with ${number(data.all[way].characters)} characters to read.`,
    note: 'The text is what our search returned. The green part is what the answer needs. No model wrote an answer.',
  });
});
