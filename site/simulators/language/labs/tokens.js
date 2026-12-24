lab('tokens', (box, texts) => {
  const answer = box.querySelector('.answer'), pieces = box.querySelector('.pieces'), why = box.querySelector('.why');
  pieces.style.lineHeight = '2.1';
  pick(box.querySelector('.which'), texts.map((t, i) => [i, t.name]), n => {
    const t = texts[n], near = [['Fewer than 10', c => c < 10], ['10 to 20', c => c >= 10 && c <= 20], ['21 to 30', c => c > 20 && c <= 30], ['More than 30', c => c > 30]];
    box.querySelector('blockquote').textContent = t.text; verdict(box, true, ''); pieces.hidden = true; why.textContent = '';
    answer.replaceChildren(...near.map(([words, is]) => button(words, b => {
      press(answer, b); verdict(box, is(t.gpt2), `${is(t.gpt2) ? 'Yes' : 'No'}: ${t.gpt2} token${t.gpt2 === 1 ? '' : 's'} in GPT-2, and ${t.qwen} in a newer model, Qwen2.5.`);
      pieces.hidden = false; pieces.replaceChildren(...t.pieces.flatMap(p => { const s = el('code', { textContent: p.replace(/ /g, '·') }); s.style.border = '1px solid var(--line)'; s.style.marginRight = '3px'; return [s, ' ']; }));
      why.textContent = t.note;
    })));
  });
});
