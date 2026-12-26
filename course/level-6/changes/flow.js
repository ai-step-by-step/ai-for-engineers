// The twenty alerts, from the old version to the new one: which stay, which go up to the right ones, and which fall
window.MOVED = (() => {
  let begun = false; const NUM = ['None', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen'], word = n => NUM[n] ?? n;
  return (A, B) => {
    if (begun) return; begun = true; const box = document.querySelector('#xf'), ids = A.map((_, i) => i), kind = i => A[i] === B[i] ? 0 : B[i] ? 1 : 2, sum = v => v.reduce((a, b) => a + b, 0), many = k => ids.filter(i => kind(i) === k).length;
    const seat = V => { const right = ids.filter(i => V[i]), wrong = ids.filter(i => !V[i]); return i => V[i] ? right.indexOf(i) : 17.5 + wrong.indexOf(i); }, a = seat(A), b = seat(B), START = [.6, 4.4, 8]; let ways = [], r = 9;
    MOVE(box, { rest: 4, phases: () => [[0, `${word(many(0))} alerts end the same with both versions.`], [4, `${word(many(1))} were wrong, and now they are right.`], [7.6, `${word(many(2))} were right, and now they are wrong.`], [11, `The totals say ${sum(A)} and ${sum(B)}. ${word(ids.filter(i => kind(i)).length)} alerts changed.`]], end: () => 12.5,
      measure(place, { line }, W, block) { const top = place(box.querySelector('.l1')).b + 20, H = box.querySelector('.mv-field').clientHeight - top, step = H / 22.5, left = block ? 74 : 130, right = W - 16; r = Math.min(step * .44, block ? 7 : 10); ways = ids.map(i => { const y = top + step * (a(i) + .5), z = top + step * (b(i) + .5), m = (right - left) * .5; return line([left, y], [left + m, y, right - m, z, right, z]); }); const low = box.querySelector('.l4'), up = box.querySelector('.l3'); up.style.top = `${top - 4}px`; low.style.top = `${top + step * 17.5 - 4}px`; },
      draw(t, { stroke, ball }) { for (const k of [0, 1, 2]) ids.filter(i => kind(i) === k).forEach((i, n) => { const s = START[k] + n * .12, u = ease(part(t, s, s + 1.9)), paint = ['t2', 'name', 'lost'][k]; stroke(ways[i], 1, 'l', { width: 1.5, alpha: .6 }); stroke(ways[i], u, paint, { width: k ? 5 : 2, dots: k === 2 }); ball(...ways[i].at(u), r, u ? paint : 't2'); }); } });
  };
})();
