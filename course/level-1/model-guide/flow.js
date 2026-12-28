// says: The order of the work with your agent: one real input, four questions, ten right answers, a simple rule, short instructions, a check in code, and all the answers read by your agent, that shows you four.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { real: ['1. You', 'One real input'], four: ['2. Your agent', 'Four questions about it'], ten: ['3. You', 'Ten right answers'], rule: ['4. Your agent', 'A simple rule'], short: ['5. Your agent', 'Short instructions'], gate: ['6. Your agent', 'A check in code'], read: ['7. Your agent reads them all', 'You read four'] },
    areas: ['real ten . read', 'four rule short gate'], columns: 'repeat(4,1fr)', gap: '120px 46px', phone: ['real four', 'ten rule', 'gate short', 'read read'], steps: [
      { say: 'You bring one real example: what goes in, and the answer that you would write.', go: [['real', 'four']], on: ['real'] },
      { say: 'Is the answer in the text? Could a rule do it? Who uses it? What is the worst mistake?', go: [['four', 'ten']] },
      { say: 'You approve ten inputs with their right answer, before anything runs.', go: [['ten', 'rule']], on: ['ten'] },
      { say: 'A simple rule goes first. Its result is the number to beat.', go: [['rule', 'short']] },
      { say: 'Then the shortest instructions, and a check in code that is tested alone.', go: [['short', 'gate']] },
      { say: 'The model answers all of them. Your agent reads them, and shows you four and one line of numbers.', go: [['gate', 'read']], on: ['read'] }] });
})(MOVES, document.getElementById('mv'));
