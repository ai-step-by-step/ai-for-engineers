lab('learning', (box, { steps, of }) => {
  const answer = box.querySelector('.answer'), list = box.querySelector('.bars');
  const near = [['About 12, as by chance', n => n < 20], ['About half or more', n => n >= 20 && n < 34], ['Almost all', n => n >= 34]];
  pick(box.querySelector('.pick'), steps.map((s, i) => [i, `Step ${s.step}`]), n => {
    const s = steps[n];
    verdict(box, true, ''); list.replaceChildren();
    box.querySelector('.after').textContent = `Error: ${s.error.toFixed(2)}. It writes: “${s.writes}”`;
    answer.replaceChildren(el('p', { textContent: 'In how many of 36 new sentences is the number of years right?' }), ...near.map(([words, is]) => button(words, b => {
      press(answer, b);
      verdict(box, is(s.right), `${is(s.right) ? 'Yes' : 'No'}: ${s.right} of ${of}. After “${s.text} …” it prefers ${s.next[0][0]}, with ${Math.round(100 * s.next[0][1])}%.`);
      bars(list, steps.slice(0, n + 1).map((x, i) => ({ name: `Step ${x.step}, error ${x.error.toFixed(2)}`, score: x.right, sent: true, right: i === n, digits: 0 })), of);
    })));
  });
});
