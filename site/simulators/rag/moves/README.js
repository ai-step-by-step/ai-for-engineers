// says: A question goes to a search, the search looks in 49 documents, and three pieces go to the model, which writes the answer. A document that the search does not bring never reaches the model.
M.flow(box, {
  areas: ['ask search docs .', 'answer model pieces .'], columns: '1fr 1fr 1fr 1px', gap: '90px 110px',
  boxes: { ask: ['A person asks', 'What does AUTH-4012 mean?'], search: ['Your code', 'The search'], docs: ['Your documents', '49 short texts'], pieces: ['What the search found', 'Nothing yet'], model: ['The model reads', 'Only the question'], answer: ['The person reads', 'Nothing yet'] },
  steps: [
    { say: 'The question does not go to the model first. It goes to a search.', go: [['ask', 'search']], on: ['search'] },
    { say: 'The search looks in all the documents, and brings the three that look closest.', go: [['search', 'docs'], ['docs', 'pieces'], ['docs', 'pieces', { out: 'b', in: 't' }]], on: ['docs'], text: { pieces: 'AUTH-4012, AUTH-4013, and About auth-service' }, look: 'pieces' },
    { say: 'The model reads the question and those three pieces, and nothing else.', go: [['pieces', 'model']], on: ['model'], text: { model: 'The question and three pieces' } },
    { say: 'It writes the answer, and says where it read it.', go: [['model', 'answer']], on: ['answer'], text: { answer: 'An answer, with its source' } },
    { say: 'If the right document stays behind, the model cannot use it, and it does not know that it exists.', go: [['docs', 'pieces', { paint: 'lost', out: 'r', in: 'r', bow: 90, dots: true, stay: true, rail: false }]], lost: ['docs'], text: { docs: 'The right one stayed here', pieces: 'Three others', model: 'The question and three others', answer: 'An answer without it' }, look: 'docs' },
  ], keys: [['name', 'What arrives'], ['lost', 'What stays behind']] });
