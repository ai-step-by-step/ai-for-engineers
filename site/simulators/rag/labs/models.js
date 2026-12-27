// The same questions, in two languages, with three models of embeddings. Each model has a ladder with the 24 sections, and we look for the place of the right one. Python made the vectors and the places.
lab('models', (box, d) => {
  const MODELS = [['bge-small-en', 'BGE small'], ['mpnet-en', 'MPNet base'], ['e5-small-multilingual', 'E5 small']], ABOUT = ['It learned from English. 384 numbers for each text.', 'It learned from English. 768 numbers for each text.', 'It learned from about 100 languages. 384 numbers for each text.'];
  let language = 'english', asked = 0; const total = d.right.length, seen = { english: new Set(), spanish: new Set() };
  const list = picks(i => { asked = i; draw(); }, 'The questions'), ladders = el('div', { className: 'ladders' }), says = el('p', { className: 'says', role: 'status' }), sums = el('p', { className: 'sums' });
  list.classList.add('long');
  function draw() {
    const places = MODELS.map(([id]) => d.found[id][language]); seen[language].add(asked);
    list.draw(d.questions[language].map((q, i) => seen[language].has(i) ? [places.every(p => p[i][0] <= 3) ? 'right' : '', String(places.filter(p => p[i][0] <= 3).length), q] : ['new', '·', q]), asked);
    says.replaceChildren('The answer is in the section ', el('b', { textContent: `“${d.sections[d.right[asked]]}”` }), '. Where does each model put it?');
    ladders.replaceChildren(...MODELS.map(([, name], m) => {
      const [place, first] = places[m][asked];
      return el('div', {}, el('h3', { textContent: name }), el('p', { textContent: ABOUT[m] }), el('ol', { role: 'img', 'aria-label': `The right section is number ${place} of ${d.sections.length}` }, ...d.sections.map((_, i) => el('li', { className: i + 1 === place ? 'me' : '' }))),
        el('p', {}, el('b', { className: place <= 3 ? 'good' : 'bad', textContent: `Number ${place} of ${d.sections.length}. ` }), place <= 3 ? 'The assistant reads it.' : `The assistant reads “${first.map(i => d.sections[i]).join('”, “')}”.`));
    }));
    const both = seen.english.size && seen.spanish.size;
    sums.replaceChildren(...both ? [el('b', { textContent: `In the first three, of ${total} questions. ` }), MODELS.map(([id, name]) => `${name}: ${d.all[id].english[1]} in English, ${d.all[id].spanish[1]} in Spanish`).join('. ') + '.'] : ['Try some questions, and then the same ones in Spanish. The sections stay in English.']);
  }
  box.replaceChildren(tabs(['The question in English', 'The same question in Spanish'], i => { language = i ? 'spanish' : 'english'; list.lang = i ? 'es' : 'en'; draw(); }), el('div', { className: 'g' }, el('div', {}, list, el('p', { className: 'key', textContent: 'The number next to a question: how many of the three models put its section in the first three.' })), el('div', { className: 'm' }, says, ladders, sums)));
  draw();
});
