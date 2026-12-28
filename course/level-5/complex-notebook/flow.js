// says: A program will send 29 charges, and its tests pass. A check that looks at nothing accepts them all. You write what must be true, and then you count again.
(({ flow, pour, gates, make, key, mix }, box) => {
pour(box, { bins: [['Nobody has looked', 't2'], ['Right, says the check', 'name'], ['Wrong, says the check', 'lost']], high: 460, rounds: [
    { name: 'The tests pass', say: 'An agent wrote a program that sends 29 charges to the bank.', counts: [29, 0, 0] },
    { name: 'A check that looks at nothing', say: 'A check that looks at nothing accepts the 29. It passes too.', counts: [0, 29, 0] },
    { name: 'Your check, that is not written yet', say: 'So the 29 come back. You write what must be true, and then you count again.', counts: [29, 0, 0] }] });
})(MOVES, document.getElementById('mv'));
