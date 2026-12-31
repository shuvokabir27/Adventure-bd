/* ===== 6. Game: driving, parking, sequential traffic, score, replay, cameras ===== */
const ENTRY = { left: { x: -12.5, z: 0, yaw: -Math.PI / 2, v: 0 } };              // waiting on the dirt track at the edge of the picture
const game = { phase: 'menu', car: store.get('car', 'sports'), color: null, entry: 'left', player: null, park: null, traffic: false, queue: [], spawned: 0, crashed: 0, misses: 0, score: 0, best: store.get('best', 0), combo: 0, maxCombo: 0, session: store.get('session', 0), lastCrashT: -99, total: set.count, autoT: 0, runs: 0 };
const input = { tilt: 0, slide: 0, gas: 0, brake: 0, left: 0, right: 0, jx: 0, jy: 0, up: 0, down: 0 };
const cam = { mode: 'chase', yaw: .7, pitch: .5, zoom: 1.25, tgt: V3(), rad: 6, pos: V3(0, 20, 60), look: V3(), fov: 55, shake: 0, auto: false, fy: 0, fp: -.3, blend: 1, from: V3(), fromQ: new THREE.Quaternion(), fzoom: 55 };
const cctv = { x: 9.6, y: 9.2, z: -33 };
/* three places a camera could be bolted down: pole top, low at the roadside, high mast. dz is measured from cctv.z */
const ANGLES = { 1: { x: 9.6, y: 9.2, dz: 0, yaw: .275, wide: .30, p: .38 }, 2: { x: -8.2, y: 6.4, dz: -4, yaw: -.05, wide: -.12, p: .42 }, 3: { x: 2, y: 22, dz: 0, yaw: .04, wide: .06, p: .74 } };
const RANGLES = { 1: { x: 11.5, y: 12, dz: 0, yaw: .30, wide: .34, p: .46 }, 2: { x: -31, y: 7.5, dz: 19, yaw: -1.33, wide: -1.25, p: .26 }, 3: { x: 3, y: 27, dz: -4, yaw: .07, wide: .08, p: .78 } };
const BANGLES = { 1: { x: 1.2, y: 13.5, dz: -38, yaw: 0, wide: 0, p: .56 }, 2: { x: -68, y: 3, dz: -23, yaw: -.88, wide: -.86, p: .14, fov: 44 }, 3: { x: -30, y: -8.6, dz: 1, yaw: -.74, wide: -.78, p: -.10 }, 4: { x: 36, y: 42, dz: -8, yaw: .66, wide: .66, p: 1.22 }, 5: { x: 4.9, y: 4.0, dz: -30, yaw: .07, wide: .10, p: .42 } };
const HANGLES = { 1: { x: 10.8, y: 6.6, dz: -24, yaw: .18, wide: .22, p: -.04 }, 2: { x: -8.6, y: 1.2, dz: 9, yaw: -.30, wide: -.38, p: -.36 }, 3: { x: -58, y: 4.6, dz: 29, yaw: -1.5, wide: -1.5, p: -.26, fov: 58 }, 4: { x: 27, y: 33, dz: -28, yaw: .46, wide: .46, p: .74 }, 5: { x: 6.3, y: 2.3, dz: -38, yaw: .07, wide: .07, p: -.30, fov: 34 } };
const MANGLES = { 1: { x: 5, y: 13, dz: -66, yaw: .07, wide: .08, p: .84 }, 2: { x: 36, y: -30, dz: -36, yaw: .96, wide: .92, p: -.34 }, 3: { x: -4.6, y: 5.2, dz: 66, yaw: 3.26, wide: 3.24, p: .34 }, 4: { x: 52, y: 50, dz: -42, yaw: 1.02, wide: 1.0, p: 1.30 }, 5: { x: -58, y: 8, dz: -14, yaw: -1.38, wide: -1.38, p: .50 } };
const VANGLES = { 1: { x: 6.4, y: 10.5, dz: -8, yaw: .20, wide: .26, p: .46 }, 2: { x: -33, y: 2.6, dz: 6, yaw: -.84, wide: -.86, p: .10, fov: 50 }, 3: { x: -13, y: -1.9, dz: 9, yaw: -.42, wide: -.46, p: -.12 }, 4: { x: -27, y: 32, dz: -8, yaw: -.60, wide: -.60, p: 1.12 }, 5: { x: 3.9, y: 3.4, dz: -20, yaw: .09, wide: .09, p: .10, fov: 32 } };
const angles = () => TH ? TH.cams : MOUNT ? MANGLES : RIVER ? VANGLES : HUMP ? HANGLES : BRIDGE ? BANGLES : RAIL ? RANGLES : ANGLES, angle = () => { const A = angles(); return A[set.angle] || A[1]; };
function nextAngle(n = set.angle % Object.keys(angles()).length + 1) { if (JUMP) { set.jang = set.jang % 6 + 1; J.shot = ''; store.set('settings5', set); UI.cut(); return; } set.angle = n; store.set('settings5', set); if (cam.mode === 'cctv' || JUMP) UI.cut(); }
function cutTo(z) { cctv.z = z; UI.cut(); }
const pile = { c: V3(), r: 6, maxZ: 0, minZ: 0 };
const isWreck = v => v.state === 'wreck' || v.state === 'parked';

function pileBounds() { if (CHAL && game.phase !== 'menu') return; if (JUMP) { if (J.v && !J.v.dead && game.phase !== 'menu') { pile.c.copy(J.v.pos); pile.r = 14; pile.minZ = pile.c.z - 3; pile.maxZ = pile.c.z + 3; return; } } if (RAIL && game.phase === 'crash') return railBounds(); if (BRIDGE && game.phase === 'crash') return spanBounds(); if (HUMP && game.phase === 'crash') return humpBounds(); if (TERR && game.phase === 'crash') return terrBounds();                                                  // the heap itself; pieces thrown far away are ignored
  const W = vehicles.filter(isWreck); if (!W.length) return; const zs = W.filter(v => Math.abs(v.pos.x) < 9).map(v => v.pos.z).sort((a, b) => a - b), med = zs.length ? zs[zs.length >> 1] : W[0].pos.z;
  let x0 = 9e9, x1 = -9e9, z0 = 9e9, z1 = -9e9; for (const v of W) { if (W.length > 1 && (Math.abs(v.pos.z - med) > 24 || Math.abs(v.pos.x) > 11)) continue; const e = extents(v); x0 = Math.min(x0, v.pos.x - e.x); x1 = Math.max(x1, v.pos.x + e.x); z0 = Math.min(z0, v.pos.z - e.z); z1 = Math.max(z1, v.pos.z + e.z); }
  if (x0 > x1) return; pile.c.set((x0 + x1) / 2, 1, (z0 + z1) / 2); pile.r = Math.max(5, Math.hypot(x1 - x0, z1 - z0) / 2); pile.maxZ = z1; pile.minZ = z0;
}
function clearAll() { if (replay.on) endReplay(true); [...vehicles].forEach(v => { breakHitch(v); }); [...vehicles].forEach(v => v.remove()); [...debris].forEach(d => d.remove()); clearFx(); replant(); farCars.length = 0; heaps.length = 0; fireL.intensity = fireL.want = 0; if (wx.night) wxS.z = 1e9; game.fuelT = simT + rnd(25, 50); snd.burn = null; jolt.item = null; jolt.next = simT + 5; replay.reset(); }
function resetScore() { Object.assign(game, { traffic: false, spawned: 0, crashed: 0, misses: 0, score: 0, combo: 0, maxCombo: 0, lastCrashT: -99, doneT: 0, over: false, nextT: 0, lastEta: 0, slowT: 0, total: set.count }); game.queue = makeQueue(16); stats.wheels = 0; UI.feedClear(); }
function makeQueue(n, from = 0) { const a = []; while (a.length < n) a.push(...(from + a.length ? ORDER.slice().sort(() => Math.random() - .5) : ORDER)); a.length = n; return a.map((k, i) => ({ k, v: from + i, dir: (from + i) % 3 === 2 || from + i > 6 && Math.random() < .3 ? 1 : -1 })); }

function startDrive(entry = game.entry) {
  game.trip = null; game.tripOn = false; delete document.body.dataset.trip;
  if (JUMP) return startJump(false); if (RAIL) return startRail(); if (BRIDGE) return startSpan(); if (HUMP) return startHump(); if (TERR) return startTerr();
  game.entry = entry; clearAll(); resetScore(); game.session++; store.set('session', game.session); const E = ENTRY[entry], col = MODELS[game.car].colors[0], v = game.player = new Vehicle(game.car, col, E.x, E.z, E.yaw); v.state = 'player'; const f = V3(0, 0, -1).applyQuaternion(v.q.setFromAxisAngle(V3(0, 1, 0), E.yaw)); v.rb.setLinvel({ x: f.x * E.v, y: 0, z: f.z * E.v }, true); v.sync();
  game.phase = 'drive'; game.go = game.stop = false; game.traffic = true; fillRoad(); cam.mode = 'cctv'; cam.blend = 1; cctv.z = -33; cam.cutNow = true; UI.phase();
}
function quickPark() { clearAll(); resetScore(); game.session++; store.set('session', game.session); placeParked({ x: -2.6, z: 0, yaw: -Math.PI / 2 + rnd(-.3, .3) }); cam.mode = 'cctv'; cam.blend = 1; cctv.z = -33; cam.cutNow = true; enterCrash(); }
function placeParked(p) { const v = game.player = new Vehicle(game.car, MODELS[game.car].colors[0], p.x, p.z, p.yaw); v.state = 'parked'; v.brake = 9; v.grip = .8; game.park = p; }
function parkNow() { if (game.phase !== 'drive') return; game.parking = true; UI.phase(); }
function enterCrash() { const v = game.player; v.state = 'parked'; v.brake = 9; v.grip = .8; v.drive = 0; v.steer = 0; if (!game.park || game.phase === 'drive') { const f = V3(0, 0, -1).applyQuaternion(v.q); game.park = { x: v.pos.x, z: v.pos.z, yaw: Math.atan2(-f.x, -f.z) }; } game.phase = 'crash'; game.parking = false; if (game.park.x < -3) game.park = { x: -1.6, z: 0, yaw: -Math.PI / 2 }; pileBounds(); const d = v.pos.z - cctv.z; if (d < 18 || d > 60) cutTo(v.pos.z - 33); cam.mode = 'cctv'; cam.blend = 1; game.traffic = true; UI.phase(); }
function restartCrash() { if (JUMP) return startJump(J.user); if (game.tripOn) return startTrip(); if (FX || !game.park) return startDrive(); clearAll(); resetScore(); game.session++; store.set('session', game.session); placeParked(game.park); game.phase = 'crash'; pileBounds(); const d = game.park.z - cctv.z; if (d < 18 || d > 60) cctv.z = game.park.z - 33; game.traffic = true; fillRoad(); UI.phase(); }
function resetVehicle() { game.tripOn ? startTrip() : startDrive('left'); }
function toggleTraffic(on = !game.traffic) {
  if (game.phase !== 'crash' || game.over && on) return; game.traffic = on; if (on) { game.nextT = 0; for (const v of vehicles) v.halt = false; } else for (const v of [...vehicles]) if (v.state === 'incoming' && !v.isTrailer) { v.halt = true; } UI.hud();
}

