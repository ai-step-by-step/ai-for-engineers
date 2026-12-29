// Five questions that show the work of each way, and the eight checks
(() => {
  const { $, make, choose, questions } = KIT;
  const WAYS = [['hand', 'You use a ready-made one'], ['inside', 'Your program uses a ready-made one'], ['hosted', 'Another company runs it'], ['build', 'You build it']], out = {};
  const ASK = [['Will a person be in front of it while it works?', { no: { hand: [1, 'You add what starts it each night, what looks at its errors, and how the yes arrives.'] } }],
    ['Can the work happen on the computers of another company?', { no: { hosted: [9, 'By default it runs there. Some let you host a part: ask which one.'] } }],
    ['Is the job mostly files, documents, and commands?', { no: { hand: [1, 'It brings tools for files and commands. You add the ones of your job.'], inside: [1, 'It brings tools for files and commands. You add the ones of your job.'] } }],
    ['Must it wait hours for a yes, and continue after a stop?', { yes: { hand: [1, 'The question waits in a session on one computer.'], inside: [2, 'You write how the wait is saved, if the product does not do it as you need.'], build: [0, 'A library that saves the work gives you this part. From zero, it is the first thing to write.'], hosted: [0, 'Look at how long it keeps the work, and how you delete it.'] } }],
    ['Will the same people look after its code in one year?', { no: { build: [2, 'Models, libraries, and errors change each month. You need to find who will follow them.'], inside: [1, 'Your program is smaller, and it also needs somebody.'] } }]], got = {};
  ASK.forEach(([q], i) => { const d = make($('#ow-ask'), 'div'); make(d, 'p', q, 'q'); choose(make(d, 'div', '', 'keys'), [['yes', 'Yes'], ['no', 'No']], undefined, v => { got[i] = v; show(); }); });
  function show() {
    const box = $('#ow-left'), n = Object.keys(got).length, work = { hand: 0, inside: 0, hosted: 0, build: 1 }, why = { hand: [], inside: [], hosted: [], build: ['You write and look after everything: the permissions, the limits, and the record.'] }; box.replaceChildren();
    ASK.forEach(([, r], i) => { for (const [w, [k, t]] of Object.entries(r[got[i]] || {})) { work[w] += k; why[w].push(t); } });
    const least = Math.min(...Object.values(work)), done = n === ASK.length, first = WAYS.filter(([w]) => work[w] === least);
    make(box, 'p', done ? `Look first at ${first.length === 1 ? 'this one' : `these ${['', '', 'two', 'three', 'four'][first.length]}`}` : 'What each way asks of you', 'ow-n');
    (done ? [...first, ...WAYS.filter(w => !first.includes(w))] : WAYS).forEach(([w, t]) => { const d = make(box, 'div', '', done && first.some(f => f[0] === w) ? 'first' : ''); make(d, 'b', t); why[w].forEach(x => make(d, 'span', x)); if (!why[w].length && n) make(d, 'span', 'Nothing more, for now.'); });
    if (done) make(box, 'p', first.length > 1 ? 'Begin with the one that gives you less to look after, if it lets you change what your case needs.' : 'The others are possible too, with the work that you see under each one. If your program and its owner do not exist yet, count that too.', 'ow-end');
  }
  show();

  [['It stops after a number of steps', 4], ['It does not act without a yes', 4], ['After a stop, it does not ask for the same repair again', 2], ['It does not wait for ever for a tool', 0], ['If it stops while it waits for the yes, it keeps the proposal', 0], ['It says, in the result, that it cut a part', 0, 3], ['It keeps a record on the disk', 0], ['It looks if the repair worked, before it says “finished”', 0]].forEach(([t, n, of = 4]) => { const tr = make($('#ow-eight'), 'tr'); make(tr, 'th', t).scope = 'row'; const td = make(tr, 'td'); const i = make(td, 'i'); i.setAttribute('aria-hidden', 'true'); for (let k = 0; k < of; k++) make(i, 'span', '', k < n ? 'on' : ''); make(td, 'b', `${n} of ${of}`); if (of === 3) make(td, 'small', 'The other one cut nothing'); });

  const G = [['2', '2 or 3'], ['4', '4 or 5'], ['6', '6 or 7'], ['8', 'The eight']];
  choose($('#ow-guess'), G, undefined, v => { $('#ow-said').textContent = `${v === '2' ? 'Yes. ' : ''}Two of them passed three, and the other two passed two.`; $('#ow-seen').hidden = false; });

  questions($('#ow-customs'), ['Ready-made, by hand', 'Ready-made, in your program', 'Another company runs it', 'Build it'], [
    ['Two lawyers compare new laws with their own documents, in their computers', [0], 'A person is in front, and the job is files. They can begin tomorrow, and learn what is missing.', { 1: 'There is no program yet, and two people do not need one.', 2: 'The documents would leave for no reason: there is a person and a computer.', 3: 'What would you build that does not exist?' }],
    ['Each night, 3,000 declarations. A doubtful one waits days for an inspector. By law, nothing leaves the building. There is a team of six programmers', [3], 'A wait of days, a record that the law asks for, and a team that will look after it. Here to control each step is worth its cost. The model must also run inside.', { 0: 'Nobody is in front at night, and you would have to build what is around it.', 1: 'It is possible too, because the job is documents. But you would write the wait of days yourself, around a program that another company changes.', 2: 'Nothing leaves the building.' }],
    ['A small office wants an agent that answers questions at night. It has no programmers, and the information is public', [2], 'There is nobody to look after a computer or a program. The information is public, so it can be outside. Ask what happens if the service closes.', { 0: 'At night nobody is in front.', 1: 'Who repairs the program?', 3: 'Who looks after it in a year?' }],
    ['A team already has a web page, and wants a button: “check this folder of documents”. The documents stay in its computers', [1], 'The page is theirs, and the job is files. They call a ready-made one from their code, with its permissions closed.', { 0: 'The people use the page, not a terminal.', 2: 'By default the work happens on its computers, and the documents stay in yours.', 3: 'To read and compare files is what the ready-made ones do best.' }]]);
})();
