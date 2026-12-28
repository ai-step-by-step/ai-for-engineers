// says: One message asks for two things. In a workflow, code follows a fixed path, sees two requests, and hands the message to a person. In an agent, the model asks for one tool, then for the other, and both are done.
M.flow(box, {
  areas: ['ask kind hand', 'ask agent one', 'ask agent two'], columns: '1fr 1.1fr 1.1fr', gap: '44px 120px', cube: 'agent', D: 3.9,
  boxes: { ask: ['One message', 'Cancel the apron and refund the blender'], kind: ['A workflow: code decides the path', 'What does it ask for?'], hand: ['The end of its path', '…'], agent: ['An agent: the model decides', 'What comes next?'], one: ['First', '…'], two: ['Then', '…'] },
  steps: [
    { say: 'The same message goes by two ways. First, a workflow.', go: [['ask', 'kind']], on: ['kind'], text: { kind: 'Two requests in one message' }, dim: ['agent', 'one', 'two'] },
    { say: 'Nobody wrote a path for two requests, so a person continues. It is a safe end, and it was not solved.', go: [['kind', 'hand']], on: ['hand'], text: { hand: 'A person continues' }, dim: ['agent', 'one', 'two'] },
    { say: 'Now an agent. The model reads, and chooses the first step.', go: [['ask', 'agent'], ['agent', 'one']], on: ['one'], text: { one: 'The apron: cancelled' }, dim: ['kind', 'hand'] },
    { say: 'It sees the result, and chooses the next one. That is why it can also choose badly.', go: [['one', 'agent', { rail: false }], ['agent', 'two']], on: ['two'], text: { two: 'The blender: 89 euros returned' }, dim: ['kind', 'hand'] },
  ] });
