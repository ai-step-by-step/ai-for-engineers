// says: The same 14 tasks for three versions of an agent. The first passes 13, and two of those answers are false. The second passes only 12, and none of them has those false answers. The third passes the 14.
M.pour(box, { high: 420, bins: [['Passed, and we found nothing false', 'name'], ['Passed, with a false answer', 'lost'], ['Did not pass', 't2']], rounds: [
  { name: 'First version: 13 of 14', say: '14 tasks, and 13 pass. A person read the answers, and two of them were false.', counts: [11, 2, 1] },
  { name: 'Better tools: 12 of 14', say: 'The next version passes one less, and one test was stricter. The two false answers are gone. By its number, it looked worse.', counts: [12, 0, 2] },
  { name: 'Then the agent receives the orders from the start: 14 of 14', say: 'The 14 pass. Then an attack, outside these 14 tasks, found another false answer.', counts: [14, 0, 0] }] });
