// says: It is 10:41. Four answers arrive about the payments, from different places and hours. Code looks at each one, and you decide which ones the model may read.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { a1: ['Production, 10:40', '68 of 100 failed'], a2: ['Test, 10:40', '0 of 100 failed'], a3: ['Production, 09:50', '0 of 100 failed'], a4: ['Production', 'It did not answer'], check: ['Your code looks at', 'The place'], model: ['The model may read', '…'] },
    areas: ['a1 check model', 'a2 check model', 'a3 check model', 'a4 check model'], columns: '1.2fr 1fr 1fr', gap: '18px 90px', phone: ['a1 check', 'a2 check', 'a3 check', 'a4 check', 'model model'], tall: true, steps: [
      { say: 'It is 10:41, and the payments are failing. Four answers arrive.', go: [['a1', 'check'], ['a2', 'check'], ['a3', 'check'], ['a4', 'check']] },
      { say: 'They do not agree. Code looks at the place of each one.', on: ['check'], look: 'check' },
      { say: 'Then it looks at the hour.', on: ['check'], look: 'check', text: { check: 'The hour' } },
      { say: 'Which ones may the model read as the state of the shop? You decide first.', go: [['check', 'model']], on: ['model'], look: 'model', text: { model: 'Which ones?' } }] });
})(MOVES, document.getElementById('mv'));
