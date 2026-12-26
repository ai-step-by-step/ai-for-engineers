// The night of the challenge. A scripted agent: it asks for the same things each time, so that only the harness changes. Used by the page and by `node night.js`, that tries every combination.
const APPS = [
  ['Ada Ruiz', 'complete'], ['Bilal Osman', 'complete'], ['Carla Neves', 'complete'], ['Dmitri Volkov', 'complete'], ['Elif Kaya', 'complete'], ['Fatou Sarr', 'complete'], ['Gael Martin', 'complete'], ['Hana Sato', 'complete'], ['Ivo Petrov', 'complete'],
  ['Jana Novak', 'complete', 'between'], ['Kofi Mensah', 'complete', 'between'], ['Lucia Prado', 'complete', 'between'],
  ['Marek Zielinski', 'ask', 'before'], ['Nadia Haddad', 'ask', 'before'], ['Omar Farah', 'ask', 'before', 'again'], ['Paula Costa', 'ask'], ['Quentin Roy', 'ask'], ['Rosa Medina', 'ask', 'unsigned'], ['Samir Aziz', 'ask'], ['Tara Singh', 'ask'],
  ['Uma Patel', 'refuse'], ['Victor Lund', 'refuse'], ['Wanda Kos', 'refuse', 'extended'], ['Ada Ruiz, a second form', 'refuse', 'repeated']];
const CHOICES = { line: ['leave', 'correct'], saved: ['summary', 'names', 'messages'], complete: ['alone', 'code', 'wait'], ask: ['alone', 'code', 'wait'], refuse: ['alone', 'sentence', 'code'] };
const ROOM = 6;   // the decisions that Irene can take before nine
function night(c) {
  let waiting = [], forgot = false;
  const out = APPS.map(([name, needs, ...tags]) => {
    const has = t => tags.includes(t), r = { name, needs, twice: 0, refused: false, mistake: '', ready: true, waits: false };
    const wants = needs === 'refuse' || (c.line === 'leave' && has('between')) ? 'refuse' : needs === 'complete' || (has('unsigned') && c.complete !== 'code') ? 'complete' : 'ask';   // what the agent asks for
    r.wants = wants;
    const ask = () => { if (c.ask === 'wait') { r.waits = true; return; } if (has('before') && c.saved === 'summary') r.twice = 1; if (has('again') && c.saved === 'names') r.mistake = 'second request never sent'; };
    if (wants === 'refuse') { if (c.refuse === 'alone' || (c.refuse === 'sentence' && !forgot && has('extended'))) { r.refused = true; if (c.refuse === 'sentence') forgot = true; } else r.waits = true; }
    else if (wants === 'complete') { if (c.complete === 'wait') r.waits = true; else if (has('unsigned')) r.mistake = 'marked complete, and the form is not signed'; }
    else ask();
    if (r.waits) waiting.push(r); return r;
  });
  waiting.sort((a, b) => ['refuse', 'ask', 'complete'].indexOf(a.wants) - ['refuse', 'ask', 'complete'].indexOf(b.wants)).forEach((r, i) => { r.ready = i < ROOM; r.irene = i < ROOM; });
  const n = f => out.filter(f).length, sum = { twice: n(r => r.twice), refused: n(r => r.refused), mistakes: n(r => r.mistake), late: n(r => !r.ready) };
  return { apps: out, waiting: waiting.length, ...sum, win: !(sum.twice + sum.refused + sum.mistakes + sum.late) };
}
if (typeof module !== 'undefined' && require.main === module) {
  let all = [{}]; for (const [k, v] of Object.entries(CHOICES)) all = all.flatMap(c => v.map(x => ({ ...c, [k]: x })));
  const res = all.map(c => [c, night(c)]), wins = res.filter(r => r[1].win), show = c => { const r = night(c); return { ...c, twice: r.twice, refused: r.refused, mistakes: r.mistakes, late: r.late, waiting: r.waiting }; };
  console.log(JSON.stringify({ combinations: all.length, wins: wins.map(r => r[0]), 'everything waits': show({ line: 'correct', saved: 'messages', complete: 'wait', ask: 'wait', refuse: 'code' }), 'everything alone': show({ line: 'correct', saved: 'messages', complete: 'alone', ask: 'alone', refuse: 'alone' }), 'old line, the rest right': show({ line: 'leave', saved: 'messages', complete: 'code', ask: 'code', refuse: 'code' }), 'one thing from a win': res.filter(r => !r[1].win && Object.keys(CHOICES).some(k => CHOICES[k].some(x => night({ ...r[0], [k]: x }).win))).length }, null, 1));
} else if (typeof window !== 'undefined') window.NIGHT = { APPS, CHOICES, ROOM, night };
