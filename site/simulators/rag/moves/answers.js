// data: answering
// says: The same 26 questions with three prompts. With an open prompt, 15 answers are right and 11 wrong. With a way out, “not found”, and three solved examples, 12 are right and 2 wrong. When it must copy the sentence first, 4 are right and 1 wrong.
const round = (way, name, say) => { const c = DATA.all[way].present; return { name, say, counts: [c.right, c.wrong, c.no, c.stopped] }; };
M.pour(box, { bins: [['Right', 'name'], ['Wrong', 'lost'], ['“I did not find it”', 't2'], ['Stopped by code', 't']], rounds: [
  round('free', 'Answer with these documents', '26 questions that have an answer. With an open prompt, 11 answers are wrong.'),
  round('exit', 'Only with them, or say “I did not find it”', 'With a way out and three solved examples, most of the wrong ones go. Four right ones go too, and one is won.'),
  round('quote', 'Copy the sentence first', 'Stricter again: only one is wrong, and only four are right.')] });