/* the road is busy from the first second: both lanes keep moving whether or not anything is in the way */
function updateTraffic(dt) {
  if (JUMP) return;
  if (game.phase !== 'crash' && game.phase !== 'drive' && game.phase !== 'trip') return; if (game.phase === 'crash') pileBounds(); else if (game.phase === 'trip') { const z = game.player.pos.z; pile.c.set(0, 1, z); pile.r = 5; pile.maxZ = z + 2; pile.minZ = z - 2; } else { pile.c.set(0, 1, 0); pile.r = 5; pile.maxZ = 2; pile.minZ = -2; }
  if (game.queue.length < 4) game.queue.push(...makeQueue(12, game.spawned));
  const inc = vehicles.filter(v => v.state === 'incoming' && !v.isTrailer); if (game.traffic && farCars.length < 34 && simT > game.nextT) spawnNext(); updateFar(dt); for (const v of inc) driveAI(v, dt); if (game.phase !== 'crash') return;
  const off = pile.c.z - cctv.z; if (!FX && cam.mode === 'cctv' && (off < 12 || off > 78)) { if ((game.offT = (game.offT || 0) + dt) > 2.5) { game.offT = 0; cutTo(pile.c.z - 34); } } else game.offT = 0;
  if ((game.swT = (game.swT || 0) + dt) > .4) { game.swT = 0; sweep(); }
}
/* Far traffic. A vehicle is born past the point where the road meets the sky and drives the whole way in as a few plain boxes;
   when it is close enough to matter the full model with physics takes over at the same spot and speed. Leaving traffic does the reverse. */
