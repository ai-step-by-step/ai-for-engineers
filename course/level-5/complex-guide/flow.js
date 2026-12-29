// says: As an example, a move of customers to a new table. Three sentences must be true at the end. Two have a proof, and one says that it has none. There is also a question for you.
(({ flow, pour, gates, make, key, mix }, box) => {
// The job is an example of the guide: to move the customers to a new table
  flow(box, { boxes: { s1: ['True at the end', 'The 4,212 customers are in the new table'], p1: ['Proof', '…'], s2: ['True at the end', 'Each one is there once'], p2: ['Proof', '…'], s3: ['True at the end', 'It can stop and start again'], p3: ['Proof', '…'], s4: ['A question for you', '38 have the same email. Are they one person?'], p4: ['Your answer', '…'] },
    areas: ['s1 s2 s3 s4', 'p1 p2 p3 p4'], phone: ['s1 p1', 's2 p2', 's3 p3', 's4 p4'], columns: 'repeat(4,1fr)', gap: '130px 24px', steps: [
      { say: 'An example: 4,212 customers go to a new table. It is tomorrow, and it went well. How do you know it?', on: ['s1', 's2', 's3'], look: 's1' },
      { say: 'What only you can know goes to you, before the work.', go: [['s4', 'p4']], on: ['s4'], text: { p4: 'You say it' } },
      { say: 'Then it works, and it brings a proof that you can open or repeat.', go: [['s1', 'p1'], ['s2', 'p2']], text: { p1: 'Each customer number, compared in the two tables', p2: 'A count of each number: always 1' } },
      { say: 'What nobody proved says it, and does not look finished.', go: [['s3', 'p3', { paint: 'lost' }]], text: { p3: 'Not proved' }, lost: ['p3'] }], keys: [['name', 'It has a proof'], ['lost', 'It does not']] });
})(MOVES, document.getElementById('mv'));
