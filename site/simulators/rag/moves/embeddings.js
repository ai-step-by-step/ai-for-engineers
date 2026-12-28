// data: models
// says: 26 questions fall into three groups: the right section is first, it is in the first three, or it is lower. In English the model for English has 26 of 26 in the first three. In Spanish it has 15, and the model for several languages has 23.
const round = (model, lang, name, say) => { const [a, b] = DATA.all[model][lang]; return { name, say, counts: [a, b - a, 26 - b] }; };
M.pour(box, { bins: [['The right section is first', 'name'], ['It is second or third', 't'], ['Lower: the model does not read it', 'lost']], rounds: [
  round('bge-small-en', 'english', 'BGE, a model for English. Questions in English', '26 questions in English. The right section is always in the first three.'),
  round('bge-small-en', 'spanish', 'The same model. The same questions in Spanish', 'The same questions in Spanish. In 11 of them, the right section goes out, and there is no error.'),
  round('mpnet-en', 'spanish', 'MPNet, also for English, with double the numbers. In Spanish', 'A larger vector from English does not repair it.'),
  round('e5-small-multilingual', 'spanish', 'E5, a model for several languages. In Spanish', 'A model that learned several languages brings most of them back.')] });