const FAR = { born: 1230, near: 340 }, farCars = [], farBox = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ roughness: .55, metalness: .15 }), 420); farBox.count = 0; farBox.frustumCulled = false; scene.add(farBox);
const CONT = [0xa8321f, 0x1d4f86, 0x2c6b4a], SHAPE = {
  cng: [[1.3, .7, 2.5, 0, .65, 1.25, 'c'], [1.25, .6, 1.9, 0, 1.25, 1.4, 0x16201a], [1.3, .12, 2, 0, 1.64, 1.4, 'c']],                                       // w h l x y z colour ('c' = paint), z runs backwards from the nose
  car: [[1.8, .62, 4.5, 0, .62, 2.25, 'c'], [1.5, .5, 2.2, 0, 1.15, 2.5, 0x14181a], [1.45, .06, 1.6, 0, 1.42, 2.5, 'c'], [1.7, .4, 3.4, 0, .3, 2.25, 0x0c0c0c]],
  suv: [[1.92, .75, 4.8, 0, .8, 2.4, 'c'], [1.65, .55, 3, 0, 1.42, 2.8, 0x14181a], [1.6, .08, 2.8, 0, 1.75, 2.8, 'c'], [1.8, .5, 3.7, 0, .38, 2.4, 0x0c0c0c]],
  truck: [[2.4, 2.2, 2, 0, 1.9, 1, 'c'], [2.1, .8, .1, 0, 2.35, 0, 0x14181a], [2.45, 1.6, 6, 0, 2, 5.3, 0xa8602a], [2.1, .7, 7.6, 0, .55, 4.2, 0x100f0e], [2.4, .5, 1, 0, 3.2, 1.3, 0xb0402a]],
  dump: [[2.4, 2.1, 2, 0, 1.9, 1, 'c'], [2.1, .8, .1, 0, 2.35, 0, 0x14181a], [2.5, 1.5, 6, 0, 2.05, 5.2, 0x4c5357], [2.2, .5, 5.4, 0, 2.9, 5.2, 0xb59a62], [2.1, .7, 7.6, 0, .55, 4.2, 0x100f0e]],
  bus: [[2.5, 1.2, 11.4, 0, 1.0, 5.7, 'b'], [2.4, 1.1, 11.2, 0, 2.1, 5.7, 0x1b2226], [2.5, .6, 11.4, 0, 2.95, 5.7, 0xdedcd4], [2.2, .4, 8, 0, .3, 5.7, 0x0c0c0c]],
  rig: [[2.5, 2.8, 2.4, 0, 2.1, 1.2, 'c'], [2.2, .9, .1, 0, 2.6, 0, 0x14181a], [2.46, 2.62, 12.2, 0, 2.67, 9, 't'], [2.1, .9, 14.5, 0, .55, 7.6, 0x100f0e]]
}, SHAPEOF = { micro: 'suv', hyper: 'car', muscle: 'car', coupe: 'car', hatch: 'car', jeep: 'suv', ambulance: 'suv', taxi: 'car', cng: 'cng', sedan: 'car', sports: 'car', suv: 'suv', pickup: 'suv', truck: 'truck', dump: 'dump', bus: 'bus', container: 'rig', tanker: 'rig', monster: 'suv', fire: 'truck', sbus: 'bus', police: 'car', tipper: 'dump' };
function farSpawn(z, dir, it = game.queue.shift(), k, col, out = false) { const T = TRAFFIC[it.k], shape = SHAPEOF[it.k]; it.col = col || pick(MODELS[T.body].colors); farCars.push({ it, dir, z, x: dir * ROAD.lane, k: k || rnd(...T.kmh) / 3.6, v: 0, out, shape, l: SHAPE[shape].reduce((m, b) => Math.max(m, b[5] + b[2] / 2), 0), paint: PAINTS[it.col] ?? 0xffffff, tag: it.k === 'tanker' ? 0xd5dadb : it.k === 'container' ? CONT[it.v % 3] : it.v % 2 ? 0x0c6b58 : 0xc3121f }); const c = farCars[farCars.length - 1]; c.v = c.k; return c; }
function fillRoad() { farCars.length = 0; for (const [z, dir] of [[95, -1], [215, -1], [330, -1], [70, 1], [190, 1]]) placeRig(game.queue.shift(), z, dir); for (const dir of [-1, 1]) for (let d = 420; d < FAR.born; d += rnd(80, 150)) { if (game.queue.length < 4) game.queue.push(...makeQueue(12, 20)); if (dir < 0 || d < 700) farSpawn(-dir * d, dir); } for (let d = 420; d < FAR.born; d += rnd(110, 190)) { if (game.queue.length < 4) game.queue.push(...makeQueue(12, 20)); farSpawn(d, 1, undefined, undefined, undefined, true); } game.nextT = simT + 1; }
const FC = new THREE.Color(), FM = new THREE.Matrix4(), FQ = new THREE.Quaternion();
function updateFar(dt) {
  const go = game.traffic ? 1 : 0; game.flow = lerp(game.flow ?? 1, go, 1 - Math.exp(-dt * .9));
  for (let i = farCars.length; i--;) { const c = farCars[i]; let want = c.k; for (const o of farCars) { if (o === c || o.dir !== c.dir || o.out !== c.out) continue; const g = (o.z - c.z) * c.dir; if (g > 0 && g < 60) want = Math.min(want, o.v * clamp((g - 20) / 30, .2, 1)); } c.v += (want - c.v) * Math.min(1, dt * 1.5); c.z += c.dir * c.v * dt * (c.out ? 1 : game.flow);
    if (c.out) { if (Math.abs(c.z - pile.c.z) > FAR.born + 60) farCars.splice(i, 1); continue; }
    const d = c.dir < 0 ? c.z - pile.maxZ : pile.minZ - c.z; if ((RAIL || BRIDGE && !br.broken || RIVER) && d < FAR.near + 40 && vehicles.filter(v => (v.state === 'parked' || RIVER && v.state === 'incoming' && v.speed < 3) && v.dir === c.dir && !v.isTrailer).length > 4) { c.v = Math.min(c.v, Math.sqrt(9 * Math.max(0, d - 170))); continue; } if (d < FAR.near && go) { const blocked = vehicles.some(v => v.dir === c.dir && v.state === 'incoming' && !v.isTrailer && Math.abs(v.pos.z - c.z) < 34); if (d < 60) farCars.splice(i, 1); else if (!blocked && vehicles.filter(v => v.state === 'incoming' && !v.isTrailer).length < 11) { farCars.splice(i, 1); placeRig(c.it, c.z + (-c.dir) * getDef(TRAFFIC[c.it.k].body, c.it.col, TRAFFIC[c.it.k].body === 'truck' ? c.it.v % 4 : TRAFFIC[c.it.k].body === 'bus' ? c.it.v % 2 : 0).L / 2, c.dir, c.v, c.it.col); } else c.v = Math.min(c.v, 20); }
    if (Math.random() < dt * 2.2 && Math.abs(c.z - camera.position.z) < 750) puff({ x: c.x + rnd(-1.5, 1.5), y: .6, z: c.z - c.dir * c.l }, { x: rnd(-1, 1), y: 1, z: c.dir * 5 }, 2.5, 3, 2.6, COL.dust, .4); }
  let n = 0; for (const c of farCars) { FQ.setFromAxisAngle(TV.set(0, 1, 0), 0); for (const [w, h, l, x, y, z, col] of SHAPE[c.shape]) { if (n >= 420) break; if (c.it.k === 'tanker' && col === 't') { FM.makeScale(2.1, 2.1, 10.6); FM.setPosition(c.x, 2.45, c.z - c.dir * 9); } else { FM.makeScale(w, h, l); FM.setPosition(c.x + x, y, c.z - c.dir * z); } farBox.setMatrixAt(n, FM); farBox.setColorAt(n++, FC.set(col === 'c' ? c.paint : col === 't' || col === 'b' ? c.tag : col)); } } farBox.count = n; if (n) { farBox.instanceMatrix.needsUpdate = true; farBox.instanceColor.needsUpdate = true; }
}
/* keep the scene playable for as long as it runs: wrecks out of sight go first, then the oldest one under a cloud of dust */
const FR = new THREE.Frustum(), SPH = new THREE.Sphere();
function sweep() {
  for (const v of [...vehicles]) if (!isFinite(v.pos.x + v.pos.y + v.pos.z)) dropOne(v);
  const W = vehicles.filter(v => v.state === 'wreck' && !v.climb && !(v.burn && v.burn.t < v.burn.life - 6)); for (const v of W) if (Math.abs(v.pos.x) > (MOUNT ? 180 : 70) || Math.abs(v.pos.z - pile.c.z) > 150 || v.pos.y < (BRIDGE ? -34 : TERR ? -70 : TH?.water ? -14 : -3)) dropOne(v);
  if (TH?.water) spanSweep(W); if (TERR) return terrSweep(W); if (BRIDGE) { spanSweep(W); }
  if (HUMP) for (const dir of [-1, 1]) { const J = humpJam(dir).filter(v => simT - v.wt > 3.2 && !v.isTrailer || v.isTrailer && !v.link); if (J.length) { const v = J.sort((a, b) => a.wt - b.wt)[0]; for (let i = 0; i < 14; i++) { v.toWorld(WP.set(rnd(-1, 1) * v.d.W * .7, rnd(0, v.d.H), rnd(-.5, .5) * v.d.L), WP); puff(WP, { x: rnd(-1, 1), y: rnd(.4, 1.6), z: rnd(-1, 1) }, rnd(2.4, 3.8), 1.6, rnd(1.6, 3), COL.dust, .7); } dropOne(v); } }
  if (FX) { const old = W.filter(v => !v.dead && !v.up && simT - v.wt > (HUMP ? 4.5 : 9) && Math.abs(v.pos.x) < 5.6 && Math.abs(v.pos.z) < (HUMP ? 140 : BRIDGE ? 105 : 34) && v.pos.y > -3).sort((a, b) => a.wt - b.wt); if (old.length > (HUMP ? 1 : 2)) { const v = old[0]; for (let i = 0; i < 16; i++) { v.toWorld(WP.set(rnd(-1, 1) * v.d.W * .7, rnd(0, v.d.H), rnd(-.5, .5) * v.d.L), WP); puff(WP, { x: rnd(-1, 1), y: rnd(.4, 1.6), z: rnd(-1, 1) }, rnd(2.4, 3.8), 1.6, rnd(1.6, 3), COL.dust, .7); } dropOne(v); } }
  let n = W.filter(v => !v.dead).length - q.cap; if (n <= 0 || BRIDGE) return; FR.setFromProjectionMatrix(M4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); const seen = v => { SPH.center.copy(v.pos); SPH.radius = v.d.L / 2; return FR.intersectsSphere(SPH); };
  const L = W.filter(v => !v.dead && simT - v.wt > 6); for (const v of L.filter(v => !seen(v))) if (n-- > 0) dropOne(v);
  if (n > 0) { const v = L.filter(v => !v.dead && v !== game.player).sort((a, b) => (Math.abs(b.pos.z - pile.c.z) > 14) - (Math.abs(a.pos.z - pile.c.z) > 14) || a.wt - b.wt)[0]; if (v) { for (let i = 0; i < 16; i++) { v.toWorld(WP.set(rnd(-1, 1) * v.d.W * .7, rnd(0, v.d.H), rnd(-.5, .5) * v.d.L), WP); puff(WP, { x: rnd(-1, 1), y: rnd(.4, 1.6), z: rnd(-1, 1) }, rnd(2.4, 3.8), 1.6, rnd(1.6, 3), COL.dust, .7); } dropOne(v); } }
}
function dropOne(v) { if (v.dead) return; breakHitch(v); if (v.link) { breakHitch(v.link); v.link.link = null; } v.remove(); for (const o of vehicles) if (o.rb.isSleeping()) o.rb.wakeUp(); }
function aimX() { let b = null, bs = -9e9; for (const v of vehicles) if (isWreck(v) && Math.abs(v.pos.x) < 6.5 && Math.abs(v.pos.z - pile.c.z) < 16) { const s = v.m * .0001 - Math.abs(v.pos.x) * .3 + (v.state === 'parked' ? 9 : 0); if (s > bs) { bs = s; b = v; } } return b ? clamp(b.pos.x + (b.state === 'parked' ? 1.1 * -Math.sign(b.pos.x || -1) * (Math.abs(b.pos.x) > 2.6 ? 1 : 0) : 0), -4.2, 4.2) : 0; }
function spawnNext() { if (TERR && spawnTerr()) return;                                                   // new traffic starts beyond the horizon; only behind the fixed camera, out of sight, does it start close
  const it = game.queue[0]; if (BRIDGE && it.k !== 'tanker' && Math.random() < .3) it.k = pick(HEAVY); if (game.phase === 'trip') it.dir = Math.random() < .84 ? 1 : -1; else if (FX && Math.random() < .6 || HUMP || MOUNT) it.dir = MOUNT ? -1 : Math.random() < (HUMP ? .82 : .5) ? -1 : 1; if (game.phase === 'crash' && simT > (game.fuelT ??= simT + rnd(10, 30))) { game.fuelT = simT + rnd(80, 130); it.k = 'tanker'; } const dir = it.dir, hidden = dir > 0 && cam.mode === 'cctv';
  if (hidden) { const z = Math.min(pile.minZ, cctv.z) - 110; if ((RAIL || BRIDGE && !br.broken || RIVER) && vehicles.filter(v => (v.state === 'parked' || RIVER && v.state === 'incoming' && v.speed < 3) && v.dir === dir && !v.isTrailer).length > 4) { it.dir = -dir; game.nextT = simT + .5; return; } for (const v of vehicles) if (v.dir === dir && v.state === 'incoming' && Math.abs(v.pos.z - z) < 42 + v.d.L) { it.dir = -dir; game.nextT = simT + .25; return; } game.queue.shift(); placeRig(it, z, dir); }
  else { const z = pile.c.z - dir * FAR.born; if (farCars.some(c => !c.out && c.dir === dir && Math.abs(c.z - z) < 60)) { if (cam.mode !== 'cctv') it.dir = -dir; game.nextT = simT + .3; return; } game.queue.shift(); farSpawn(z, dir, it); }
  game.nextT = simT + set.gap * rnd(.7, 1.3);
}
function placeRig(it, z, dir, k0, col) {
  const T = TRAFFIC[it.k], lane = dir * ROAD.lane; let k = k0 || rnd(...T.kmh) / 3.6; if (!k0) for (const v of vehicles) if (v.dir === dir && v.state === 'incoming' && !v.isTrailer && (v.pos.z - z) * dir > 0) k = Math.min(k, v.cruise + Math.max(0, Math.abs(v.pos.z - z) - 40) * .06);
  const v = makeRig(it.k, lane, z, it.v, dir, col); v.item = it; v.cruise = k; v.ox = pick([-1, 1]) * rnd(.1, 1); v.lane = lane + rnd(-.25, .25); v.swerve = rnd(1.5, 2.3); v.aims = Math.random() < .7; v.evade = Math.random() < .4 ? rnd(.95, 1.75) : 0; ++game.spawned; for (const b of [v, v.link]) if (b) { b.state = 'incoming'; b.rb.setLinvel({ x: 0, y: 0, z: dir * k }, true); b.sync(); }
}
function driveAI(v, dt) {
  v.sync(); if (MOUNT) return mountDrive(v, dt); if (RIVER) return riverDrive(v, dt); const dir = v.dir, d = dir < 0 ? v.pos.z - v.d.L / 2 - pile.maxZ : pile.minZ - v.pos.z - v.d.L / 2, f = V3(0, 0, -1).applyQuaternion(v.q), tx = v.aims && !FX && game.phase === 'crash' && d > 0 && d < v.speed * v.swerve ? aimX() + v.ox * .6 : v.lane;
  const rd = game.phase === 'crash' && (HUMP ? humpGap(v) < v.speed * 2.4 : d > 0 && d < v.speed * 3.2) && (HUMP || BRIDGE ? HUMP || br.broken : RAIL && !careful() && railDanger(v)); if (v.dodge === undefined && v.evade && !BRIDGE && !HUMP && (!RAIL || rd && v.id % 2) && !v.halt && game.phase === 'crash' && d > 6 && d < v.speed * v.evade && Math.abs(v.pos.x) < 4) planDodge(v);
  if (v.dodge && Math.abs(v.pos.x) > 6.3) return loseControl(v);
  if (!v.halt && (v.dodge || d > 5 || d < -8)) { const dx = v.dodge ? clamp((v.dodge - v.pos.x) * 1.5, -11, 11) : clamp((tx - v.pos.x) * .9, -5, 5) / Math.max(v.speed, 8), n = Math.hypot(dx, 1), err = Math.atan2((f.x * dir - f.z * dx) / n, (f.x * dx + f.z * dir) / n); v.steer = lerp(v.steer, clamp(err * (v.dodge ? 1.3 : .9), v.dodge ? -.14 : -.07, v.dodge ? .14 : .07), .25); } else v.steer *= .9;
  v.drive = v.m * clamp((v.cruise - v.speed) * 1.2, -2, 3.2) * (v.link ? 1.9 : 1); v.brake = 0;
  /* emergency: flash the headlights, then stand on the brakes - too late at this speed */
  const pl = game.player, danger = game.phase === 'crash' ? FX ? rd : pile.r > 0 : pl && game.go && pl.pos.x > -8.5; const dd = HUMP ? humpGap(v) : d; v.flash = danger && !v.halt && dd > 0 && dd < v.speed * 3; if (v.flash) v.flashT = (v.flashT || 0) + dt;
  v.late ??= rnd(.5, .95); if (BRIDGE && !v.lt) { v.lt = 1; v.late = Math.random() < .25 ? 0 : v.late * .8; } const blocked = FX || v.aims || Math.abs(aimX() - v.lane) < 2.6; if (HUMP && !v.lt) { v.lt = 1; v.late *= .75; } if (danger && blocked && dd > 0 && dd < v.speed * v.late && !(v.dodge && v.id % 3) && (game.phase === 'crash' || pl.pos.x > -6.5)) { v.brake = 8; v.drive = 0; if (v.link) v.link.brake = 7; if (!v.braked) { v.braked = true; if (Math.random() < .5) snd.horn(v.pos); } } else if (v.link && !v.halt) v.link.brake = 0;
  const cz = (camera.position.z - v.pos.z) * dir; if (!v.horned && cz > 0 && cz < v.speed * .55) { v.horned = true; snd.whoosh(v.pos); if (Math.random() < .14) snd.horn(v.pos); }
  if (HUMP && !v.halt) humpDrive(v); if ((RAIL || BRIDGE) && !v.halt && railCare(v)) return; if (BRIDGE && br.broken && v.speed < .7 && !v.halt && simT - br.t0 > 14) { for (const b of [v, v.link]) if (b) { b.state = 'parked'; b.wt = simT; b.brake = 9; } return; }
  if (v.halt) { v.brake = 7.5; v.drive = 0; if (v.link) v.link.brake = 6; return; }
  if (tripping() && v.cap !== undefined && !game.trip.hit && v.speed > v.cap) { v.drive = 0; v.brake = clamp((v.speed - v.cap) * 2.5, 1, 9); if (v.link) v.link.brake = v.brake * .9; }
  if (d < -330 && !(cam.mode === 'cctv' && dir < 0) && !(game.phase === 'trip' && dir < 0)) { farSpawn(v.pos.z + dir * v.d.L / 2, dir, v.item, v.speed, v.color, true); return dropRig(v); }
  if (cam.mode === 'cctv' && dir < 0 && v.pos.z < cctv.z - 70 && d < -45 || v.speed < .8 && !v.halt && !(HUMP && humpJam(v.dir).length) && (v.stuck = (v.stuck || 0) + dt) > 3) dropRig(v);
}
/* trying to steer round the wreck: a few clip it, most run out of road */
function planDodge(v) {
  const side = Math.random() < .82 ? Math.sign(v.lane) : -Math.sign(v.lane), dir = v.dir; if (Math.random() < .28) { v.dodge = side * rnd(3.4, 4.9); return; }
  let best = null, bs = 9e9; for (const t of treeList) { if (t.down || Math.sign(t.x) !== side) continue; const a = (t.z - v.pos.z) * dir, w = Math.abs(t.x); if (a < 32 || a > 120 || w > 24) continue; const s = Math.abs(w / a - .17) * 60 + rnd(9); if (s < bs) { bs = s; best = t; } } v.dodge = best && Math.random() < .75 ? best.x + side * .6 : side * rnd(11, 19); v.tree = best;
}
function loseControl(v) {
  v.lost = true; for (const b of [v, v.link]) if (b) { b.state = 'wreck'; b.wt = simT; b.lost = true; b.drive = 0; b.brake = 4; b.grip = .55; b.flash = false; } v.steer = clamp(v.steer + rnd(-.1, .1), -.3, .3); const sd = Math.sign(v.pos.x), hv = v.d.heavy; if (Math.random() < (hv ? .55 : .4)) kickBody(v, (hv ? rnd(.7, 1.6) : rnd(1.2, 3)) * -sd * Math.sign(-v.dir || 1), 0, rnd(.2, .8) * sd * v.dir, 0); if (v.link) kickBody(v.link, rnd(.4, 1.1) * -sd * Math.sign(-v.dir || 1), 0, 0, 0);
  for (let i = 0; i < 12; i++) { v.toWorld(WP.set(rnd(-1.2, 1.2), .3, rnd(-.5, .5) * v.d.L), WP); puff(WP, { x: v.vel.x * .3 + rnd(-1, 1), y: rnd(1, 3), z: v.vel.z * .3 }, rnd(1.2, 2.2), 3, rnd(1.5, 3), COL.dust, .55); } game.combo = 0;
}
function dropRig(v) { const l = v.link; breakHitch(v); v.remove(); l?.remove(); }

