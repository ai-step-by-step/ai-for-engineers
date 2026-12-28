// says: An agent proposes a refund and the process ends. The next day a person says yes. The service does not answer, so nobody knows if it was done. The program asks again with the same key. This bank accepts keys, so the action is done once.
M.flow(box, {
  areas: ['agent person service desk', 'waiting approved sent done'], phone: ['agent agent', 'waiting person', 'approved service', 'sent desk', 'done done'], columns: '1.35fr 1fr 1fr 1fr', gap: '110px 60px', cube: 'agent', D: 4,
  boxes: { agent: ['Monday', 'Refund 89 euros?'], person: ['A person', 'At home'], service: ['The bank', 'It waits'], desk: ['A list for a person', 'Empty'], waiting: ['State 1', 'Waiting'], approved: ['State 2', 'Approved'], sent: ['State 3', 'Sent'], done: ['State 4', 'Done'] },
  steps: [
    { say: 'The agent proposes. The code saves it, and the program ends. Nobody waits in front of a screen.', go: [['agent', 'waiting']], on: ['waiting'] },
    { say: 'The next day, a person sees the saved action and says yes.', go: [['person', 'approved'], ['waiting', 'approved']], on: ['approved'], text: { person: 'Yes, on Tuesday' } },
    { say: 'The program writes “sent” before it calls. The bank does not answer: was it done or not?', go: [['approved', 'sent'], ['sent', 'service', { paint: 'lost' }]], on: ['sent'], text: { service: 'No answer' }, lost: ['service'] },
    { say: 'It asks again with the same key, the name of this refund. This bank accepts keys: it was already done, and it does not pay twice.', go: [['sent', 'service', { paint: 'name', rail: false }], ['service', 'sent', { rail: false }], ['sent', 'done']], on: ['done'], text: { service: 'Already done, once' } },
    { say: 'If it does not answer after three tries, the program stops asking, and a person looks.', go: [['sent', 'desk', { paint: 'lost' }]], on: ['desk'], lost: ['service'], text: { service: 'Three times, no answer', desk: 'Unknown: find out', done: 'Not this time' } },
  ], keys: [['name', 'The action, with its key'], ['lost', 'Nobody knows what happened']] });
