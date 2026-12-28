// data: heads
// says: The last word, “to”, looks back at the words before it. In one of the parts that do this, it looks most at “Mary”, 58%. After twelve layers, the model gives “Mary” 45% as the next word. If that look explains the answer is a question of this page.
const T = DATA.tokens.map(x => x.trim()), h = DATA.heads[0], end = T.length - 1, back = h.looks.map((w, i) => i === end ? 0 : w), even = T.map((_, i) => i === end ? 0 : .06);
M.arcs(box, { tokens: T, D: 4.4, scenes: [
  { say: 'A model reads this sentence. Each word looks back at all the words before it.', all: T.map((_, j) => T.map((_, i) => i < j ? .05 : 0)), name: 'Which word comes next?' },
  { say: 'Follow the last one, “to”. Alone, it does not know who receives the drink.', from: end, looks: even, name: 'The last word looks back' },
  { say: `This is a real look of one layer: most of it goes to “Mary”, ${Math.round(100 * h.looks[1])}%.`, from: end, looks: back, on: [1], name: `One of its many looks: layer ${h.layer}, head ${h.head}` },
  { say: `After twelve layers, “Mary” gets ${Math.round(100 * DATA.before)}% as the next word. Does that look explain it? You can test it on this page.`, from: end, looks: T.map(() => 0), on: [1], dim: T.map((_, i) => i).filter(i => i !== 1 && i !== end), name: `The next word: “Mary”, ${Math.round(100 * DATA.before)}%` }], keys: [['name', 'Where it looks most'], ['t2', 'The others']] });