/* first touch with the pile = one scored crash */
let slowUntil = 0;
function onHit(a, b, c, vr, n, J, tree, onTrain) {
  if (CHAL) chalHit(a, b, c, vr); else if (JUMP) jumpHit(a, b, c, vr); else if (tripping()) tripHit(a, b, c, vr);
  if (onTrain) trainHit(a || b, c, vr, n); if (HUMP) { if (a && !b || b && !a) humpLand(a || b, c, vr); else { for (const o of [a, b]) if (o.up && simT > o.up + .3) { o.up = 0; o.wet = simT; } if (a.state === 'incoming' && b.state === 'incoming' && vr > 4) { const ra = (a.pos.z - b.pos.z) * a.dir < 0, x = ra ? a : b, y = ra ? b : a; for (const o of [y, y.link]) if (o) { o.state = 'wreck'; o.wt = simT; o.drive = 0; } y.brake = 4; registerCrash(x, y, c, vr); } } }
  if (MOUNT && !(a && b) && vr > 5) { const v = a || b; if (v.fall && simT > (v.nx || 0)) { v.nx = simT + rnd(.35, .9); scatter(v, c, vr * 1.3); if (v.d.cargo) v.spillT ??= simT + .1; if (Math.random() < .3) detachWheel(v, Math.random() * v.wheels.length | 0, .8); if (Math.random() < .35) detachPart(v, pick(['bumpF', 'bumpR', 'mirL', 'mirR', 'rack']), .8); for (let i = 0; i < 7; i++) puff({ x: c.x + rnd(-1.5, 1.5), y: c.y + .2, z: c.z + rnd(-1.5, 1.5) }, { x: rnd(-2, 2), y: rnd(.6, 2.4), z: rnd(-2, 2) }, rnd(1, 2), rnd(2, 3.4), rnd(1.2, 2.6), COL.dust, rnd(.35, .65)); if (v.kind === 'tanker' && vr > 9) ignite(v.isTrailer ? v : v.link && !v.link.dead ? v.link : v); } }
  if (BRIDGE && c.y < -6 && vr > 7) { const v = a || b; if (v.fall && !v.landed) { v.landed = 1; scatter(v, c, vr * 1.2); if (v.d.cargo) v.spillT ??= simT + .08; if (v.kind === 'tanker') ignite(v.isTrailer ? v : v.link && !v.link.dead ? v.link : v); } }
  { const p = a?.plow && simT < a.plow.t ? a : b?.plow && simT < b.plow.t ? b : null, o = p === a ? b : a; if (p && o && o !== p.link) { o.pushT = simT + .5; if (o.state === 'parked') o.state = 'wreck'; } else if (a && b && (simT < (a.pushT || 0) || simT < (b.pushT || 0)) && isWreck(a) && isWreck(b)) a.pushT = b.pushT = Math.max(a.pushT || 0, b.pushT || 0) - .05; }
  { const v = a || b; if (tree && v.kind === 'tanker' && vr > 6) ignite(v.isTrailer ? v : v.link || v); if (tree && v.state === 'incoming') loseControl(v.isTrailer && v.link ? v.link : v); if (tree && vr > 9 && v.d.cargo) v.spillT ??= simT + .08; if (tree && vr > 12) scatter(v, c, vr * .6); }
  const sev = vr, hv = (a?.d.heavy || b?.d.heavy); const now = simT;
  const key = (a?.id ?? 's') + '-' + (b?.id ?? 's'); if ((onHit.last ||= new Map()).get(key) > now - .05) return; onHit.last.set(key, now); if (onHit.last.size > 300) onHit.last.clear();
  if (a && b) { const pl = a.state === 'player' ? a : b.state === 'player' ? b : null; if (pl && (pl === a ? b : a).state === 'incoming') enterCrash(); const x = a.state === 'incoming' ? a : b.state === 'incoming' ? b : null, y = x === a ? b : a; if (x && isWreck(y)) registerCrash(x, y, c, vr); else if (x && y.state === 'incoming') { /* two approaching vehicles brushed: both still head for the pile */ } }
  const vel = a ? a.vel : b.vel; fxHit(c, vel, sev, hv); replay.hit(c, vel, sev, hv); snd.hit(c, sev, hv); shake(c, sev * (hv ? 1.4 : .8));
  for (const v of [a, b]) if (v) { if (v.dv > 6 && v.smoke < 1) v.smoke = v.dv > 11 ? 2 : 1; if (v.joint && v.dv > 17 && !(v.plow && simT < v.plow.t)) breakHitch(v); if (v.link && v.isTrailer && v.dv > 15 && v.link.joint && !(v.plow && simT < v.plow.t)) breakHitch(v.link); }
  if (sev > 7 && Math.random() < .12) stain(c.x + rnd(-2, 2), c.z + rnd(-2, 2), rnd(2.5, 6));
}
function fxHit(c, vel, sev, hv) { const gy = BRIDGE || TERR ? Math.max(groundY(c.x, c.z), Math.min(c.y, 0) - 1) : 0; const k = clamp(sev / 16, .1, 1.2); if (sev > 2) sparks(c, vel, (k * 13) | 0, 5 + sev * .35); if (sev > 5 && Math.abs(c.x) > 4) for (let i = 0; i < 3; i++) puff({ x: c.x, y: gy + .4, z: c.z }, { x: vel.x * .3 + rnd(-3, 3), y: rnd(1, 3), z: vel.z * .3 + rnd(-3, 3) }, 1.6, 3.4, rnd(1.5, 3), COL.dust, .5 * k); if (sev > 4) { for (let i = 0; i < 2 + k * 2; i++) puff({ x: c.x + rnd(-1, 1), y: gy + rnd(.2, 1.4), z: c.z + rnd(-1, 1) }, { x: rnd(-3, 3) + vel.x * .25, y: rnd(.5, 2), z: rnd(-3, 3) + vel.z * .25 }, rnd(1, 2), rnd(1.5, 3), rnd(1, 2.4), Math.random() < .5 ? COL.dust : COL.grey, .32 * k); if (sev > 9 && Math.random() < .25) puff(c, { x: 0, y: 1, z: 0 }, 1.6, 7, .16, COL.flash, .7, 1); } }
function kickBody(v, roll, pitch, yaw, up) { const d = v.d, k = v.m / 12, f = V3(0, 0, 1).applyQuaternion(v.q), r = V3(1, 0, 0).applyQuaternion(v.q), a = f.multiplyScalar(roll * k * (d.H ** 2 + d.W ** 2 + 6)).addScaledVector(r, pitch * k * (d.H ** 2 + d.L ** 2)); a.y += yaw * k * (d.W ** 2 + d.L ** 2); v.kick = { t: .16, a, up: up * v.m }; }
/* a truck can ride up over a low wreck; it never goes higher than what it has climbed on */
function mount(v, y, delay) {
  const e = extents(y), top = e.cy + e.y; if (top > (v.d.heavy ? 2.1 : 1.3)) return false; v.climb = { t: 0, delay, dir: v.dir ?? -1, x: clamp(y.pos.x + rnd(-.8, .8), -4, 4), z: y.pos.z + (v.dir ?? -1) * rnd(0, 2), H: top, max: top + .1, w: { x: rnd(.05, .22), y: rnd(-.25, .25), z: rnd(-.3, .3) } }; return true;
}
/* torn metal, plastic and the odd engine thrown low along the road */
function scatter(v, c, vr) {
  const n = Math.round(clamp(vr / 5, 2, 8) * (q === Q.low ? .5 : 1)), col = PAINTS[v.color] ?? 0x777777, run = (v.dir || 0) * (v.cruise || 0);
  for (let i = 0; i < n && freeSlots.length > 14; i++) { const a = rnd(6.28), s = rnd(2, 9); new Debris(null, V3(c.x + rnd(-.8, .8), Math.max(groundY(c.x, c.z) + .4, c.y + rnd(-.3, .5)), c.z + rnd(-.8, .8)), new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd(6), rnd(6), rnd(6))), V3(Math.cos(a) * s, rnd(.5, 3.6), Math.sin(a) * s + run * rnd(.1, .5)), { x: rnd(-12, 12), y: rnd(-9, 9), z: rnd(-12, 12) }, null, 5, null, { kind: 'scrap', s: rnd(.6, 2.1), c: Math.random() < .6 ? col : pick(ITEMC.scrap) }); }
  if (vr > 24 && Math.random() < .22 && freeSlots.length > 14) new Debris(null, V3(c.x, .9, c.z), v.q, V3(rnd(-3, 3), rnd(.6, 1.8), run * rnd(.25, .5)), { x: rnd(-4, 4), y: rnd(-3, 3), z: 0 }, null, 190, null, { kind: 'engine', s: 1, c: 0xffffff });
}
function registerCrash(v, y, c, vr) {
  const main = v.isTrailer ? v.link : v, T = TRAFFIC[main.kind]; for (const b of [main, main.link]) if (b) { b.state = 'wreck'; b.wt = simT; b.drive = 0; b.brake = b.d.heavy ? 6 : 6.5; b.grip = .75; b.steer = clamp(b.steer + rnd(-.18, .18), -.4, .4); }
  if (y.state === 'parked') { y.state = 'wreck'; y.wt = simT; } y.brake = 6; y.grip = .8;
  const off = clamp((main.pos.x - y.pos.x) * .6 + rnd(-.5, .5), -1, 1) || .4, s = clamp(vr / 34, .4, 1.2), sg = Math.sign(off), hv = main.d.heavy;
  for (const b of [main, main.link]) if (b?.d.cargo && vr > 6 && (b === main || Math.random() < .6)) b.spillT ??= simT + rnd(.04, .2); if (y.d.cargo && vr > 9) y.spillT ??= simT + rnd(.02, .15);
  if (main.kind === 'tanker') ignite(main.link && !main.link.dead ? main.link : main); if (y.kind === 'tanker') ignite(y.isTrailer ? y : y.link?.dead === false || y.link && !y.link.dead ? y.link : y);
  scatter(main, c, vr); if (vr > 10) scatter(y, c, vr * .7);
  /* the blow lands off-centre: the lighter one is spun away and slews, the heavy one digs in, jackknifes or falls on its side */
  const yh = y.d.heavy; kickBody(y, (yh ? rnd(0, .5) : rnd(.4, 2.2)) * -sg * s, 0, (yh ? rnd(.1, .35) : rnd(1, 3)) * sg * s, yh ? 0 : rnd(.1, .8)); { const l = y.rb.linvel(), p = (yh ? rnd(.3, 1.6) : rnd(2, 6.5)) * -sg * s; y.rb.setLinvel({ x: l.x + p, y: l.y, z: l.z }, true); }
  /* loaded heavies carry the whole mess along */
  const full = hv && (main.kind === 'dump' || main.kind === 'container' || main.kind === 'truck' && main.id % 2) && Math.random() < .5 && (pile.c.z - (game.park?.z || 0)) * main.dir < 30 || (RAIL || BRIDGE) && Math.abs(main.pos.x) < 5 && Math.random() < (hv ? .9 : .5); if (full) { const T = rnd(2.4, 4.2); main.plow = { t: simT + T, T, v: main.cruise * rnd(.5, .72), dir: main.dir }; y.pushT = simT + .6; main.brake = 0; main.grip = .35; if (main.link) { main.link.plow = { ...main.plow }; main.link.brake = 0; main.link.grip = .35; } }
  const ride = !full && Math.random() < (hv ? .6 : .3) && mount(main, y, .06); if (!ride && !full) { const tip = Math.random() < (hv ? .4 : .45); kickBody(main, (tip ? (hv ? rnd(1.3, 2.1) : rnd(2, 4)) : rnd(-.3, .3)) * sg * s, 0, (hv ? rnd(.15, .55) : rnd(.6, 2)) * -sg * s, tip ? rnd(.1, .5) : 0); }
  if (main.link && !full && vr > 14 && Math.random() < .55) breakHitch(main); if (main.link && !full && Math.random() < .6) kickBody(main.link, rnd(.4, 1.5) * -sg, 0, rnd(.15, .5) * sg, 0);
  game.crashed++; game.combo++; game.maxCombo = Math.max(game.maxCombo, game.combo); game.lastCrashT = simT; const pts = 100 * Math.min(game.crashed, 20) + T.pts; addScore(pts); main.flipW = true; if (main.link) main.link.flipW = true; y.flipW = true;
  const major = main.d.heavy && vr > 11; if (set.autoReplay && major && game.crashed % 4 === 1) game.slowT = 1.15; navigator.vibrate?.(set.shake ? [60, 30, 90] : 0); UI.hud();
}
function addScore(n) { game.score += n; if (game.score > game.best) { game.best = game.score; store.set('best', game.best); } }
function checkFlips() { for (const v of vehicles) if (v.flipW && !v.flipped) { UPv.set(0, 1, 0).applyQuaternion(v.q); if (UPv.y < .3) { v.flipped = true; addScore(250); UI.hud(); } } }
function finish() { game.over = true; game.traffic = false; UI.end(); UI.hud(); }
function shake(p, s) { if (!set.shake) return; const d = camera.position.distanceTo(p); cam.shake = Math.min(1.2, Math.max(cam.shake, s / 16 / (1 + d / 22) * (cam.mode === 'cctv' ? .5 : 1))); }

