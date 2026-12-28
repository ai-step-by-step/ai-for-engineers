// says: A customer asks to return a mug. The model writes the name of a tool. Code checks the order, a person approves 18 euros, code makes the refund, and its result goes back to the model, which writes the answer.
M.flow(box, {
  areas: ['ask agent answer', '. code .', 'person . record'], phone: ['ask agent', 'answer agent', 'person code', 'record code'], tall: true, columns: '1fr 1.45fr 1fr', gap: '70px 90px', cube: 'agent', D: 3.8,
  boxes: { ask: ['The customer', 'I want to return the blue mug'], agent: ['The model', 'It reads'], answer: ['The customer reads', '…'], code: ['Your code', 'It waits'], person: ['A person', '…'], record: ['What was really done', 'Nothing'] },
  steps: [
    { say: 'The model reads the message, the orders of this customer, and a list of four tools.', go: [['ask', 'agent']] },
    { say: 'It writes the name of a tool. Nothing has happened yet: this is only text.', go: [['agent', 'code']], text: { agent: 'refund_order("A1001")', code: 'Is it hers? Is it in time? Yes' } },
    { say: 'Money moves, so your code asks a person, with the facts of the order.', go: [['code', 'person']], on: ['person'], text: { person: 'Refund 18 euros for the blue mug? Yes' } },
    { say: 'Your code makes the refund. The model did not.', go: [['person', 'code'], ['code', 'record']], on: ['record'], text: { code: 'Refunded 18 euros', record: 'Refund of 18 euros for A1001' } },
    { say: 'The result goes back to the model. It asks for no more tools, and it writes the answer.', go: [['code', 'agent'], ['agent', 'answer']], text: { agent: 'No more tools', answer: 'We refunded 18 euros for your mug' }, on: ['answer'] },
  ] });
