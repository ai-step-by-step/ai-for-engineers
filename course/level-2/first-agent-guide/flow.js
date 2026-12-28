// says: Five kinds of step, and what your agent proposes for each one: a rule, code, one call to a model, an agent, or a person who approves.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { s1: ['A step of the job', 'The answer is always the same'], a1: ['', 'A rule'], s2: ['A step of the job', 'It is a total or a comparison'], a2: ['', 'Code'], s3: ['A step of the job', 'It reads free text'], a3: ['', 'One call to a model'], s4: ['A step of the job', 'What it finds decides where it looks next, and it does not all fit in one call'], a4: ['', 'An agent'], s5: ['A step of the job', 'It costs money, or you cannot undo it'], a5: ['', 'A person approves'] }, cube: 'a4',
    areas: ['s1 a1', 's2 a2', 's3 a3', 's4 a4', 's5 a5'], phone: ['s1 a1', 's2 a2', 's3 a3', 's4 a4', 's5 a5'], columns: '1.3fr 1fr', gap: '14px 28%', steps: [
      { say: 'Your agent looks at each step of the job alone. Many need no model.', go: [['s1', 'a1'], ['s2', 'a2']] },
      { say: 'If you know before where the text is, or if all of it fits, one call is enough.', go: [['s3', 'a3']] },
      { say: 'Only this kind of step asks for an agent.', go: [['s4', 'a4']] },
      { say: 'And what you cannot undo goes to a person first.', go: [['s5', 'a5']], on: ['a5'] }] });
})(MOVES, document.getElementById('mv'));
