// data: choice
// says: The next token after “The customer opened the box and found a”, as shares of 100. With temperature 0, small has them all. With 0.5, small has 18. With 1, it has 3, and most of them are of other tokens. Top-p cuts the least probable ones.
const names = ['small', 'box', 'large', 'package'], round = (temperature, top_p, name, say) => { const d = DATA.dials.find(x => x.temperature === temperature && (x.top_p === top_p || !temperature)), counts = names.map(n => Math.round(100 * (d.first.find(f => f[0] === n)?.[1] ?? 0))); return { name, say, counts: [...counts, 100 - M.sum(counts)] }; };
M.pour(box, { high: 480, bins: [...names.map((n, i) => [n, i ? 't' : 'name']), ['all the others', 't2']], rounds: [
  round(0, 1, 'Temperature 0', '“The customer opened the box and found a…” Each sphere is one of each 100. With temperature 0, all are for the same word.'),
  round(.5, 1, 'Temperature 0.5', 'With 0.5, the four favorites share a half, and thousands of others share the rest.'),
  round(1, 1, 'Temperature 1', 'With 1, the favorite has about 3 of each 100. The model knows no less than before.'),
  round(.5, .5, 'Temperature 0.5, and top-p 0.5', 'Top-p removes the least probable ones. With 0.5, only four words are possible.')], keys: [['name', 'The most probable token']] });
