// says: The same words in three types of transformer. In an LLM, “not” looks only at the words before it, and the next word comes out. In an embedding model it looks at both sides, and one list of numbers comes out for all the text. A reranker reads a question and a text together, and one score comes out.
const T = ['my', 'lamp', 'does', 'not', 'turn', 'on'], n = T.length;
M.arcs(box, { tokens: T, D: 5.4, scenes: [
  { say: 'To write: “not” looks only at the words before it. It cannot see “turn on”.', name: 'An LLM', from: 3, looks: [.25, .25, .25, 0, 0, 0], dim: [4, 5], out: 'The next word' },
  { say: 'To search: “not” looks at both sides, and one list of numbers comes out for all the text.', name: 'An embedding model', from: 3, looks: [.25, .25, .25, 0, .25, .25], out: 'One list of numbers for the text' },
  { say: 'To put in order: a question, “my lamp”, and a text are read together. The pair gets one score.', name: 'A reranker', all: T.map((_, j) => T.map((_, i) => j < 2 && i > 1 ? .22 : 0)), on: [0, 1], out: 'One score for the pair' }] });
