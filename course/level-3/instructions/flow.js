// What loads in each task: the file always, the names of the skills always, and the steps of a skill only when its label fits
(() => {
  const names = a => ['.i4', '.i5', '.i6'].map((s, i) => ({ a: a + i * .25, b: a + 1.1 + i * .25, off: a + 3.4, from: [s, 't'], to: ['.i2', 'b', (i - .5) * 34, 0], size: .6, paint: 't2', keep: true, width: 2, rail: false })), file = (a, off) => ({ a, b: a + 1.2, off, from: ['.i3', 't'], to: ['.i2', 'b', -60, 0], keep: true });
  FLOW('#sf', () => ({ phases: [[0, 'A small task. The file loads, as always.', '.i1'], [2.4, 'Of the skills, the agent sees only a name and a description.', '.i4'], [6.4, 'Another task. The file loads again.', '.i1'], [9, 'Now one description fits, and only that skill opens.', '.i4']], end: 13,
    trips: [file(.6, 6.2), ...names(2.6), file(6.9, 99), ...names(8.4), { a: 10.2, b: 11.6, from: ['.i4', 't'], to: ['.i2', 'b', -17, 0], keep: true, width: 10, size: 1.4, rail: false }],
    on: [['.i1', 'now-on', 0, .8], ['.i1', 'now-on', 6.4, 7.1], ['.i3', 'now-on', .4, 1.9], ['.i3', 'now-on', 6.7, 8.2], ['.i4', 'now-on', 9.8], ['.i5', 'fl-dim', 10], ['.i6', 'fl-dim', 10], ['#in-reads li:nth-child(1)', 'in', 1.8, 6.4], ['#in-reads li:nth-child(1)', 'in', 8.1], ['#in-reads li:nth-child(2)', 'in', 4.1, 6.4], ['#in-reads li:nth-child(2)', 'in', 9.8], ['#in-reads li:nth-child(3)', 'in', 11.6]],
    words: [['#in-task', [[0, 'Change the color of a button'], [6.4, 'Prepare the computer of a new person']]]] }), { rest: 4 });
})();
