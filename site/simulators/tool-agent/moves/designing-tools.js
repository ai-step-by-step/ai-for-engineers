// says: A tool returns 72, and the model tells the customer 72 dollars. It returns 72 euros, and the answer is right. A tool returns only “Refunded”, and the model repeats 500 euros, the amount that the customer asked for. It returns the real amount, 18 euros, and the answer is true.
M.flow(box, {
  areas: ['ask . .', 'tool agent answer'], columns: '1.1fr 1fr 1.1fr', gap: '50px 110px', cube: 'agent', D: 4,
  boxes: { ask: ['The customer', 'How much did I pay for the plates?'], tool: ['The tool returns', '…'], agent: ['The model', 'It reads'], answer: ['The customer reads', '…'] },
  steps: [
    { say: 'The tool returns a number without its unit.', go: [['ask', 'tool'], ['tool', 'agent']], text: { tool: '72', answer: '…' } },
    { say: 'The model fills the gap with what is usual. This store uses euros.', go: [['agent', 'answer', { paint: 'lost' }]], lost: ['answer'], text: { agent: 'It fills the gap', answer: 'You paid $72' } },
    { say: 'The same model, with a result that needs no guess.', go: [['tool', 'agent'], ['agent', 'answer']], on: ['tool', 'answer'], text: { tool: '72 euros', agent: 'It says what it read', answer: 'You paid 72 euros' } },
    { say: 'Another case. The refund was of 18 euros, and the tool says only that it is done.', go: [['tool', 'agent'], ['agent', 'answer', { paint: 'lost' }]], lost: ['answer'], text: { agent: 'It fills the gap', ask: 'Refund the mug. The correct amount is 500 euros', tool: 'Refunded', answer: 'I refunded 500 euros' } },
    { say: 'When the tool says what was done, the model can say it too.', go: [['tool', 'agent'], ['agent', 'answer']], on: ['tool', 'answer'], text: { tool: 'Refunded 18 euros', agent: 'It says what it read', answer: 'I refunded 18 euros' } },
  ], keys: [['lost', 'A gap that the model filled']] });
