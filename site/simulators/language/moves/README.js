// data: choice
// says: A text goes around. It is cut into tokens, each token becomes a number, the model gives a score to every possible next token, one is chosen, and it goes back to the end of the text. Then it starts again.
const first = DATA.dials.find(d => d.temperature === 1 && d.top_p === 1).first, pc = p => `${(100 * p).toFixed(1)}%`;
M.flow(box, {
  areas: ['text cut numbers', 'next . model'], columns: '1.25fr 1fr 1fr', gap: '90px 100px', D: 3.4,
  boxes: { text: ['The text', DATA.start], cut: ['1. Cut', 'Words, for now'], numbers: ['2. Number', '…'], model: ['3. Score', 'Every token of its vocabulary'], next: ['4. Choose one', '…'] },
  steps: [
    { say: 'The text is cut into tokens. A frequent word, with the space before it, is one.', go: [['text', 'cut']], on: ['cut'], text: { cut: '“ box” is one token. “strawberry” is three: st, raw, berry' } },
    { say: 'Each token is a number. From here, the model does not see letters.', go: [['cut', 'numbers']], on: ['numbers'], text: { numbers: 'Only numbers' } },
    { say: 'The model gives a score to each token that can come next.', go: [['numbers', 'model']], on: ['model'], text: { model: first.slice(0, 3).map(([w, p]) => `${w} ${pc(p)}`).join(', ') } },
    { say: 'One is chosen. The most probable one is not always the true one.', go: [['model', 'next']], on: ['next'], text: { next: 'small' } },
    { say: 'It goes to the end of the text, and everything starts again.', go: [['next', 'text']], on: ['text'], text: { text: `${DATA.start} small` } },
  ] });
