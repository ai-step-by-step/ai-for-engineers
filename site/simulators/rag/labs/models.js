// One question in two languages and a large collection, with three models of embeddings. Python made the vectors and the places.
lab('models', (box, data) => {
  const NAMES = { 'bge-small-en': 'the small English model', 'mpnet-en': 'the larger English model', 'e5-small-multilingual': 'the multilingual model' }, ENGLISH = i => i === 0 || i === 2;
  const GOOD = [['bge-small-en', 'mpnet-en', 'e5-small-multilingual'], ['e5-small-multilingual'], ['bge-small-en']], RIGHT = ['measure', 'language', 'space'];
  const WHY = [
    { 'bge-small-en': 'The right section is first, and in our 26 questions it is always among the first three.', 'mpnet-en': 'The right section is first. In all the questions it wins one first place, with vectors of double the size.', 'e5-small-multilingual': 'The right section is second, so the assistant reads it too. In all the questions it is close to the other two.' },
    { 'bge-small-en': 'The section is number 20 of 24. The model gave numbers without any error, but it learned from English.', 'mpnet-en': 'A larger model did not help: number 13 of 24. It also learned from English.', 'e5-small-multilingual': 'The same question, in another language, finds the same section in the first place. The documents are still in English.' },
    { 'bge-small-en': 'Half of the memory of the larger one, and one first place less in 26 questions. If one bit for each number is enough for your first search, it is 0.5 GB.', 'mpnet-en': 'It works, and it needs double the memory for one more first place in 26. That can be chance: ask for more questions before you pay for it.', 'e5-small-multilingual': 'It has the same size as the small English one. If your users write only in English, it gives you nothing more here, and it loses much more if you compress it to one bit.' }];
  const WEAK = { rank: 'A ranking uses the texts of others. In ours, the three models were almost equal in English, and very different in Spanish.', measure: 'Always compare them. In this case, one fact already removes some of the models.', language: 'The users of this case write in English, and the three models read it.', space: 'With 24 sections, the size does not matter. Look at what your users write.' };
  const gb = (way, bits) => (data.all[way].numbers * bits / 8 * 1e7 / 1e9).toFixed(1);
  decision(box, {
    names: ['In English', 'In Spanish', 'Ten million pieces'], start: 'mpnet-en', asks: 'Someone asks your assistant', title: 'Which model makes the vectors?', question: i => data.questions[i === 1 ? 1 : 0],
    ways: [['bge-small-en', 'A small one, for English'], ['mpnet-en', 'A larger one, for English'], ['e5-small-multilingual', 'A small one, for many languages']],
    reasons: [['measure', 'Our own questions decide, and not a ranking'], ['language', 'It knows the language of our users'], ['rank', 'It is higher in a public ranking'], ['space', 'Its vectors take less memory, and it finds almost the same']],
    agent: 'Your agent says: “I took the larger model. It has more numbers, so it understands more.” Do you approve it?',
    path: [{ Q: ['Question', '', 0, 0], D: ['Handbooks', '24 sections', 0, 1], M: ['Model', '', 1, .5], V: ['Vectors', 'Which are close?', 2, .5], R: ['Assistant', '', 3, .5] }, [], {}],
    how: way => ({ 'bge-small-en': 'BGE small, 384 numbers for each text.', 'mpnet-en': 'MPNet base, 768 numbers for each text.', 'e5-small-multilingual': 'E5 small, 384 numbers for each text, trained with about 100 languages.' })[way],
    view(i, way, open) { const place = data.found[way][ENGLISH(i) ? 'english' : 'spanish'].place; return { on: new Set('QDMVR'), lines: ['QM', 'DM', 'MV', 'VR'], words: { Q: ENGLISH(i) ? 'In English' : 'In Spanish', D: i === 2 ? 'Ten million pieces' : '24 sections', M: `${data.all[way].numbers} numbers`, R: open ? i === 2 ? `${gb(way, 32)} GB in memory` : place <= 3 ? 'It reads the rule' : 'It does not read it' : 'Reads three' }, state: open && i < 2 ? { R: place <= 3 ? 'ok' : 'no' } : {} }; },
    left(i, way) {
      if (i === 2) return [el('h3', { textContent: 'Memory for ten million vectors' }), table(['Each number is', 'Memory'], [['A complete number, 4 bytes', `${gb(way, 32)} GB`], ['One bit: positive or not', `${gb(way, 1)} GB`]]), el('p', { textContent: 'Without the index, the text, or a copy.' })];
      const found = data.found[way][ENGLISH(i) ? 'english' : 'spanish'];
      return [el('h3', { textContent: 'The first three sections' }), el('ol', {}, ...found.first.map(t => el('li', {}, t === data.right ? el('mark', { textContent: t }) : t)))];
    },
    answer(i, way) {
      const a = data.all[way];
      if (i === 2) return [el('h3', { textContent: 'Right section in the first three' }), el('p', { textContent: `Complete numbers: ${a.english[1]} of 26.` }), el('p', { textContent: `One bit for each number: ${a.bits[1]} of 26.` })];
      const place = data.found[way][ENGLISH(i) ? 'english' : 'spanish'].place;
      return [el('h3', { textContent: 'The section with the answer' }), mark(place <= 3, `“${data.right}” is number ${place} of 24`)];
    },
    judge(i, way, reason) { const good = GOOD[i].includes(way), decides = reason === RIGHT[i], why = decides || ((reason === 'measure' || reason === 'language' && i !== 1) && 'also'); return { good, title: good ? 'Your choice works here' : i === 2 ? 'It works, but look at its price' : 'I would not approve it here', text: WHY[i][way], why, because: decides ? good ? 'It is something that you can check.' : 'Now look for the model that fits it.' : WEAK[reason] }; },
    wide: () => more('The three models, with the 26 questions', table(['Right section in the first three', 'English', 'Spanish', 'English, one bit'], Object.entries(data.all).map(([n, a]) => [NAMES[n][0].toUpperCase() + NAMES[n].slice(1), a.english[1], a.spanish[1], a.bits[1]]))),
    sum: (i, way) => `With ${NAMES[way]}, the right section is in the first three for ${data.all[way].english[1]} of 26 questions in English, and for ${data.all[way].spanish[1]} in Spanish.`,
    note: 'The places are what our search returned. The memory of ten million pieces is a calculation, and our 24 sections do not say how a collection of that size behaves.',
  });
});
