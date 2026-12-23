// It reads the table above, so that the facts are written only once. A column is found by its name.
lab('models', box => {
  const table = box.previousElementSibling, names = [...table.querySelectorAll('th')].map(th => th.textContent.toLowerCase());
  const list = [...table.querySelectorAll('tbody tr')].map(tr => Object.fromEntries([...tr.children].map((c, i) => [names[i], c.textContent])));
  const column = word => names.find(n => n.includes(word)), WHERE = column('where'), LANGUAGE = column('language'), TOKENS = column('token'), MODEL = names[0];
  const TESTS = { own: ['The text may not leave our computers', m => m[WHERE].includes('Your computers')], api: ['We want an API, and to operate nothing', m => m[WHERE].includes('API')], languages: ['Users do not ask only in English', m => m[LANGUAGE].startsWith('Multilingual')], long: ['Some chunks have more than 2,048 tokens', m => +m[TOKENS].replace(/,/g, '') > 2048] };
  many(box.querySelector('.pick'), Object.entries(TESTS).map(([id, [words]]) => [id, words]), on => {
    const both = on.has('own') && on.has('api'), left = both ? [] : list.filter(m => [...on].every(id => TESTS[id][1](m)));
    verdict(box, left.length > 0, left.length ? `${left.length} of ${list.length} remain.` : both ? 'None remains. If you operate nothing, the text goes to an API. Decide which mark is a real requirement.' : 'None remains. Decide which mark is a real requirement, or look for other models.');
    box.querySelector('.left').replaceChildren(...left.map(m => el('li', { textContent: m[MODEL] })));
  });
});
