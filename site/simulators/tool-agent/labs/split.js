lab('split', (box, jobs) => {
  const answer = box.querySelector('.answer'), unit = box.querySelector('.unit'), list = box.querySelector('.bars'), notes = box.querySelector('.notes'), why = box.querySelector('.why');
  pick(box.querySelector('.job'), jobs.map((j, i) => [i, j.name]), n => {
    const j = jobs[n], best = (j.low ? Math.min : Math.max)(...j.ways.map(w => w.score));
    box.querySelector('.about').textContent = j.about; verdict(box, true, ''); unit.hidden = true; list.replaceChildren(); notes.replaceChildren(); why.textContent = '';
    answer.replaceChildren(...j.ways.map(way => button(way.name[0].toUpperCase() + way.name.slice(1), b => {
      const good = way.score === best; press(answer, b);
      verdict(box, good, good ? (j.ways.filter(w => w.score === best).length > 1 ? 'Yes, and another way got the same.' : 'Yes.') : 'No.');
      unit.hidden = false; unit.replaceChildren(el('b', { textContent: j.unit }));
      bars(list, j.ways.map(w => ({ name: w.name, score: w.score, sent: true, right: w.score === best, digits: Number.isInteger(w.score) ? 0 : 1 })), j.max);
      notes.replaceChildren(...j.ways.map(w => el('li', {}, el('b', { textContent: `${w.name}: ` }), w.note))); why.textContent = j.why;
    })));
  });
});
