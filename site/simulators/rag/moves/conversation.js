// data: talking
// says: A person asks how to restart a service, and then “And at midnight?”. With those three words alone, the right section is number 14 of the search. With the first question in front, it is number 1. A small model that writes the question again changes it, and the right section is number 2.
const T = DATA.talks[0], [, alone, wrong] = T.short.alone, [, joined] = T.short['with all of them'], made = T.short.completed;
M.flow(box, {
  areas: ['before before .', 'asks search first', '. place place'], columns: '1fr 1.25fr 1.1fr', gap: '56px 100px', D: 4,
  boxes: { before: ['The first question', T.before], asks: ['Then the person writes', T.asks], search: ['The search receives', '…'], first: ['The first result', '…'], place: ['The section that the person needs', '…'] },
  steps: [
    { say: 'The person writes three words. The search receives them alone.', go: [['asks', 'search']], text: { search: T.short.alone[0] } },
    { say: `“And at midnight?” brings another topic. The right section is number ${alone}.`, go: [['search', 'first', { paint: 'lost' }]], lost: ['place'], text: { first: wrong, place: `“${T.right}”: number ${alone}` }, look: 'first' },
    { say: 'Now your code puts the first question in front of it.', go: [['before', 'search'], ['asks', 'search']], text: { search: T.short['with all of them'][0], first: '…' } },
    { say: `With the topic back, the right section is number ${joined}.`, go: [['search', 'first']], on: ['first'], text: { first: T.right, place: `“${T.right}”: number ${joined}` } },
    { say: 'Another way: a small model writes the question again. Here it changed it.', go: [['asks', 'search', { paint: 'lost', rail: false }], ['search', 'first', { paint: 'lost', rail: false }]], lost: ['first'], text: { search: made[0], first: made[2], place: `“${T.right}”: number ${made[1]}` }, look: 'search' },
  ], keys: [['name', 'The topic goes with the question'], ['lost', 'The topic was lost']] });
