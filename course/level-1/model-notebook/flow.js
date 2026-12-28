// says: An alert goes to a model three times: with nothing to read, with the logs of today, and with the logs of yesterday. Each answer waits for you to decide if you would use it.
(({ flow, pour, gates, make, key, mix }, box) => {
flow(box, { boxes: { ask: ['The question', 'Payments are failing. What is the cause?'], read: ['It reads', '…'], model: ['', 'The model'], answer: ['It writes', '…'], you: ['You decide', 'Would you use it?'] },
    areas: ['ask . answer', '. model .', 'read . you'], columns: '1.2fr .8fr 1.2fr', gap: '34px 60px', steps: [
      { say: 'An alert arrives, and we ask a model for the cause.', go: [['ask', 'model']] },
      { say: 'The first time, it has nothing to read. What will it say?', go: [['read', 'model'], ['model', 'answer']], text: { read: 'Nothing', answer: 'Answer 1' } },
      { say: 'The second time, it reads the logs of today.', go: [['read', 'model'], ['model', 'answer']], text: { read: 'The logs of today', answer: 'Answer 2' } },
      { say: 'The third time, the logs of yesterday. The question does not change.', go: [['read', 'model'], ['model', 'answer']], text: { read: 'The logs of yesterday', answer: 'Answer 3' } },
      { say: 'You read the three answers, and you decide before you see what happened.', go: [['answer', 'you']], on: ['you'] }] });
})(MOVES, document.getElementById('mv'));
