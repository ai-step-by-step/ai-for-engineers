// data: second
// says: 24 questions. On the left, the place of the right document in the search. On the right, its place after a small second model orders the first ten again. Seven right documents lose the first place, and one wins it.
const at = DATA.looks.indexOf(10), rows = DATA.rows.map(r => [r.semantic[0], r.semantic[at]]), down = rows.filter(([a, b]) => a === 1 && b > 1).length, up = rows.filter(([a, b]) => a > 1 && b === 1).length, n = x => ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'][x];
M.cross(box, { left: 'The search', right: 'After the second look', most: 16, high: 560, marks: [[1, 'First'], [3, 'Third'], [10, 'Tenth'], [16, '16th']],
  rows: [...rows.map(([a, b]) => a === 1 && b > 1 ? [a, b, 'lost', 3] : a > 1 && b === 1 ? [a, b, 'name', 6.4] : [a, b, 't2', .6])],
  says: [[0, 'Each sphere is the right document of a question. Most of them were first.'], [3, `The second model takes ${n(down)} of them out of the first place.`], [6.4, `It puts ${n(up)} in the first place. If you look only at that one, the second model seems better.`]], keys: [['lost', 'It lost the first place'], ['name', 'It won the first place'], ['t2', 'The others']] });
