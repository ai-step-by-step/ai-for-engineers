// data: ways
// says: Forty messages that must go to the right team. An LLM with the rules is right in 18. A model of embeddings with 100 examples, in 35. The small LLM adapted with the same 100 examples, in 36, 33, and 35 when it is trained three times: no better. A model trained from zero with them, in 14 the first time.
const at = start => DATA.ways.find(w => w.name.startsWith(start)), round = (start, name, say) => ({ name, say, counts: [at(start).right, DATA.of - at(start).right] });
M.pour(box, { high: 460, bins: [['The right team', 'name'], ['Another team', 'lost']], rounds: [
  round('The same LLM, with the rules', 'Use: a small LLM, with the rules in the prompt', 'Forty messages for five teams. A small LLM reads the rules, and is right in less than half.'),
  round('Embeddings', 'Use another type: embeddings, and 100 examples', 'Another type of model finds the team whose examples are closest. It needs no training.'),
  round('The small LLM, adapted', 'Adapt: the same small LLM, with 100 examples', 'The small LLM, adapted with those 100 examples. Trained three times, it gives 36, 33, and 35: no better.'),
  round('From zero', 'Train from zero, with the same 100', 'A new model with only 100 examples. It has not learned the language yet.')] });
