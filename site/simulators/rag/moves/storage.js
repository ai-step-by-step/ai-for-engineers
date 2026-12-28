// says: Three documents and their copy in the index. A rule changes in the documents, from 90 to 60 days, and the copy still says 90, so the assistant answers 90. Then a job compares both sides and copies only the text that changed.
M.flow(box, {
  areas: ['s1 job i1 .', 's2 job i2 .', 's3 job i3 .', '. . answer .'], phone: ['s1 i1', 's2 i2', 's3 i3', 'job answer'], columns: '1.2fr .8fr 1.2fr 1px', gap: '28px 100px', D: 3.8,
  boxes: { s1: ['Your document', 'Refunds: the last 90 days'], s2: ['Your document', 'A locked account waits 15 minutes'], s3: ['Your document', 'Run release restart'], job: ['The job', 'Copies each text'], i1: ['The copy', 'Empty'], i2: ['The copy', 'Empty'], i3: ['The copy', 'Empty'], answer: ['The assistant says', 'Nothing yet'] },
  steps: [
    { say: 'On the first day, a job copies the documents. The assistant searches only in the copy.', go: [['s1', 'i1'], ['s2', 'i2'], ['s3', 'i3']], text: { i1: 'Refunds: the last 90 days', i2: 'A locked account waits 15 minutes', i3: 'Run release restart' } },
    { say: 'Somebody corrects a rule. The copy does not know it.', on: ['s1'], text: { s1: 'Refunds: the last 60 days' }, lost: [], look: 's1' },
    { say: 'The assistant answers with the old rule. There is no error.', go: [['i1', 'answer', { paint: 'lost', out: 'r', in: 'r', bow: 90 }]], text: { answer: 'You have 90 days' }, look: 'answer' },
    { say: 'The job runs again and compares both sides. Only one text is different.', on: ['job'], text: { job: 'Compares, and one is different' }, look: 'job' },
    { say: 'It replaces that one, and the answer is the new rule.', go: [['s1', 'i1'], ['i1', 'answer', { out: 'r', in: 'r', bow: 90 }]], on: ['answer'], text: { i1: 'Refunds: the last 60 days', answer: 'You have 60 days' } },
  ], keys: [['name', 'A text that is copied or read'], ['lost', 'An old rule']] });
