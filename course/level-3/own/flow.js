// The same agent in the four ways: what comes with it, and what you bring. The parts are the ones that the four texts below name
(() => {
  const WAYS = [['You use a ready-made one', 'It has the loop, the tools, and permissions. A person is in front of it.', ['The loop', 'Tools', 'Permissions'], ['A person in front of it']],
    ['Your program uses a ready-made one', 'The same loop, inside your program. The rest of the program is yours.', ['The loop'], ['The screens', 'The hours', 'The place where it runs']],
    ['Another company runs it', 'They keep the work, and usually the computer. You send tasks and rules.', ['The loop', 'The saved work', 'Usually, the computer'], ['Tasks', 'Rules']],
    ['You build it', 'A library can help. Each step is yours, and also each error.', ['A library, if you want'], ['Each step', 'Each error']]], EACH = 5, box = document.querySelector('#yf');
  const slots = [['a', 2], ['b', 3]].flatMap(([s, k]) => [0, 1, 2].map(i => [`.${s}${i + 1}`, WAYS.map(w => w[k][i] ?? ''), s, i]));
  FLOW(box, () => ({ phases: WAYS.map((w, i) => [i * EACH, w[1]]), end: WAYS.length * EACH,
    trips: slots.flatMap(([el, list, s, i]) => list.flatMap((x, k) => x ? [{ a: k * EACH + .5 + i * .35, b: k * EACH + 1.8 + i * .35, off: k === 3 ? 1e9 : (k + 1) * EACH - .15, from: [el, s === 'a' ? 'r' : 'l'], to: ['.ow-me', innerWidth <= 760 ? 'b' : s === 'a' ? 'l' : 'r', innerWidth <= 760 ? (s === 'a' ? -8 : 8) : 0, innerWidth <= 760 ? 0 : (i - 1) * 22], paint: s === 'a' ? 't2' : 'name', keep: true, rail: false }] : [])),
    on: slots.flatMap(([el, list]) => [[el, 'fl-hide', 0, .15], ...list.flatMap((x, k) => x ? (k === 3 ? [] : [[el, 'fl-hide', (k + 1) * EACH - .2, (k + 1) * EACH + .15]]) : [[el, 'fl-hide', k * EACH, k === 3 ? 1e9 : (k + 1) * EACH + .1]])]),
    words: [['#ow-name', WAYS.map((w, i) => [i * EACH, w[0]])], ...slots.map(([el, list]) => [el, list.map((x, k) => [k * EACH, x || '\u00a0'])])] }), { rest: 1.5 });
})();
