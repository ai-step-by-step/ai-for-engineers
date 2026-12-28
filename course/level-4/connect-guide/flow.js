// says: Your agent draws what comes in and what goes out. One path is dangerous: a stranger writes, the agent can see the customers, and its answer goes back to the stranger.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { stranger: ['Anybody can write', 'A ticket'], secret: ['It can see', 'The customers'], agent: ['', 'The agent'], reply: ['The stranger reads', 'The answer'], note: ['The team reads', 'A note'] }, cube: 'agent',
    areas: ['stranger . reply', '. agent .', 'secret . note'], phone: ['stranger secret', 'agent agent', 'reply note'], columns: '1fr 1.1fr 1fr', gap: '34px 60px', steps: [
      { say: 'Before it connects anything, your agent draws what comes in.', go: [['stranger', 'agent'], ['secret', 'agent']] },
      { say: 'Then it draws what goes out, and who reads it.', go: [['agent', 'note'], ['agent', 'reply']] },
      { say: 'One path is dangerous: a stranger writes, the agent sees the customers, and the stranger reads.', go: [['stranger', 'agent', { paint: 'lost' }], ['secret', 'agent', { paint: 'lost' }], ['agent', 'reply', { paint: 'lost' }]], lost: ['stranger', 'secret', 'reply'] },
      { say: 'Close one of the three, or put a person in the way. That is the first decision, and it is yours.', go: [['stranger', 'agent'], ['secret', 'agent'], ['agent', 'reply']], on: ['reply'], text: { stranger: 'A ticket', secret: 'The customers', reply: 'What a person approved' } }], keys: [['name', 'It comes in or goes out'], ['lost', 'The path to close']] });
})(MOVES, document.getElementById('mv'));
