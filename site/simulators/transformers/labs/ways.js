lab('ways', (box, { ways, of }) => {
  const list = box.querySelector('.bars'), answer = box.querySelector('.answer'), teams = box.querySelector('.teams'), after = box.querySelector('.after');
  const best = Math.max(...ways.map(w => w.right)), sorted = [...ways].sort((a, b) => a.right - b.right);
  answer.replaceChildren(...ways.map(way => button(way.name, b => {
    press(answer, b);
    const good = best - way.right <= 3;
    verdict(box, good, `${good ? 'Yes' : 'No'}: it got ${way.right} of ${of}. ${good ? 'Three ways got 33 or more, and with this test they are too close to separate.' : `The best got ${best}.`}`);
    bars(list, sorted.map(w => ({ name: w.name, score: w.right, sent: true, right: w === way, digits: 0 })), of);
    pick(teams, Object.keys(way.teams).map(t => [t, t]), t => {
      after.textContent = `Right in ${t}, of 8: ${sorted.map(w => `${w.name}, ${w.teams[t]}`).join('. ')}.`;
    });
  })));
});