/* player driving */
/* one press sends the car slowly up the track; it stops by itself across the road, or where a second press stops it */
function pressDrive() { const v = game.player; if (game.phase !== 'drive' || !v) return; if (!game.go) { game.go = true; UI.teach(false); } else if (v.pos.x > -6.2) game.stop = true; }
function drivePlayer(dt) {
  if (JUMP) return jumpStep(dt); if (tripping()) return tripStep(dt);
  const v = game.player; if (game.phase !== 'drive' || !v) return; const s = v.speed, f = V3(0, 0, -1).applyQuaternion(v.q), fs = v.vel.dot(f); v.drive = 0; v.brake = 0;
  const hz = clamp(-v.pos.z * .2, -.4, .4), n = Math.hypot(1, hz), err = Math.atan2((f.x * hz - f.z) / n, (f.x + f.z * hz) / n); v.steer = lerp(v.steer, clamp(err * 1.5, -.5, .5), 1 - Math.exp(-dt * 8));
  if (!game.go) { v.brake = 9; return; } if (v.pos.x > -1.7) game.stop = true;
  if (game.stop) { v.brake = 7; if (s < .25) enterCrash(); } else { v.drive = v.m * clamp((4.2 - fs) * 2.2, -3, 2.6); v.rb.wakeUp(); }
}

/* ambient cars on the far carriageway (visual only) */
const ambient = [];
function buildAmbient() { while (ambient.length > q.ambient) scene.remove(ambient.pop().g); while (ambient.length < q.ambient) { const nm = ['suv', 'bus', 'sedan', 'truck', 'pickup', 'dump', 'sedan'][ambient.length], d = getDef(nm, pick(MODELS[nm].colors), 1), g = new THREE.Group(); for (const p of Object.values(d.parts)) for (const m of p.meshes) { const o = new THREE.Mesh(m.geo, MAT[m.mat]); o.castShadow = m.mat !== 'glass' && m.mat !== 'light'; g.add(o); } g.rotation.y = Math.PI; g.position.set(4.7 + 3.75 * (ambient.length * 2 % 5) + .3, 0, -500 + ambient.length * 150); scene.add(g); ambient.push({ g, d, v: rnd(19, 27), spin: 0 }); } }
function updateAmbient(dt, z) { const hide = pile.c.x + pile.r > 2 && game.phase === 'crash' && vehicles.some(v => isWreck(v) && v.pos.x > 0); for (const a of ambient) { a.g.position.z += a.v * dt; a.spin -= a.v * dt; if (a.g.position.z > z + 620) a.g.position.z -= 1240; if (a.g.position.z < z - 620) a.g.position.z += 1240; a.g.visible = !hide; } }

