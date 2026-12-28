// says: The six guides, one after the other: learning, words, transformers, RAG, agents, and evaluation. From evaluation, a line goes back to learning.
M.flow(box, {
  areas: ['learning words transformers', 'evaluation agents rag'], columns: '1fr 1fr 1fr', gap: '110px 110px', D: 3.2,
  boxes: { learning: ['Learning', 'It changes with examples'], words: ['Words', 'Text is cut into pieces'], transformers: ['Transformers', 'It looks at all the pieces'], rag: ['RAG', 'It reads your documents'], agents: ['Agents', 'It uses your tools'], evaluation: ['Evaluation', 'You test if it did well'] },
  steps: [
    { say: 'A model learns from examples. That is the first topic.', on: ['learning'] },
    { say: 'If the examples are texts, they are first cut into pieces.', go: [['learning', 'words']], on: ['words'] },
    { say: 'A transformer uses those pieces to choose the next one. This is inside an LLM.', go: [['words', 'transformers']], on: ['transformers'] },
    { say: 'It does not know your documents, so a search gives them to it.', go: [['transformers', 'rag']], on: ['rag'] },
    { say: 'With tools, it can also act.', go: [['rag', 'agents']], on: ['agents'] },
    { say: 'And you test all of it, to know what to change.', go: [['agents', 'evaluation'], ['evaluation', 'learning', { paint: 'name' }]], on: ['evaluation'], look: 'evaluation' },
  ] });
