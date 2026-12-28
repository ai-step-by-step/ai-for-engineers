// says: An agent with six parts around it. The notebook turns them off one at a time, and each time you look at what gets through.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { agent: ['', 'The agent'], perm: ['Permission', 'On'], time: ['Time limit', 'On'], step: ['Step limit', 'On'], saved: ['Saved work', 'On'], cut: ['It says what it left out', 'On'], end: ['A check of the result', 'On'] }, cube: 'agent',
    areas: ['perm time step', 'agent agent agent', 'saved cut end'], phone: ['agent perm', 'agent time', 'agent step', 'agent saved', 'agent cut', 'agent end'], tall: true, columns: 'repeat(3,1fr)', gap: '64px 46px', steps: [
      { say: 'Six parts are around the agent. The model asks, and they decide what happens.', go: [['agent', 'perm'], ['agent', 'time'], ['agent', 'step'], ['agent', 'saved'], ['agent', 'cut'], ['agent', 'end']] },
      { say: 'Turn off one, such as the permission. What will the team find in the morning?', go: [['agent', 'perm', { paint: 'lost' }]], lost: ['perm'], text: { perm: 'Off' } },
      { say: 'Turn it on, and turn off another. The computer stops in the middle of the work.', go: [['agent', 'perm'], ['agent', 'saved', { paint: 'lost' }]], lost: ['saved'], text: { saved: 'Off', perm: 'On' } },
      { say: 'And without a check of the result? You decide first, and then you look.', go: [['agent', 'saved'], ['agent', 'end', { paint: 'lost' }]], lost: ['end'], text: { end: 'Off', saved: 'On' } }] });
})(MOVES, document.getElementById('mv'));
