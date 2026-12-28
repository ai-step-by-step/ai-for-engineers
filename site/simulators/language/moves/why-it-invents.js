// data: invent
// says: Ten questions about ten products. Without any text, the small model invents ten answers. With the text of another product and permission to say “I do not know”, it says it seven times, and three answers are bad. With the right text, ten are right.
const round = (given, rules, name, say) => { const c = DATA.instruct.find(r => r.given === given && r.rules === rules).count; return { name, say, counts: [c.right, c['does not know'], c.invents] }; };
M.pour(box, { high: 420, bins: [['Right', 'name'], ['“I do not know”', 't2'], ['False, or about another product', 'lost']], rounds: [
  round('nothing', 'plain', 'It receives only the question', 'Ten questions about a warranty that it never read. It answers the ten, and the ten are false.'),
  round('nothing', 'may say no', 'The same, and it may say “I do not know”', 'Permission to say no changes nothing in this small model. A larger one said “I do not know” the ten times.'),
  round('another product', 'may say no', 'The text of another product, and permission', 'With a text about another product, it says no seven times. Three answers are still bad.'),
  round('its text', 'plain', 'The text of the product', 'With the right text in front of it, the ten are right.')] });
