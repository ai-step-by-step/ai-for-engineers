// says: Three nights pass through a tool, a program, the prompt with its instructions, and a model, and the three end closed, with 14 orders waiting. You look for the step where each one failed.
(({ flow, pour, gates, make, key, mix }, box) => {
gates(box, { posts: ['The tool', 'Our program', 'The prompt', 'The model', 'Closed'], paints: ['name', 'name', 'name'], high: 380, after: (n, post, round) => post === 4 ? String(n || '') : round ? '?' : '', rounds: [
    { name: 'Three nights', say: 'Each line is a night. The payments failed, and came back alone. 14 orders stayed waiting.', stop: [-1, -1, -1] },
    { name: 'The same end', say: 'The agent should have called a person. In each night, which step received something right, and gave something wrong?', stop: [-1, -1, -1], paint: ['lost', 'lost', 'lost'] }], keys: [['name', 'What we saw that night'], ['lost', 'What we look for now']] });
})(MOVES, document.getElementById('mv'));
