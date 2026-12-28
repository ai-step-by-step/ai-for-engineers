// says: Five questions for the day when an agent fails: what happened, will it happen again, what do we put back, whom do we call, and how many can it take.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { q1: ['A record of each run', 'What happened?'], q2: ['Cases with their right ending', 'Will it happen again?'], q3: ['Versions', 'What do we put back?'], q4: ['A list, and you call', 'Whom do we call?'], q5: ['A count for each finished job', 'How many can it take?'] },
    areas: ['q1 . . . .', '. q2 . . .', '. . q3 . .', '. . . q4 .', '. . . . q5'], columns: 'repeat(5,1fr)', gap: '30px 14px', steps: [
      { say: 'It starts with one real run. Can you say what it read, and what it did?', on: ['q1'], look: 'q1' },
      { say: 'The failure of today is the first case. It is written before the repair.', go: [['q1', 'q2', { out: 'r', in: 't' }]], on: ['q2'] },
      { say: 'Everything that changes an answer has one version. So you can go back to a set that worked.', go: [['q2', 'q3', { out: 'r', in: 't' }]], on: ['q3'] },
      { say: 'It prepares the list of who heard something wrong. A person decides what to say.', go: [['q3', 'q4', { out: 'r', in: 't' }]], on: ['q4'] },
      { say: 'Most agents do not need the five on the first day. Which one would hurt most tonight?', go: [['q4', 'q5', { out: 'r', in: 't' }]], on: ['q5'] }] });
})(MOVES, document.getElementById('mv'));
