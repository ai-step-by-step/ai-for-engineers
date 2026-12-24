lab('judge', (box, { reviewers, shares }) => {
  let who = 0, share = shares[1][0];
  const draw = () => {
    const r = reviewers[who], bad = 1000 * share, found = Math.round(bad * r.found / r.of), wrong = Math.round((1000 - bad) * r.rejected / r.of), all = found + wrong;
    verdict(box, found / all >= .5, `It rejects ${all}. Of those, ${found} are really bad: ${Math.round(100 * found / all)} of each 100.`);
    bars(box.querySelector('.bars'), [{ name: 'Bad ones that it finds', score: found, sent: true, right: true, digits: 0 }, { name: 'Bad ones that it accepts', score: Math.round(bad) - found, sent: true, digits: 0 }, { name: 'Good ones that it rejects', score: wrong, sent: true, digits: 0 }], 1000);
    box.querySelector('.why').textContent = `With the 46 answers, it found ${r.found} of 23 bad ones, and rejected ${r.rejected} of 23 good ones. ` + (share === .5 ? 'Half of them were bad, as here. In a system that works, there are fewer.' : 'The reviewer is the same. What changes is how many good answers pass in front of it.');
  };
  pick(box.querySelector('.who'), reviewers.map((r, i) => [i, r.name]), v => { who = v; draw(); }, 0);
  pick(box.querySelector('.share'), shares, v => { share = v; draw(); }, share);
});