/* ---- slow-motion replay: plays back recorded poses + damage from the viewer's own camera ---- */
const RN = 420;
const replay = {
  on: false, last: -99, pending: 0, t0: 0, fr: Array.from({ length: RN }, () => ({ t: -1, p: new Float32Array(SLOTS * 7), e: [] })), i: 0, hits: [],
  reset() { this.fr.forEach(f => { f.t = -1; f.e.length = 0; }); this.hits.length = 0; this.pending = 0; this.last = -99; },
  hit(c, vel, sev, hv) { this.hits.push({ t: simT, c: { x: c.x, y: c.y, z: c.z }, v: { x: vel.x, y: vel.y, z: vel.z }, sev, hv }); if (this.hits.length > 400) this.hits.splice(0, 200); },
  rec() { const f = this.fr[this.i = (this.i + 1) % RN]; f.t = simT; f.tr = train.on ? train.x : null; f.ts = train.s; let n = 0; const put = (o, x) => { const k = n * 7; f.p[k] = o.pos.x; f.p[k + 1] = o.pos.y; f.p[k + 2] = o.pos.z; f.p[k + 3] = o.q.x; f.p[k + 4] = o.q.y; f.p[k + 5] = o.q.z; f.p[k + 6] = o.q.w; f.e[n++] = x; }; for (const v of vehicles) { let pm = 0, i = 0, wm = 0; for (const p in v.pm) { if (v.pm[p][0]?.visible) pm |= 1 << i; i++; } v.wheels.forEach((w, j) => { if (w.on) wm |= 1 << j; }); put(v, { o: v, snap: v.snap, pm, wm, pane: v.paneRef, sp: v.wheels[0]?.spin || 0 }); } for (const d of debris) put(d, { o: d }); f.e.length = n; }
};
function startReplay(manual) {
  if (replay.on || game.phase !== 'crash') return; if (manual) replay.t0 = Math.max(game.lastCrashT - .6, 0); const F = replay.fr.filter(f => f.t >= replay.t0 && f.t >= 0).sort((a, b) => a.t - b.t); if (F.length < 12) { if (manual) UI.toast('No replay yet', 'Start the traffic first'); return; } const cut = manual ? game.lastCrashT + 2.4 : 1e9; replay.F = F.filter(f => f.t <= cut); if (replay.F.length < 12) return; replay.on = true; replay.last = simT; replay.pending = 0; replay.t = replay.F[0].t; replay.k = 0; replay.H = replay.hits.filter(h => h.t >= replay.t).sort((a, b) => a.t - b.t); replay.hi = 0; slowmo = .28; UI.replay(true);
}
function endReplay(quiet) { if (!replay.on) return; replay.on = false; slowmo = 1; for (const v of vehicles) { v.g.visible = true; let i = 0; for (const p in v.pm) { v.pm[p].forEach(o => o.visible = v.livePm ? !!(v.livePm & 1 << i) : o.visible); i++; } v.livePm = null; v.skin(); v.shown = null; v.glassUpdate(); } for (const d of debris) if (d.g) d.g.visible = true; UI.replay(false); }
function updateReplay(dt) {
  replay.t += dt * slowmo; const F = replay.F; while (replay.k < F.length - 2 && F[replay.k + 1].t < replay.t) replay.k++; while (replay.hi < replay.H.length && replay.H[replay.hi].t <= replay.t) { const h = replay.H[replay.hi++]; fxHit(h.c, h.v, h.sev, h.hv); snd.hit(h.c, h.sev, h.hv); shake(h.c, h.sev); }
  if (replay.t >= F[F.length - 1].t) return endReplay(); const A = F[replay.k], B = F[replay.k + 1], u = clamp((replay.t - A.t) / (B.t - A.t || 1), 0, 1), at = new Map(B.e.map((e, i) => [e.o, i])), seen = new Set(); if (RAIL) trainPose(A.tr !== null && B.tr !== null ? lerp(A.tr, B.tr, u) : 0, A.ts, A.tr !== null && B.tr !== null); Wn[0] = Wn[1] = Wn[2] = 0; itemsReset();
  A.e.forEach((e, i) => { const o = e.o; if (o.dead) return; const j = at.get(o); if (j === undefined) return; seen.add(o); const a = i * 7, b = j * 7, P = A.p, R = B.p; RP.set(lerp(P[a], R[b], u), lerp(P[a + 1], R[b + 1], u), lerp(P[a + 2], R[b + 2], u)); RQ.set(P[a + 3], P[a + 4], P[a + 5], P[a + 6]).slerp(RQ2.set(R[b + 3], R[b + 4], R[b + 5], R[b + 6]), u);
    if (e.snap) { if (!o.livePm) { let m = 0, n = 0; for (const p in o.pm) { if (o.pm[p][0]?.visible) m |= 1 << n; n++; } o.livePm = m; } let n = 0; for (const p in o.pm) { o.pm[p].forEach(x => x.visible = !!(e.pm & 1 << n)); n++; } if (o.shown !== e.snap) { o.skin(e.snap); o.shown = e.snap; } if (o.shownP !== e.pane) { o.glassUpdate(e.pane); o.shownP = e.pane; } poseVehicle(o, RP, RQ, e.wm, e.snap); } else if (o.wheel) wheelAt(o.wheel, RP, RQ); else if (o.item) itemAt(o.item, RP, RQ); else { o.g.position.copy(RP); o.g.quaternion.copy(RQ); o.g.visible = true; } });
  for (const v of vehicles) v.g.visible = seen.has(v); for (const d of debris) if (d.g) d.g.visible = seen.has(d); flushWheels();
}
const RP = V3(), RQ = new THREE.Quaternion(), RQ2 = new THREE.Quaternion(), Wn = [0, 0, 0], WQ = new THREE.Quaternion(), WQ2 = new THREE.Quaternion(), WP = V3(), EU = new THREE.Euler();

