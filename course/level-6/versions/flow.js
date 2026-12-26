// The same normal time goes through the three sets: the tool gives a number, and the instructions say what the number means
(() => {
  const box = document.querySelector('#pf'), EACH = 6, SETS = [['Monday', 'Monday', 'time: 0.4', 'Monday', '3 or more is slow', 'normal'], ['Thursday', 'Thursday', 'time: 400', 'Thursday', '3,000 or more is slow', 'normal'], ['Friday', 'Thursday', 'time: 400', 'Monday', '3 or more is slow', 'very slow']], SAY = ['On Monday, the tool and the instructions use the same unit.', 'On Thursday, both changed together.', 'On Friday, only the instructions went back. The same normal time looks very slow.'];
  FLOW(box, () => ({ phases: SAY.map((s, i) => [i * EACH, s]), end: 3 * EACH,
    trips: SETS.flatMap((s, i) => { const a = i * EACH, bad = i === 2, off = bad ? 1e9 : a + EACH - .1; return [{ a: a + .9, b: a + 2.2, off, from: '.v1', to: '.v2', keep: true, width: 7, size: 1.3 }, { a: a + 2.8, b: a + 4.1, off, from: '.v2', to: '.v3', keep: true, width: 7, size: 1.3, paint: bad ? 'lost' : 'name' }]; }),
    on: [...SETS.flatMap((s, i) => [['.v3', 'fl-hide', i * EACH, i * EACH + 4]]), ['.v3', 'fl-lost', 2 * EACH + 4], ['.v3', 'now-on', 4, EACH], ['.v3', 'now-on', EACH + 4, 2 * EACH]],
    words: ['#vs-day', '#vs-t1', '#vs-t2', '#vs-i1', '#vs-i2', '#vs-end'].map((e, k) => [e, SETS.map((s, i) => [i * EACH, k === 1 ? `The tool, of ${s[1]}` : k === 3 ? `The instructions, of ${s[3]}` : s[k]])]) }), { rest: 3 });
})();
