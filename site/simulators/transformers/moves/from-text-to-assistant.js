// data: assistant
// says: The same question goes to two models. The one that only learned to continue a text repeats a sentence. The one that also learned from good answers asks for what is missing. Both write token by token.
const a = DATA.asks[0], cut = s => s.split('. ')[0].replace(/[.?]?$/, x => x || '.'), w = DATA.asks[2];
M.flow(box, {
  areas: ['. base said', 'ask . .', 'good tuned answer'], columns: '1fr 1fr 1.3fr', gap: '40px 110px', D: 4,
  boxes: { ask: ['You write', a.ask], base: ['It learned to continue text', 'The base model'], said: ['It writes', '…'], good: ['Then, more training', 'Questions with good answers'], tuned: ['It learned to answer', 'The assistant'], answer: ['It writes', '…'] },
  steps: [
    { say: 'A base model learned one thing: which word comes next in a text.', go: [['ask', 'base']], on: ['base'] },
    { say: 'So it continues. A customer could write this sentence after yours, and it repeats it.', go: [['base', 'said', { paint: 'lost' }]], text: { said: cut(a.base) } },
    { say: 'With thousands of good answers, the same model learns their form.', go: [['good', 'tuned']], on: ['tuned'] },
    { say: 'Now it answers you, and asks for what is missing.', go: [['ask', 'tuned'], ['tuned', 'answer']], on: ['answer'], text: { answer: cut(a.instruct) } },
    { say: 'The facts are not better. Ask both what nobody knows: one invents a winner, and the other refuses with a false reason.', go: [['ask', 'base'], ['base', 'said', { paint: 'lost', rail: false }]], text: { ask: w.ask, said: w.base.split(', who')[0] + '…', answer: cut(w.instruct) }, look: 'answer' },
  ], keys: [['name', 'What the assistant learned to do'], ['lost', 'It only continues']] });