/* pose meshes */
function wheelAt(w, p, r) { const k = w.kind; if (Wn[k] < 230) WHEELS[k].setMatrixAt(Wn[k]++, M4.compose(p, r, S1.set(w.w, w.r, w.r))); }
function flushWheels() { WHEELS.forEach((m, k) => { m.count = Wn[k]; m.instanceMatrix.needsUpdate = true; }); itemsFlush(); }
function poseVehicle(v, p, r, mask, L) { v.g.quaternion.copy(r); v.g.position.set(0, -v.d.com, 0).applyQuaternion(r).add(p); v.wheels.forEach((w, i) => { if (mask !== undefined ? !(mask & 1 << i) : !w.on) return; v.latAt(w.x, w.r, w.z, tmp3, L); WP.set(w.x + tmp3[0] * .8 - Math.sign(w.x) * w.tx * .2, w.r + clamp(w.sus, -.1, .14) + tmp3[1] * .4 - v.d.com, w.z + tmp3[2] * .8).applyQuaternion(r).add(p); EU.set(-w.spin, w.steer ? -v.steer * w.steer + w.tz : w.tz * .4, w.tz * .7 * Math.sign(w.x), 'YZX'); wheelAt(w, WP, WQ.copy(r).multiply(WQ2.setFromEuler(EU))); }); }
let skinTurn = 0;
function poseLive() {
  Wn[0] = Wn[1] = Wn[2] = 0; itemsReset(); skinTurn++; const every = q === Q.low ? 3 : q === Q.medium ? 2 : 1;
  for (const v of vehicles) { v.sync(); if (v.dirty && (skinTurn + v.id) % every === 0) { v.dirty = false; v.snap = v.lat.slice(); v.skin(v.snap); } if (v.gDirty) { v.gDirty = false; v.paneRef = v.pane.slice(); v.glassUpdate(); } poseVehicle(v, v.pos, v.q); }
  for (const d of debris) { d.sync(); if (d.wheel) wheelAt(d.wheel, d.pos, d.q); else if (d.item) itemAt(d.item, d.pos, d.q); else { d.g.position.copy(d.pos); d.g.quaternion.copy(d.q); } }
  for (const a of ambient) if (a.g.visible) for (const w of a.d.wheels) wheelAt(w, WP.set(a.g.position.x - w.x, w.r, a.g.position.z - w.z), WQ.setFromEuler(EU.set(-a.spin / w.r * -1, 0, 0))); flushWheels();
}
/* fuel tanker: goes up the instant it is hit, then burns out over the next minute */
const fireL = new THREE.PointLight(0xff8a35, 0, 60, 1.6); scene.add(fireL);
function ignite(v) {
  if (v.burn || v.dead) return; v.burn = { t: 0, life: 55, char: 0 }; const c = v.toWorld(V3(0, 2.2, 0)).clone(); snd.boom(c); cam.shake = Math.max(cam.shake, .9); if (cam.mode === 'cctv') knock(pick([-1, 1]), .6, .9);
  for (let i = 0; i < 58; i++) { const a = rnd(6.28), u = rnd(.1, 1), s = rnd(3, 15); puff({ x: c.x + Math.cos(a) * u * 2.5, y: c.y + rnd(-1, 1.5), z: c.z + Math.sin(a) * u * 4.5 }, { x: Math.cos(a) * s * u, y: rnd(2, 12), z: Math.sin(a) * s * u }, rnd(2.4, 4.6), rnd(3, 6.5), rnd(.6, 1.6), COL.fire, .95, 1); }
  for (let i = 0; i < 26; i++) { const a = rnd(6.28); puff({ x: c.x + Math.cos(a) * 2, y: c.y + rnd(0, 3), z: c.z + Math.sin(a) * 3 }, { x: Math.cos(a) * rnd(1, 7), y: rnd(4, 10), z: Math.sin(a) * rnd(1, 7) }, rnd(2.5, 4), rnd(3, 5), rnd(3, 5.5), COL.black, .85); } sparks(c, V3(), 90, 20);
  for (const o of vehicles) { if (o === v) continue; const d = V3().copy(o.pos).sub(c), D = d.length(); if (D > 15) continue; d.normalize(); const k = o.m * (1 - D / 15) * (o.d.heavy ? 1.6 : 4); o.rb.applyImpulse({ x: d.x * k, y: k * .3, z: d.z * k }, true); } for (const o of debris) { const d = V3().copy(o.pos).sub(c), D = d.length(); if (D < 18) { const l = o.rb.linvel(), k = (1 - D / 18) * 17 / D; o.rb.setLinvel({ x: l.x + d.x * k, y: l.y + rnd(1.5, 5), z: l.z + d.z * k }, true); } }
  v.rb.applyImpulse({ x: 0, y: v.m * 1.4, z: 0 }, true); v.crush(V3(-1.2, 2, -2), V3(1.2, 3.6, 2), V3(0, 1, 0), .5); stain(c.x, c.z, 13); stain(c.x + 2, c.z - 3, 10); for (const p in v.pd) if (p !== 'body' && Math.random() < .7) detachPart(v, p, 1.5);
}
function burnStep(v, dt) {
  const b = v.burn; b.t += dt; const k = Math.min(1, b.t * 2) * smooth(b.life, b.life - 16, b.t); if (k <= 0) return; const K = q === Q.low ? .5 : 1, L = v.d.L; b.k = k; let n = dt * 7 * k * K; n = (n | 0) + (Math.random() < n % 1 ? 1 : 0);
  while (n--) { v.toWorld(WP.set(rnd(-1.1, 1.1), rnd(.8, 3.5), rnd(-.5, .5) * L), WP); const g = Math.random() < .3; if (g) { WP.x += rnd(-3, 3); WP.z += rnd(-3, 3); WP.y = groundY(WP.x, WP.z) + .25; } puff({ x: WP.x, y: Math.max(WP.y, groundY(WP.x, WP.z) + .25), z: WP.z }, { x: rnd(-.5, 1), y: rnd(2.6, 5.6) * (g ? .6 : 1), z: rnd(-.6, .6) }, rnd(1.7, 3.3) * (g ? .65 : 1), rnd(-.5, .6), rnd(.55, 1.15), COL.fire, .9 * k, 1); }
  if (Math.random() < dt * 30 * k) { v.toWorld(WP.set(rnd(-1, 1), 3.2, rnd(-.45, .45) * L), WP); ember(WP); }
  if (Math.random() < dt * 24 * k * K) { v.toWorld(WP.set(rnd(-.8, .8), 3.6, rnd(-.4, .4) * L), WP); puff({ x: WP.x, y: Math.max(WP.y, 1.5) + 1, z: WP.z }, { x: rnd(.4, 1.8), y: rnd(4, 6.5), z: rnd(-.5, .5) }, rnd(2, 3.2), rnd(2.3, 3.8), rnd(4.5, 7), COL.black, .62); }
  if ((b.char += dt) > .35 && b.t < 9) { b.char = 0; for (const { o, M } of v.meshes) { if (M.mat === 'glass' || M.mat === 'light') continue; const C = o.geometry.attributes.color, a = C.array; for (let i = 0; i < a.length; i++) a[i] *= .9; C.needsUpdate = true; } }
  fireL.position.copy(v.pos).setY(v.pos.y + 3.5); fireL.want = (150 + 50 * Math.sin(b.t * 23) * Math.sin(b.t * 9.7)) * k * (b.t < .5 ? 5 : 1);
}
let windT = 0;
function liveFx(dt) {
  for (const v of vehicles) { if (v.d.cargo && !v.spilled && isWreck(v)) { if (v.spillT && simT > v.spillT) spill(v); else { UPv.set(0, 1, 0).applyQuaternion(v.q); if (UPv.y < .5) spill(v); } } if (v.heapT && simT > v.heapT) { v.heapT = 0; if (heaps.length > 5) heaps.shift(); heaps.push({ x: v.pos.x + rnd(-1.5, 1.5), z: v.pos.z + rnd(-2, 2), s: rnd(1.3, 1.8), a: rnd(6), k: 0 }); } }
  updateHeaps(dt); fireL.want = 0; for (const v of vehicles) if (v.burn) burnStep(v, dt); fireL.intensity = lerp(fireL.intensity, fireL.want, .35); snd.burn = vehicles.find(v => v.burn && v.burn.t < v.burn.life - 4) || null;
  const K = (q === Q.low ? .45 : 1) * (RAIL ? .55 : BRIDGE ? .4 : TH?.dk || 1);
  for (const v of vehicles) { if (v.speed < 14 || v.climb || v.pos.y < -1 || TERR && offRoad(v.pos.x, v.pos.z) > 0 || v.pos.y > v.d.com + .6) continue; const h = v.d.heavy ? 1.35 : 1, near = camera.position.distanceTo(v.pos) < 170 ? 1 : .45; let n = dt * v.speed * .62 * K * near * h; n = (n | 0) + (Math.random() < n % 1 ? 1 : 0);
    while (n--) { const sd = pick([-1, 1]), edge = !TERR && Math.random() < .4; v.toWorld(WP.set(sd * v.d.W * (edge ? .8 : .42), .25, v.d.L * rnd(.3, .6)), WP); if (edge) WP.x = Math.sign(WP.x || 1) * Math.max(Math.abs(WP.x), 4.7); puff({ x: WP.x, y: .35, z: WP.z }, { x: sd * rnd(.4, 2.2), y: rnd(.5, 1.5) * h, z: v.vel.z * rnd(.12, .34) }, rnd(.8, 1.5) * h, rnd(2.2, 3.6) * h, rnd(1.7, 3.4), COL.dust, rnd(.34, .62)); } }
  if ((windT -= dt) < 0 && !BRIDGE && !TERR && !(TH && (TH.water || TH.dk))) { windT = .16 / K; const z = camera.position.z + rnd(5, 95), x = rnd(-22, 5); puff({ x, y: rnd(.1, .7), z }, { x: rnd(2.5, 5.5), y: rnd(0, .25), z: rnd(-1, 1) }, rnd(2.5, 5), rnd(1, 2), rnd(2.5, 4.5), COL.dust, rnd(.05, .11)); }
  for (const v of vehicles) {
    let sl = 0; for (const w of v.wheels) { if (w.on && w.slip && v.speed > 2.5) { sl++; WP.set(w.x, 0, w.z); v.toWorld(WP, WP); if (WP.y < .4 && WP.y > -1) { const dirt = TERR ? offRoad(WP.x, WP.z) > -.3 : Math.abs(WP.x) > 5.1; if (!dirt) skidMark(w, WP.x, WP.z); else { w.last = null; if (Math.random() < dt * 22) puff({ x: WP.x, y: .3, z: WP.z }, { x: v.vel.x * .35, y: rnd(.8, 2), z: v.vel.z * .35 }, rnd(1, 1.8), 2.6, rnd(1.4, 2.6), COL.dust, .42); } if (Math.random() < dt * 16) puff({ x: WP.x, y: .3, z: WP.z }, { x: v.vel.x * .3 + rnd(-.6, .6), y: .9, z: v.vel.z * .3 }, .8, 2.6, rnd(1.2, 2.2), COL.tyre, .34); } } else w.last = null; } v.slid = sl;
    if (v.smoke && isWreck(v)) { v.smokeT = (v.smokeT || 0) + dt; const life = v.smoke > 1 ? 45 : 22; if (v.smokeT < life && Math.random() < dt * (v.smoke > 1 ? 8 : 4.5) * (q === Q.low ? .5 : 1)) { v.toWorld(WP.set(rnd(-.5, .5), v.d.heavy ? 1.8 : .9, -v.d.L / 2 + .9), WP); puff(WP, { x: rnd(-.3, .3), y: rnd(1.4, 2.6), z: rnd(-.3, .3) }, rnd(.7, 1.2), rnd(1, 1.8), rnd(2.4, 4.5), v.smoke > 1 ? (Math.random() < .6 ? COL.black : COL.grey) : COL.white, v.smoke > 1 ? .5 : .26); if (v.smoke > 1 && v.smokeT > 1 && (v.id % 3 === 0)) for (let i = 0; i < 2; i++) puff({ x: WP.x + rnd(-.4, .4), y: WP.y - .1, z: WP.z + rnd(-.4, .4) }, { x: 0, y: rnd(1.4, 2.6), z: 0 }, rnd(.5, .9), .2, rnd(.35, .6), COL.fire, .5, 1); } }
    UPv.set(0, 1, 0).applyQuaternion(v.q); if (UPv.y < .6 && v.speed > 3 && Math.random() < dt * 22) { v.toWorld(WP.set(rnd(-1, 1), v.d.H * .6, rnd(-.4, .4) * v.d.L), WP); WP.y = .08; sparks(WP, v.vel, 4, 3); }
  }
}

