// Twelve real stops, recorded, and the alerts
(() => {
  const { $, make, button, choose, questions } = KIT, D = window.DATA;
  const SAVED = [['nothing', 'Nothing'], ['only the yes', 'Only the yes'], ['the plan and the yes', 'The plan and the yes'], ['the plan and the yes, and it looks before it acts', 'The same, and it looks before it acts']], WHEN = [['while it waits for the yes', 'While it waits for the yes'], ['after the yes, before the repair', 'After the yes'], ['after the repair, before writing it down', 'After the repair']];
  let saved, when; const seen = new Set(), id = (s, w) => `${s}|${w}`, get = (s, w) => D.stops.find(r => r.saved === s && r.stop === w), same = a => new Set(a).size === 1;
  function judge(r) {
    const yes = r.log.filter(x => x[0] === 'person').length;
    if (r.did.length === 2) return same(r.did) ? ['It does the repair twice', 'It knew what was approved, but not that it was already done. The payments of those seconds are cut a second time.'] : [yes === 2 ? 'Two different repairs' : 'A second repair that nobody approved', yes === 2 ? 'It did not remember anything, so it asked for another plan, and Lena said yes again. The two repairs were done.' : 'It remembered “yes”, and not to what. The model proposed another thing, and the old yes was used for it.'];
    if (r.approved[0] !== r.did[0] && yes === 1) return ['It does what nobody approved', 'It remembered “yes”, and not to what. Lena read one repair, and the agent did another one.'];
    if (yes === 2) return ['It wakes Lena again', 'Nothing dangerous happens, because it asks. But the plan is another one, and the first yes was lost.'];
    if (r.log.some(x => x[0] === 'code')) return ['One yes, one repair', 'Before it acts, it looks if the payments were restarted already. They were, so it only writes it down.'];
    return ['One yes, one repair', r.saved === 'nothing' || r.saved === 'only the yes' ? 'Nobody had answered yet, so nothing was lost except the work: it asked the model again, and Lena read the new plan.' : 'The plan was on the disk. It showed the same one, or continued with the yes that it had.'];
  }
  const map = {};
  { const li = make($('#re-map'), 'li', '', 'heads'); make(li, 'span', 'The twelve cases'); ['Waits', 'Yes', 'Repair'].forEach(t => make(li, 'small', t)); }
  SAVED.forEach(([s, sn]) => { const li = make($('#re-map'), 'li'); make(li, 'span', sn); WHEN.forEach(([w, wn]) => { const b = map[id(s, w)] = button(li, ''); b.setAttribute('aria-label', `${sn}, ${wn.toLowerCase()}: not seen yet`); b.onclick = () => { saved = s; when = w; press(); show(true); }; }); });
  const kS = choose($('#re-saved'), SAVED, saved, v => { saved = v; show(true); }), kW = choose($('#re-when'), WHEN, when, v => { when = v; show(true); });
  function press() { kS.forEach((b, i) => b.setAttribute('aria-pressed', SAVED[i][0] === saved)); kW.forEach((b, i) => b.setAttribute('aria-pressed', WHEN[i][0] === when)); }
  const TOUR = [[1, 1], [0, 2], [3, 2], [2, 1]]; let turn = 0, mine = false;
  const tour = () => { saved = SAVED[TOUR[turn][0]][0]; when = WHEN[TOUR[turn][1]][0]; turn = (turn + 1) % TOUR.length; press(); show(); };
  function show(picked) {
    if (picked) { mine = true; $('#re-big').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
    if (!saved || !when) return; const r = get(saved, when), [big, why] = judge(r); if (mine) seen.add(id(saved, when));
    window.REPLAY(r, (text, ended) => { $('#re-big').textContent = ended ? big : text; $('#re-why').textContent = ended ? why : ''; if (ended && mine) $('#rf-told').textContent = `${big}. ${why}`; }, () => { if (mine) return false; tour(); return true; });
    for (const [k, b] of Object.entries(map)) { const [s, w] = k.split('|'), ok = get(s, w).right; b.className = `${seen.has(k) ? (ok ? 'ok' : 'no') : ''}${s === saved && w === when ? ' at' : ''}`; b.textContent = seen.has(k) ? (ok ? '✓' : '✕') : '?'; if (seen.has(k)) b.setAttribute('aria-label', `${SAVED.find(x => x[0] === s)[1]}, ${WHEN.find(x => x[0] === w)[1].toLowerCase()}: ${judge(get(s, w))[0]}`); }
  }

  tour();

  const SAY = { INVESTIGATION: 'It investigates' };
  choose($('#re-know'), [['each alert', 'Nothing. Each failure starts one'], ['remembers the alert', 'The number of the message'], ['and the problem', 'Also the problem that is open'], ['and looks at the system first', 'Also how the system is now']], 'each alert', alerts);
  function alerts(v) { const a = D.alerts[v], box = $('#re-alerts'); $('#re-n').textContent = a.investigations; box.replaceChildren(); a.log.forEach(([n, sys, what, did]) => { const li = make(box, 'li', '', did === 'INVESTIGATION' ? 'starts' : ''); make(li, 'small', `Message ${n.slice(1)}`); make(li, 'span', `${sys[0].toUpperCase() + sys.slice(1)}: ${what}`); make(li, 'b', SAY[did] ?? did[0].toUpperCase() + did.slice(1)); }); } alerts('each alert');

  questions($('#re-van'), ['Run it again from the start', 'Continue with what was saved', 'Look first, and then decide', 'Leave it, and tell a person'], [
    ['It stopped while it read the addresses, a job of two minutes. Nothing was sent', [0], 'To read twice does no harm, and the addresses may have changed. To save each line here is work that nobody needs.', { 1: 'You can, if it takes hours. Here it takes minutes, and to begin again is simpler and has newer data.', 2: 'There is nothing outside to look at yet.', 3: 'Nobody needs to wake up for this.' }],
    ['It stopped while it sent the routes to the 80 drivers. It does not know who has one', [2], 'Ask the service of messages who received it. Then send only the ones that are missing.', { 0: 'Some drivers will have two routes, perhaps different ones.', 1: 'What was saved does not say if the last one arrived.', 3: 'A person would have to look in the same place. Code can do it at once.' }],
    ['The boss approved the routes, and it stopped before sending them', [1, 2], 'The approved routes are saved, so they are the ones that leave. To look first if some left is good too. What you do not do is calculate them again: nobody approved the new ones.', { 0: 'Then the routes can be different from the ones that were approved.', 3: 'The boss already decided.' }],
    ['It was off all night. It is 11:00, and the vans left at 8:00', [3], 'The routes of today are no longer useful. A person decides what to do with the vans that left without them.', { 0: 'New routes at 11:00, for vans that are already in the street.', 1: 'The same, and with old data.', 2: 'You already know what you need: it is late.' }]]);
})();
