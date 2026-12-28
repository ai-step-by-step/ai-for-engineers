// says: An example: twenty actions of an agent fall into four answers: it cannot, it can, it can and there is a way back, and a person says yes. Then the yes that a person cannot read move to a way back.
(({ flow, pour, gates, make, key, mix }, box) => {
// The 20 actions are an example
  pour(box, { bins: [['It cannot', 't2'], ['It can', 't'], ['It can, with a way back', 'name'], ['A person says yes', 'lost']], high: 440, rounds: [
    { name: '20 actions, as an example', say: 'Your agent makes a list of all that the other one can really do today.', counts: [0, 0, 0, 0] },
    { name: 'The first answer that fits', say: 'Each action gets one answer. What the job does not need, it cannot do.', counts: [7, 5, 2, 6] },
    { name: 'How many yes can a person read?', say: 'Too many yes for one day? Do not remove them. Look for a way back.', counts: [7, 5, 6, 2] }], keys: [['t2', 'Closed'], ['name', 'Somebody can undo it'], ['lost', 'It waits for a person']] });
})(MOVES, document.getElementById('mv'));