/* ---- things hitting the fixed camera: a knock, a wobble on its bracket, then it settles back exactly where it was ---- */
const jolt = { x: 0, y: 0, r: 0, vx: 0, vy: 0, vr: 0, next: 0, item: null, hits: 0 };
function knock(sx, sy, k) { jolt.vx += sx * k; jolt.vy += sy * k; jolt.vr += -sx * k * .8 + rnd(-.3, .3) * k; jolt.hits++; snd.lens(k); navigator.vibrate?.(set.shake ? 70 : 0); }
function throwAtCamera() {                                                // bend the flight of one fresh piece so that it reaches the lens
  if (cam.mode !== 'cctv' || jolt.item || replay.on || simT < jolt.next) return; let best = null, bs = 9e9; for (const d of debris) { if (simT - d.born > .5 || simT - d.born < .04 || d.pos.y < .3) continue; const D = d.pos.distanceTo(camera.position); if (D < 16 || D > 62) continue; const s = Math.abs(D - 32) + (d.item ? 0 : d.wheel ? 3 : 9); if (s < bs) { bs = s; best = d; } } if (!best) return;
  const T = clamp(best.pos.distanceTo(camera.position) / 27, .75, 1.5), R = V3(1, 0, 0).applyQuaternion(camera.quaternion), F = V3(0, 0, -1).applyQuaternion(camera.quaternion), side = rnd(-.42, .42), to = V3().copy(camera.position).addScaledVector(F, .55).addScaledVector(R, side).add(V3(0, rnd(-.25, .12), 0)), v = to.sub(best.pos).multiplyScalar(1 / T); v.y += G * T / 2;
  best.rb.setLinearDamping(0); best.rb.setLinvel({ x: v.x, y: v.y, z: v.z }, true); for (let i = 0; i < best.rb.numColliders(); i++) best.rb.collider(i).setCollisionGroups(0x0004_0001); jolt.item = best; best.side = side; jolt.until = simT + T + .3; jolt.next = simT + rnd(14, 28);
}
function cameraHits(dt) {
  throwAtCamera(); const it = jolt.item;
  if (it) { if (it.dead || simT > jolt.until) jolt.item = null; else { const F = V3(0, 0, -1).applyQuaternion(camera.quaternion), to = V3().copy(it.pos).sub(camera.position); if (to.length() < 1.7 && to.dot(F) < 1.25) { const l = it.rb.linvel(); it.rb.setLinvel({ x: F.x * 4 - l.x * .1 + rnd(-1.5, 1.5), y: rnd(-1, 1.5), z: F.z * 4 - l.z * .1 + rnd(-1.5, 1.5) }, true); it.rb.setAngvel({ x: rnd(-9, 9), y: rnd(-9, 9), z: rnd(-9, 9) }, true); knock(Math.sign(it.side || 1), rnd(-.4, .9), it.item?.kind === 'melon' || it.item?.kind === 'carton' ? rnd(.9, 1.2) : rnd(1.25, 1.8)); for (let i = 0; i < 5; i++) puff({ x: it.pos.x, y: it.pos.y, z: it.pos.z }, { x: F.x * 2 + rnd(-1, 1), y: rnd(-.6, .6), z: F.z * 2 + rnd(-1, 1) }, .25, .9, .7, COL.dust, .3); jolt.item = null; } } }
  if (cam.mode === 'cctv' && simT > (jolt.big || 0)) for (const v of vehicles) if (v.speed > 4 && v.pos.distanceToSquared(camera.position) < (v.d.L * .45 + 1.5) ** 2) { jolt.big = simT + 9; knock(pick([-1, 1]), rnd(-.5, 1), 2.1); break; }
}
function joltStep(dt) { for (let k = Math.max(1, Math.ceil(dt / .008)), h = dt / k; k--;) { jolt.vx += (-190 * jolt.x - 7.5 * jolt.vx) * h; jolt.vy += (-240 * jolt.y - 8.5 * jolt.vy) * h; jolt.vr += (-165 * jolt.r - 6.5 * jolt.vr) * h; jolt.x += jolt.vx * h; jolt.y += jolt.vy * h; jolt.r += jolt.vr * h; } }

/* ---- cameras ---- */
function setCam(m) { if (cam.mode === m) return; cam.from.copy(camera.position); cam.fromQ.copy(camera.quaternion); cam.blend = 0; if (m === 'free') { const d = V3(0, 0, -1).applyQuaternion(camera.quaternion); cam.fpos = camera.position.clone(); cam.fy = Math.atan2(-d.x, -d.z); cam.fp = Math.asin(clamp(d.y, -1, 1)); cam.fzoom = camera.fov; } cam.mode = m; UI.cam(); }
const CP = V3(), CL = V3(), CQ = new THREE.Quaternion(), CM = new THREE.Matrix4();
function fitDist() { const vf = camera.fov * Math.PI / 360, hf = Math.atan(Math.tan(vf) * camera.aspect); return (cam.rad + 1.5) / Math.sin(Math.min(vf, hf)); }
function toDrone() { if (cam.mode !== 'cctv') return; cam.tgt.copy(pile.c); cam.rad = pile.r; const d = V3().copy(camera.position).sub(pile.c), L = d.length(); cam.yaw = Math.atan2(d.x, d.z); cam.pitch = clamp(Math.asin(d.y / L), .06, 1.5); const f0 = camera.fov; camera.fov = 55; cam.zoom = clamp(L / fitDist() * Math.tan(f0 * Math.PI / 360) / Math.tan(55 * Math.PI / 360), .3, 9); camera.fov = f0; setCam('drone'); }
function orbitDrag(dx, dy) { toDrone(); if (cam.mode === 'free') { cam.fy -= dx * .0042 * camera.fov / 55; cam.fp = clamp(cam.fp - dy * .0042 * camera.fov / 55, -1.5, 1.2); } else { cam.yaw -= dx * .006; cam.pitch = clamp(cam.pitch + dy * .005, .04, 1.54); cam.auto = false; UI.cam(); } }
function zoomBy(f) { toDrone(); if (cam.mode === 'free') cam.fzoom = clamp(cam.fzoom * f, 12, 80); else cam.zoom = clamp(cam.zoom * f, .22, 9); }
function updateCam(dt) {
  const v = game.player; let fov = 55;
  if (cam.mode === 'cctv') { const A = angle(); fov = camera.aspect > 1 ? 37 : A.fov || 56; const yaw = camera.aspect > 1 ? A.wide : A.yaw, p = Math.atan(A.p * Math.tan(fov * Math.PI / 360)); CP.set(A.x, A.y, cctv.z + A.dz); CL.set(-Math.sin(yaw), -Math.tan(p), Math.cos(yaw)).add(CP); }   // pole-top camera: dead still
  else if (cam.mode === 'trip' && (v || CHAL)) fov = CHAL ? chalCam(dt) : JUMP ? jumpCam(dt) : tripCam(dt);
  else if (cam.mode === 'chase' && v) { const f = V3(0, 0, -1).applyQuaternion(v.q), yaw = Math.atan2(-f.x, -f.z); let dy = yaw - (cam.cy ?? yaw); dy = Math.atan2(Math.sin(dy), Math.cos(dy)); cam.cy = (cam.cy ?? yaw) + dy * (1 - Math.exp(-dt * 4.5)); const s = v.speed; CP.set(Math.sin(cam.cy), 0, Math.cos(cam.cy)).multiplyScalar(6.1 + s * .035).add(v.pos); CP.y = 2.35; CL.copy(v.pos).add(V3(-Math.sin(cam.cy) * 5, .8, -Math.cos(cam.cy) * 5)); fov = 58 + s * .32; cam.shake = Math.max(cam.shake, smooth(35, 58, s) * .05); }
  else if (cam.mode === 'drone') { if (cam.auto) cam.yaw += dt * .14; const k = 1 - Math.exp(-dt * 1.7); cam.tgt.lerp(pile.c, k); cam.rad = lerp(cam.rad, pile.r, k); cam.yaw += (input.jx) * dt * 1.3; cam.pitch = clamp(cam.pitch + (input.up - input.down) * dt * .6, .04, 1.54); if (input.jy) zoomBy(1 + input.jy * dt * .9); const d = Math.max(4, fitDist() * cam.zoom); CP.set(Math.sin(cam.yaw) * Math.cos(cam.pitch), Math.sin(cam.pitch), Math.cos(cam.yaw) * Math.cos(cam.pitch)).multiplyScalar(d).add(cam.tgt); CP.y = Math.max(CP.y, .7); CL.copy(cam.tgt); cam.dist = d; }
  else if (cam.mode === 'free') { const sp = 9 + cam.fpos.y * .55, c = Math.cos(cam.fy), s = Math.sin(cam.fy); cam.fpos.x += (input.jx * c + input.jy * s) * sp * dt; cam.fpos.z += (-input.jx * s + input.jy * c) * sp * dt; cam.fpos.y = clamp(cam.fpos.y + (input.up - input.down) * sp * .7 * dt, .8, 420); CP.copy(cam.fpos); CL.set(-Math.sin(cam.fy) * Math.cos(cam.fp), Math.sin(cam.fp), -Math.cos(cam.fy) * Math.cos(cam.fp)).add(CP); fov = cam.fzoom; }
  else if (cam.mode === 'menu') { if (isToon() && game.player) pile.c.copy(game.player.pos); cam.yaw += dt * .05; const mr = Math.max(13, (game.player?.d.L || 0) * 1.7), mh = game.player?.d.heavy ? 2.4 : 0; CP.set(Math.sin(cam.yaw) * mr, 3.1 + mh + Math.sin(cam.yaw * .7) * 1.2, Math.cos(cam.yaw) * mr).add(pile.c); CL.copy(pile.c).setY((camera.aspect > 1 ? .9 : -1.6) + (isToon() && game.player ? game.player.pos.y - game.player.d.com : 0)); if (camera.aspect > 1) { CL.x -= Math.cos(cam.yaw) * 2.6; CL.z += Math.sin(cam.yaw) * 2.6; } fov = 42; }
  if (Math.abs(CP.x - CL.x) + Math.abs(CP.z - CL.z) < .01) CP.z += .02; CM.lookAt(CP, CL, V3(0, 1, 0)); CQ.setFromRotationMatrix(CM);
  if (cam.blend < 1) { cam.blend = Math.min(1, cam.blend + dt / 1.5); const t = smooth(0, 1, cam.blend); camera.position.lerpVectors(cam.from, CP, t); camera.quaternion.slerpQuaternions(cam.fromQ, CQ, t); } else { camera.position.copy(CP); camera.quaternion.copy(CQ); }
  joltStep(dt); if (cam.mode === 'cctv' && Math.abs(jolt.x) + Math.abs(jolt.y) + Math.abs(jolt.r) > .0002) { camera.rotateY(-jolt.x); camera.rotateX(jolt.y); camera.rotateZ(jolt.r * .6); }
  if (cam.shake > .003) { const s = cam.shake, t = performance.now() * .045; camera.position.x += Math.sin(t * 1.7) * s * .3; camera.position.y += Math.sin(t * 2.3 + 1) * s * .3; camera.rotateZ(Math.sin(t * 1.3) * s * .02); cam.shake *= Math.exp(-dt * 4.5); }
  const near = jolt.item || cam.mode === 'cctv' && jolt.next - simT > 7 && jolt.hits ? .2 : clamp(camera.position.y * .07, .25, 6); if (Math.abs(camera.fov - fov) > .02 || Math.abs(camera.near - near) > .05) { camera.fov = cam.cutNow ? fov : lerp(camera.fov, fov, 1 - Math.exp(-dt * (cam.mode === 'cctv' ? 1.2 : 6))); cam.cutNow = false; camera.near = near; camera.updateProjectionMatrix(); }
}
