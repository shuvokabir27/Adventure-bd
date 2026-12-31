/* ===== 6j. Home page. A new kind of scene = one more entry in HOME; the page, its tabs and its cards build themselves ===== */
const ROADS = PLACES.filter(p => !p[0].startsWith('c_') && !['jump', 'rail', 'bridge', 'hump', 'mount', 'river'].includes(p[0])), BIG = ['rail', 'bridge', 'hump', 'mount', 'river'].map(k => PLACES.find(p => p[0] === k));
const JOBN = { cont: 'Containers', cars: 'Row of cars', heavy: 'Buses and trucks', train: 'Train coaches', plane: 'Aeroplane', cng: 'CNG rickshaws', trees: 'Trees', hill: 'Rocky hill', house: 'Tin houses', conc: 'Concrete blocks', brick: 'Brick stacks', tyre: 'Burning tyres', drum: 'Oil drums', tank: 'Fuel tanks', hay: 'Haystacks' };
const TEVN = { side: 'Car from the side road', head: 'Wrong side truck', roll: 'Truck overturns ahead', spin: 'Spinning car' };
const HOME = [
  { id: 'crash', name: 'Car crash', sub: 'Pick a road and watch the pile-up', items: ROADS.map(p => ({ k: p[0], n: p[2], t: p[0], place: p[0] })) },
  { id: 'big', name: 'Big disasters', sub: 'Train, broken bridge, mountain and river', items: BIG.map(p => ({ k: p[0], n: p[2], t: p[0], place: p[0] })) },
  { id: 'jump', name: 'Car jumping', sub: 'Pick what the cars jump over', all: { k: 'any', n: 'Mix of everything', t: 'jw', place: 'jump', job: 'any' }, items: Object.entries(JOBN).map(([k, n]) => ({ k, n, t: 'j_' + k, place: 'jump', job: k })) },
  { id: 'drive', name: 'Drive yourself', sub: 'Pick what suddenly comes at you', all: { k: 'any', n: 'Surprise me', t: 'd_any', tev: 'any' }, items: Object.entries(TEVN).map(([k, n]) => ({ k, n, t: 'd_' + k, tev: k })) },
  ...[['mega', 'Rainbow road above the clouds, pins and bricks'], ['smash', 'A giant wrecking ball on the red bridge'], ['fall', 'Jump the open bridge or fall in the river'], ['chain', 'Low cars pass, tall ones get crushed'], ['rings', 'Fly from the high ramp through every ring'], ['press', 'A giant ram knocks cars off the cliff'], ['log', 'Only low cars fit under the beam'], ['zig', 'Zigzag deck, ramp, ring tube and pools'], ['canyon', 'The chain crusher on a canyon bend']].map(([k, sub]) => ({ id: 'c_' + k, chal: k, ac: CH[k].col, name: CH[k].name, sub, items: CH[k].vars.map((n, i) => ({ k: 'v' + i, n, t: `c_${k}${i}`, place: 'c_' + k, cvar: i })) }))
];
let homeSec = HOME.find(s => s.id === store.get('sec', 'crash')) || HOME[0];
function setSec(s) { homeSec = s; if (s.ac) { document.body.dataset.ac = 1; document.body.style.setProperty('--ac', s.ac); } else { delete document.body.dataset.ac; } $('cvars').innerHTML = s.chal ? CH[s.chal].vars.map((n, i) => `<button data-set="cvar:${i}">${n}</button>`).join('') : ''; store.set('sec', s.id); document.body.dataset.sec = s.id; }
function nowName() { const s = homeSec, P = PLACES.find(p => p[0] === set.place); return s.chal ? CH[s.chal].vars[set.cvar | 0] : s.id === 'jump' ? JOBN[set.job] || 'Mix of everything' : s.id === 'drive' ? TEVN[set.tev] || 'Surprise me' : P?.[2] || ''; }
function setupHead() { $('mSec').textContent = homeSec.name; $('mName').textContent = nowName(); $('go').textContent = homeSec.id === 'jump' || homeSec.id === 'drive' ? 'Start' : 'Start'; $('goTrip').textContent = homeSec.id === 'drive' ? 'Start' : 'I drive'; }
function buildHome() {
  const card = (s, x, wide) => `<button class="hc${wide ? ' wide' : ''}" data-sec="${s.id}" data-k="${x.k}"><i style="background-image:url(${THUMB[x.t] || THUMB.jump})"></i><b>${x.n}</b></button>`;
  $('hTabs').innerHTML = HOME.map(s => `<button data-go="${s.id}"${s.ac ? ` data-ac style="--ac:${s.ac}"` : ''}>${s.name}</button>`).join('');
  $('hBody').innerHTML = HOME.map(s => `<section id="sec-${s.id}"${s.ac ? ` data-ac style="--ac:${s.ac}"` : ''}><header><h2>${s.name}</h2><span>${s.items.length}</span></header><p>${s.sub}</p><div class="hg">${s.all ? card(s, s.all, true) : ''}${s.items.map(x => card(s, x)).join('')}</div></section>`).join('');
  const H = $('home'), sc = $('hScroll'); let lock = 0;
  const mark = id => document.querySelectorAll('#hTabs button').forEach(b => { const on = b.dataset.go === id, was = b.getAttribute('aria-current') === 'true'; b.setAttribute('aria-current', on); if (on && !was) $('hTabs').scrollTo({ left: b.offsetLeft - 60, behavior: 'smooth' }); });
  const spy = () => { if (performance.now() < lock) return; const y = sc.scrollTop + $('hTabs').offsetHeight + 40; let id = HOME[0].id; for (const s of HOME) if ($('sec-' + s.id).offsetTop <= y) id = s.id; if (sc.scrollTop + sc.clientHeight > sc.scrollHeight - 8) id = HOME[HOME.length - 1].id; mark(id); }; sc.addEventListener('scroll', spy, { passive: true }); mark(HOME[0].id);
  H.addEventListener('click', e => { const g = e.target.closest('[data-go]'), c = e.target.closest('.hc'); snd.init(); if (g) { mark(g.dataset.go); lock = performance.now() + 700; sc.scrollTo({ top: $('sec-' + g.dataset.go).offsetTop - $('hTabs').offsetHeight - 6, behavior: 'smooth' }); } if (c) { const s = HOME.find(x => x.id === c.dataset.sec); openScene(s, s.all?.k === c.dataset.k ? s.all : s.items.find(x => x.k === c.dataset.k), c); } });
  $('hLast').addEventListener('click', () => { snd.init(); openScene(homeSec, null, $('hLast')); });
}
function openScene(s, x, el) {
  if (el?.classList.contains('busy')) return; el?.classList.add('busy'); setTimeout(() => {                           // let the card show that it was pressed before the road is built
    setSec(s); if (x) { if (x.job) set.job = x.job; if (x.tev) { set.tev = x.tev; if (!ROADS.some(p => p[0] === set.place)) set.place = 'road'; } if (x.place) set.place = x.place; if (x.cvar !== undefined) { set.cvar = x.cvar; if (!store.get('chDay', 0)) { store.set('chDay', 1); set.scene = 'day'; applyScene(); } } } store.set('settings5', set);
    if (document.body.dataset.place !== set.place) { setPlace(); attract(); } else if (CHAL) chalGate(); else if (JUMP) jumpObstacle(JOBS[set.job] ? set.job : 'cont'); syncSet(); setupHead(); goHome(false); document.querySelectorAll('#menu .seg').forEach(g => { const b = g.querySelector('[aria-pressed=true]'); g.scrollLeft = b ? b.offsetLeft - g.offsetLeft - 40 : 0; }); el?.classList.remove('busy');
  }, 60);
}
function goHome(b = true) { if (b && game.phase !== 'menu') toMenu(); if (b) { audioTick(); $('hLastN').textContent = `${homeSec.name}: ${nowName()}`; } $('home').hidden = !b; document.body.dataset.home = b; last = performance.now(); }
/* the phone's back key: game -> options -> home -> leave */
window.__back = () => { if (!$('home').hidden) return false; if (!$('pause').hidden) { pause(false); return true; } if (game.phase !== 'menu') toMenu(); else goHome(); return true; };
