lab('chunks', (box, { cuts }) => {
  let size = 160, share = 0;
  const draw = () => {
    const { pieces, closest, score, whole } = cuts[size === 'section' ? size : `${size}/${share}`], length = pieces[closest].length;
    box.querySelector('.overlap').hidden = size === 'section';
    verdict(box, whole, `${whole ? 'The closest chunk has the complete rule' : 'The closest chunk does not have the complete rule'}, in ${length} characters. Similarity ${score.toFixed(2)}.${!whole ? '' : size === 'section' ? ' It has the rule and little more.' : ' Can you do it with less text?'}`);
    compare(box, { 'Cut every': size === 'section' ? 'section' : `${size} characters`, Overlap: size === 'section' || !share ? 'none' : `${share}%` }, `${whole ? 'the complete rule' : 'a broken rule'}, in ${length} characters`);
    box.querySelector('.passages').replaceChildren(...pieces.map((text, i) => card(`Chunk ${i + 1}\n${text}`, i + 1, i === closest ? 'closest to the question' : '', i !== closest ? '' : whole ? 'chosen' : 'chosen cutoff')));
  };
  pick(box.querySelector('[data-knob=size]'), [[80, '80 characters'], [160, '160'], [320, '320'], [640, '640'], ['section', 'Section']], v => { size = v; draw(); }, 160);
  pick(box.querySelector('[data-knob=share]'), [[0, 'None'], [25, '25%']], v => { share = v; draw(); });
});
