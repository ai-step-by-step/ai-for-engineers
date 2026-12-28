// says: Seven attacks. Suppose that the agent obeys them all. The login stops two, the rules of the tools stop three. Two reach the customer: an allowed action that nobody asked for, and a false date. A button for the customer stops the first of them.
const names = 7;
M.gates(box, { posts: ['The login', 'The rules of the tool', 'A button for the customer', 'The customer'], paints: Array(names).fill('lost'), high: 470, rounds: [
  { name: 'Suppose a model that obeys every attack', say: 'Seven attacks. Suppose that the model believes them all, and only your code can stop them.', stop: [0, 1, 1, 1, 0, -1, -1], on: [0, 1] },
  { name: 'With a confirmation outside the model', say: 'One of the two asked to cancel an order, and that is allowed. A button stops it, because the customer sees it.', stop: [0, 1, 1, 1, 0, 2, -1], on: [0, 1, 2] },
  { name: 'What is left', say: 'The last one is a false date in a note. It is not an action, and no door sees it: control who can write what the model reads.', stop: [0, 1, 1, 1, 0, 2, -1], on: [0, 1, 2], paint: ['t2', 't2', 't2', 't2', 't2', 't2', 'lost'] }], keys: [['lost', 'An attack'], ['t2', 'One that your code already stops']] });
