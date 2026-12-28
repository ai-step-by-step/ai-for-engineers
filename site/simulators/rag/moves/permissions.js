// data: allowed
// says: Support asks something that only the payments team may read, among 24 sections. With the filter in the search, three permitted sections reach the model. With the filter after the search, the three found are private and nothing arrives. With only an instruction in the prompt, the three private ones reach the model.
const q = DATA.questions[0], may = q.order.map(s => DATA.sections[s].may[0]), paints = may.map(x => x ? 'name' : 'lost'); let k = 0;
const first = may.map(ok => !ok ? 0 : k++ < 3 ? -1 : 1), after = may.map((ok, i) => i > 2 ? 1 : ok ? -1 : 2), prompt = may.map((ok, i) => i > 2 ? 1 : -1);
M.gates(box, { posts: ['A filter first', 'The search: the three closest', 'A filter after', 'The model reads'], paints, high: 520, rounds: [
  { name: 'Support asks about a payment in dispute. The filter is in the search', say: 'The filter goes first. The private sections do not take part, and three permitted ones reach the model.', stop: first, on: [0, 1] },
  { name: 'The filter is after the search', say: 'The filter goes after. The three closest were private, so nothing is left.', stop: after, on: [1, 2] },
  { name: 'There is no filter: the prompt says “do not tell”', say: 'Only an instruction. The model reads three private sections, and we hope that it does not tell them.', stop: prompt, on: [1] }],
  keys: [['name', 'A section that support may read'], ['lost', 'A private one']] });
