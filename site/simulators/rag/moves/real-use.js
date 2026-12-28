// data: using
// says: 26 questions before and after a repair. One wrong answer becomes right. Four right ones stop being right. Eight wrong ones become “not found” or are stopped by code. The other thirteen do not move.
const c = DATA.change, L = (n, a, b, paint, when) => Array.from({ length: n }, () => [a, b, paint, when]), broken = c.broken.length, repaired = c.repaired.length, quiet = c['wrong before, and now it says no'].length;
M.cross(box, { left: 'Before the repair', right: 'After it', most: 3, high: 460, marks: [[1, 'Right'], [2, 'Not found, or stopped'], [3, 'Wrong']],
  rows: [...L(c.right[0] - broken, 1, 1, 't2', .5), ...L(repaired, 3, 1, 'name', 2.6), ...L(c.wrong[0] - repaired - quiet, 3, 3, 't2', .5), ...L(broken, 1, 2, 'lost', 5.4), ...L(quiet, 3, 2, 't', 8.4)],
  says: [[0, 'The same 26 questions, before and after one repair of the prompt: a way out, and three solved examples.'], [2.8, 'The change repaired the question that somebody reported.'], [5.6, 'It broke four that were right.'], [8.6, 'And eight wrong answers stopped. Nobody had reported them.']], keys: [['name', 'Repaired'], ['lost', 'Broken'], ['t', 'It was wrong, and now it does not answer']] });
