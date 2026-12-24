lab('sheet', (box, { reads, acts, stops }) => {
  const now = { reads: new Set(), acts: acts[0], stops: new Set() }, job = box.querySelector('.job');
  const list = (set, empty) => [...set].join('; ') || empty;
  const draw = () => {
    const [act, hard] = now.acts, ready = job.value.trim() && now.reads.size && now.stops.size;
    verdict(box, Boolean(ready) && !hard, !job.value.trim() ? 'Write the job.' : !now.reads.size ? 'Choose what it reads. Without data, it will invent.' : !now.stops.size ? 'Choose when it stops. Without a limit, it can continue for ever.' : hard ? 'This cannot be undone: a person approves each time, and sees data and not the words of the model.' : 'Good so far. Before you give it to your coding agent, write who continues, in 4, and your real messages, in 5.');
    box.querySelector('pre code').textContent = `Follow architectures/tool-agent/AGENTS.md in github.com/ai-systems-atlas/ai-for-engineers.
Build a small agent in this project. Use invented data until I say otherwise.

1. The job: ${job.value.trim() || '[one sentence]'}
2. It reads: ${list(now.reads, '[what it needs, and nothing more]')}. The code knows who the user is, and the model cannot change it.
3. It can: ${act}.${hard ? ' Each time, show me the action with facts from the data, and wait for my yes. Give each action a key, so that it cannot happen twice.' : ''}
4. It stops: ${list(now.stops, '[a limit]')}. Then a person continues: [who].
5. It works if: [5 real messages, and what must happen with each one. In 2 of them, nothing must happen].

Before you write code, tell me which of the five points is not clear. Then test the rules with a false model that asks for forbidden things.`;
  };
  job.addEventListener('input', draw);
  many(box.querySelector('.reads'), reads.map(r => [r, r]), on => { now.reads = on; draw(); });
  many(box.querySelector('.stops'), stops.map(s => [s, s]), on => { now.stops = on; draw(); });
  pick(box.querySelector('.acts'), acts.map((a, i) => [i, a[0]]), i => { now.acts = acts[i]; draw(); });
});
