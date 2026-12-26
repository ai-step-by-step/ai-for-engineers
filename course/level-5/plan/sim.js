// The board of times. The same rules are in sim.py.
(root => {
  const STEPS = [['tell', 'Tell the customers that you know it', 2], ['back', 'Put the old version back', 3], ['test', 'Try one payment', 1], ['list', 'Make the list of refused payments', 3], ['look', 'A person looks at the list, and says yes', 5], ['charge', 'Send the payments again', 4], ['compare', 'Compare with the account of the bank', 2], ['write', 'Write to each customer: “you have paid”', 2]];
  const NEEDS = { test: ['back'], list: ['back'], look: ['list'], charge: ['look', 'test'], compare: ['charge'], write: ['charge'] };
  const EACH_MINUTE = 2;   // cards refused while the wrong version is there
  function run(waits) {    // waits: { step: [the steps that must end before it] }
    const at = {}; for (const [id, , min] of STEPS) { const start = Math.max(0, ...(waits[id] || []).map(w => at[w][1])); at[id] = [start, start + min]; }
    const bad = {}, before = (a, b) => at[a][0] < at[b][1];
    const after = (a, b) => (waits[a] || []).some(w => w === b || after(w, b));   // a waits for b, also through another step
    for (const [a, list] of Object.entries(NEEDS)) for (const b of list) if (!bad[a] && !after(a, b)) bad[a] = 'by luck ' + b;
    if (before('test', 'back')) bad.test = 'broken';
    if (before('list', 'back')) bad.list = (at.back[1] - at.list[0]) * EACH_MINUTE;
    if (before('look', 'list')) bad.look = 'empty';
    if (before('charge', 'look')) bad.charge = 'no yes'; else if (before('charge', 'test')) bad.charge = 'not tested';
    if (before('write', 'charge')) bad.write = 'too early';
    if (before('compare', 'charge')) bad.compare = 'too early';
    return { at, bad, end: Math.max(...Object.values(at).map(x => x[1])), refused: at.back[1] * EACH_MINUTE };
  }
  root.PLAN = { STEPS, run };
})(typeof window === 'undefined' ? globalThis : window);
