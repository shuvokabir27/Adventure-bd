/* ===== 4. Physics: vehicles, progressive crush, detaching parts ===== */
const DT = 1 / 120, G = 9.81;
let world, events; const owner = new Map();                              // collider handle -> {v, box}
const vehicles = [], debris = []; const SLOTS = 220, freeSlots = []; for (let i = SLOTS; i--;) freeSlots.push(i);
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const GRP = { stat: 0x0001_ffff, car: 0x0002_ffff, deb: 0x0004_0003, load: 0x0008_000b };   // debris ignores debris

function buildPhysics() {
  world = new RAPIER.World({ x: 0, y: -G, z: 0 }); world.timestep = DT; world.integrationParameters.numSolverIterations = 6; events = new RAPIER.EventQueue(true);
  if (CHAL) return chalPhysics();
  const fix = (hx, hy, hz, x, y, z, f = .6) => world.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setTranslation(x, y, z).setFriction(f).setCollisionGroups(GRP.stat));
  const D = BANK.drop, W = BANK.foot - BANK.top, slab = (hx, hy, hz, x, y, z, q0) => world.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setTranslation(x, y, z).setRotation(q0).setFriction(.55).setCollisionGroups(GRP.stat)), tilt = (ax, a) => new THREE.Quaternion().setFromAxisAngle(V3(...ax), a);
  if (TERR) terrPhysics(); else if (BRIDGE) spanPhysics(); else { fix(3300, 5, 9000, 0, -5 - D, 0, .6); fix(BANK.top, 2, 9000, 0, -2, 0, .55); }
  const incl = (cx, cy0, cz, along, len, ang, ax, half) => { const q0 = tilt(ax, ang), n = V3(0, 1, 0).applyQuaternion(q0); return slab(ax[0] ? half : len / 2, 1, ax[0] ? len / 2 : half, cx - n.x, cy0 - n.y, cz - n.z, q0); };
  const L = Math.hypot(W, D), a = Math.atan2(D, W); if (!BRIDGE && !TERR) { incl(BANK.top + W / 2, -D / 2, 0, 0, L, -a, [0, 0, 1], 9000); incl(-BANK.top - W / 2, -D / 2, 0, 0, L, a, [0, 0, 1], 9000); }
  if (TH?.wall && !FX) TH.wall.forEach((h, i) => { if (!h) return; const s = i ? 1 : -1, w = h / .85, l = Math.hypot(w, h), a0 = Math.atan(.85); fix(120, 1, 9000, s * (BANK.top + 120), -1, 0); for (let c = -4; c <= 4; c++) { const half = i ? 300 : 279, zc = c * 600 + (i ? 0 : 300); incl(s * (9 + w / 2), h / 2, zc, 0, l, s * a0, [0, 0, 1], half); } });
  if (RAIL) { fix(3000, 1, BANK.top, 0, -1, 0); for (const s of [-1, 1]) incl(0, -D / 2, s * (BANK.top + W / 2), 0, L, s * a, [1, 0, 0], 3000); railPhysics(); }
  for (let c = -4; c <= 4; c++) { if (TERR && c) continue; const z = c * 600, Ls = Math.hypot(BANK.ts, D), as = Math.atan2(D, BANK.ts), R = BANK.t1 - BANK.t0; if (!FX) { fix((BANK.t0 - 6) / 2, 1, BANK.tw, -(BANK.t0 + 6) / 2, -1, z); incl(-BANK.t0 - R / 2, -D / 2, z, 0, Math.hypot(R, D), Math.atan2(D, R), [0, 0, 1], BANK.tw); for (const s of [-1, 1]) incl(-(BANK.t0 + 6) / 2, -D / 2, z + s * (BANK.tw + BANK.ts / 2), 0, Ls, s * as, [1, 0, 0], (BANK.t0 - 6) / 2); }
    if (TH && Math.abs(c) < 2) for (const [w, h, d, x, y, bz] of thCols) world.createCollider(RAPIER.ColliderDesc.cuboid(w / 2, h / 2, d / 2).setTranslation(x, y, z + bz).setFriction(.5).setCollisionGroups(GRP.stat));
    for (const T of TREES) { const t = { T, c, x: T.x, z: z + T.z }; t.col = world.createCollider(RAPIER.ColliderDesc.cylinder(2, .26 * T.s).setTranslation(T.x, groundY(T.x, T.z) + 1.9, t.z).setFriction(.5).setCollisionGroups(GRP.stat)); treeOf.set(t.col.handle, t); treeList.push(t); } }
  if (JUMP) { J.G = null; J.props = []; J.trees = []; J.cols = []; J.rows = []; J.v = null; jumpObstacle(JOBS[set.job] ? set.job : 'cont'); }
}

/* a trunk stops a car, but enough force tears the tree out of the ground */
const treeOf = new Map(), treeList = [], downed = [];
function fellTree(t, v) {
  if (t.down) return; t.down = true; treeOf.delete(t.col.handle); world.removeCollider(t.col, false); felled.add(t.c + ':' + t.T.k + ':' + t.T.i); chunks.forEach(dressTrees); if (freeSlots.length < 8) return;
  const s = t.T.s, y = groundY(t.x, t.z), g = new THREE.Group(), m = new THREE.Mesh(treeKinds[t.T.k].clone().translate(0, -2.4, 0), TH?.vcTrees ? vcMat : leafMat); m.scale.setScalar(s); m.castShadow = m.receiveShadow = true; m.geometry.computeBoundingSphere(); g.add(m); const d = V3(v.pv.x, 0, v.pv.z), sp = d.length(); d.normalize();
  const D = new Debris(g, V3(t.x, y + 2.4 * s, t.z), new THREE.Quaternion(), d.clone().multiplyScalar(Math.min(sp * .35, 7)).setY(.6), { x: d.z * 2.6, y: rnd(-.6, .6), z: -d.x * 2.6 }, [.9 * s, 4.6 * s, .9 * s], 260); D.tree = t; snd.play(pick(BUF.wood), D.pos, snd.dist(D.pos) * 1.1, .6);
  for (let i = 0; i < 9; i++) puff({ x: t.x + rnd(-1, 1), y: y + rnd(.2, 2), z: t.z + rnd(-1, 1) }, { x: rnd(-2, 2), y: rnd(.5, 2), z: rnd(-2, 2) }, rnd(1, 2), 2, rnd(1.4, 2.6), COL.dust, .5);
}
function replant() { if (!felled.size) return; felled.clear(); chunks.forEach(dressTrees); for (const t of treeList) if (t.down) { t.down = false; t.J = 0; t.col = world.createCollider(RAPIER.ColliderDesc.cylinder(2, .26 * t.T.s).setTranslation(t.x, groundY(t.x, t.z) + 1.9, t.z).setFriction(.5).setCollisionGroups(GRP.stat)); treeOf.set(t.col.handle, t); } }
let vid = 0;
class Vehicle {
  constructor(name, color, x, z, yaw = 0, variant = 0) {
    const d = this.d = getDef(name, color, variant); this.id = vid++; this.name = name; this.color = color; this.slot = freeSlots.pop() ?? 0; this.state = 'idle';
    this.rb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x, d.com, z).setRotation({ x: 0, y: Math.sin(yaw / 2), z: 0, w: Math.cos(yaw / 2) }).setAngularDamping(.25).setLinearDamping(.01));
    const m = d.mass, k = m / 12 * 1.05; this.m = m;
    this.rb.setAdditionalMassProperties(m, { x: 0, y: 0, z: 0 }, { x: k * (d.H ** 2 + d.L ** 2), y: k * (d.W ** 2 + d.L ** 2), z: k * (d.H ** 2 + d.W ** 2) * 1.15 }, { x: 0, y: 0, z: 0, w: 1 }, true);
    this.boxes = d.boxes.map(b => { const c = world.createCollider(RAPIER.ColliderDesc.cuboid((b[1] - b[0]) / 2, (b[3] - b[2]) / 2, (b[5] - b[4]) / 2).setTranslation((b[0] + b[1]) / 2, (b[2] + b[3]) / 2 - d.com, (b[4] + b[5]) / 2).setDensity(0).setFriction(.62).setRestitution(.02).setCollisionGroups(GRP.car).setActiveEvents(RAPIER.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(m * 14), this.rb); owner.set(c.handle, this); return { c, r: b }; });
    this.lat = new Float32Array(9 * d.lat.nz * 4);   /* xyz offset per node, then one crush amount per node */ this.snap = this.lat.slice(); this.dirty = false;
    this.wheels = d.wheels.map(w => ({ ...w, on: true, spin: 0, off: 0, sus: 0, tx: 0, tz: 0, last: null, dmg: 0 })); this.pd = {}; for (const p in d.parts) this.pd[p] = 0; this.pane = d.panes.map(() => 0); this.paneRef = this.pane.slice();
    this.steer = 0; this.drive = 0; this.brake = 0; this.grip = 1.05; this.f = 1; this.dv = 0; this.pv = V3(); this.pw = V3(); this.pos = V3(x, d.com, z); this.q = new THREE.Quaternion(); this.vel = V3(); this.hidden = 0; this.smoke = 0; this.build(); this.sync(); vehicles.push(this);
  }
  build() {
    this.g = new THREE.Group(); this.meshes = []; this.pm = {};
    for (const p of Object.values(this.d.parts)) { this.pm[p.name] = []; for (const M of p.meshes) {
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(M.rest.slice(), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(M.geo.attributes.normal.array.slice(), 3)); geo.setAttribute('color', new THREE.BufferAttribute(M.col.slice(), 3)); if (M.geo.attributes.uv) geo.setAttribute('uv', M.geo.attributes.uv); if (M.mat === 'paint' || M.mat === 'gfx') geo.setAttribute('dmg', new THREE.BufferAttribute(new Float32Array(M.n), 1)); geo.setIndex(M.geo.index); geo.boundingSphere = new THREE.Sphere(V3(0, this.d.H / 2, 0), this.d.L * .62 + 1);
      const o = new THREE.Mesh(geo, MAT[M.mat]); o.castShadow = M.mat !== 'glass' && M.mat !== 'light'; o.receiveShadow = M.mat !== 'glass'; if (M.mat === 'glass') o.renderOrder = 2; this.g.add(o); this.meshes.push({ o, M, part: p.name }); this.pm[p.name].push(o);
      if (M.mat === 'glass') { this.glass = o; const cg = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv']) cg.setAttribute(a, geo.attributes[a]); cg.setIndex([]); cg.boundingSphere = geo.boundingSphere; this.crackM = new THREE.Mesh(cg, MAT.crack); this.crackM.renderOrder = 3; this.crackM.visible = false; this.g.add(this.crackM); } } }
    scene.add(this.g);
  }
  sync() { const t = this.rb.translation(), r = this.rb.rotation(), v = this.rb.linvel(); this.pos.set(t.x, t.y, t.z); this.q.set(r.x, r.y, r.z, r.w); this.vel.set(v.x, v.y, v.z); }
  toLocal(p, o = V3()) { return o.copy(p).sub(this.pos).applyQuaternion(TQ.copy(this.q).conjugate()).add(TV.set(0, this.d.com, 0)); }
  toWorld(p, o = V3()) { return o.copy(p).sub(TV.set(0, this.d.com, 0)).applyQuaternion(this.q).add(this.pos); }
  get speed() { return this.vel.length(); }
  latAt(x, y, z, out, L = this.lat) {
    const la = this.d.lat, gx = clamp((x - la.x0) / la.sx, 0, 1.999), gy = clamp((y - la.y0) / la.sy, 0, 1.999), gz = clamp((z - la.z0) / la.sz, 0, la.nz - 1.001), ix = gx | 0, iy = gy | 0, iz = gz | 0, fx = gx - ix, fy = gy - iy, fz = gz - iz; out[0] = out[1] = out[2] = 0;
    for (let c = 0; c < 8; c++) { const w = (c & 1 ? fx : 1 - fx) * (c & 2 ? fy : 1 - fy) * (c & 4 ? fz : 1 - fz), k = (((iz + (c >> 2)) * 3 + iy + (c >> 1 & 1)) * 3 + ix + (c & 1)) * 3; out[0] += w * L[k]; out[1] += w * L[k + 1]; out[2] += w * L[k + 2]; } return out;
  }
  /* push lattice nodes inside the contact patch along dir; returns how much of the push was absorbed (0..1) */
  crush(mn, mx, dir, depth) {
    const la = this.d.lat, D = this.lat, R = this.d.heavy ? 1.0 : .85, maxC = [this.d.W * .8, this.d.H * .62, Math.min(this.d.L * (this.d.heavy ? .27 : .36), 3)]; let want = 0, got = 0;
    for (let iz = 0; iz < la.nz; iz++) for (let iy = 0; iy < 3; iy++) for (let ix = 0; ix < 3; ix++) {
      const k = ((iz * 3 + iy) * 3 + ix) * 3, x = la.x0 + ix * la.sx + D[k], y = la.y0 + iy * la.sy + D[k + 1], z = la.z0 + iz * la.sz + D[k + 2];
      const dx = Math.max(mn.x - x, 0, x - mx.x), dy = Math.max(mn.y - y, 0, y - mx.y) * .8, dz = Math.max(mn.z - z, 0, z - mx.z), w = 1 - Math.sqrt(dx * dx + dy * dy + dz * dz) / R; if (w <= 0) continue;
      const s = w * w * (3 - 2 * w) * depth * 1.15, jit = .8 + .4 * Math.sin(k * 12.9 + this.id * 7.7); want += s;
      D[9 * la.nz * 3 + k / 3] += s; const a = [D[k], D[k + 1], D[k + 2]]; for (let c = 0; c < 3; c++) D[k + c] = clamp(a[c] + dir.getComponent(c) * s * (c === 1 ? .8 : jit), -maxC[c], maxC[c]); got += Math.hypot(D[k] - a[0], D[k + 1] - a[1], D[k + 2] - a[2]);
    }
    const mg = la.sz * .34;                                                // folding: neighbours get shoved once a cell is fully compressed
    for (let iy = 0; iy < 3; iy++) for (let ix = 0; ix < 3; ix++) { const K = z => ((z * 3 + iy) * 3 + ix) * 3 + 2; if (dir.z > 0) { for (let z = 0; z < la.nz - 1; z++) { const g = la.sz + D[K(z + 1)] - D[K(z)]; if (g < mg) D[K(z + 1)] = Math.min(D[K(z + 1)] + mg - g, maxC[2]); } } else for (let z = la.nz - 1; z > 0; z--) { const g = la.sz + D[K(z)] - D[K(z - 1)]; if (g < mg) D[K(z - 1)] = Math.max(D[K(z - 1)] - mg + g, -maxC[2]); } }
    this.dirty = this.boxDirty = true; return want ? clamp(got / want, 0, 1) : 0;
  }
  /* the whole frame gives way: it folds around the blow like a banana and twists along its length */
  bend(z0, ax, ay, tw) {
    const la = this.d.lat, D = this.lat, L = this.d.L, cap = this.d.heavy ? 1.5 : .62, amt = Math.hypot(ax, ay) + Math.abs(tw) * .8, room = cap - (this.bent || 0); if (room <= 0 || amt < 1e-4) return; const k = Math.min(1, room / amt); this.bent = (this.bent || 0) + amt * k; const w = L * .33, g = []; let mean = 0;
    for (let iz = 0; iz < la.nz; iz++) { const u = (la.z0 + iz * la.sz - z0) / w, e = 1 / (1 + u * u); g.push(e); mean += e / la.nz; }
    for (let iz = 0; iz < la.nz; iz++) { const o = (g[iz] - mean) * 1.7 * k, th = tw * k * (la.z0 + iz * la.sz) / L; for (let iy = 0; iy < 3; iy++) for (let ix = 0; ix < 3; ix++) { const i = ((iz * 3 + iy) * 3 + ix) * 3, x = la.x0 + ix * la.sx, y = la.y0 + iy * la.sy - this.d.H * .4; D[i] += ax * o - y * th; D[i + 1] += ay * o + x * th; } }
    this.dirty = this.boxDirty = true;
  }
  refit() {                                                                // colliders follow the crushed shell
    this.boxDirty = false; const o = [0, 0, 0], com = this.d.com;
    for (const b of this.boxes) { const [x0, x1, y0, y1, z0, z1] = b.r, cx = (x0 + x1) / 2, cyy = (y0 + y1) / 2, cz = (z0 + z1) / 2, F = (x, y, z, k) => (this.latAt(x, y, z, o), o[k]);
      const a = [x0 + F(x0, cyy, cz, 0), x1 + F(x1, cyy, cz, 0), y0 + Math.max(-.35, F(cx, y0, cz, 1)), y1 + F(cx, y1, cz, 1), z0 + (F(cx, cyy, z0, 2) + F(x0, cyy, z0, 2) * .5 + F(x1, cyy, z0, 2) * .5) / 2, z1 + (F(cx, cyy, z1, 2) + F(x0, cyy, z1, 2) * .5 + F(x1, cyy, z1, 2) * .5) / 2];
      const h = [(a[1] - a[0]) / 2, (a[3] - a[2]) / 2, (a[5] - a[4]) / 2].map(v => Math.max(v, .07)); b.c.setHalfExtents({ x: h[0], y: h[1], z: h[2] }); b.c.setTranslationWrtParent({ x: (a[0] + a[1]) / 2, y: (a[2] + a[3]) / 2 - com, z: (a[4] + a[5]) / 2 }); }
  }
  /* write the lattice into the visible mesh */
  skin(L = this.lat) {
    const HB = 27 * this.d.lat.nz;
    for (const { o, M, part } of this.meshes) {
      if (!o.visible) continue; const P = o.geometry.attributes.position.array, C = o.geometry.attributes.color?.array, { rest, W, idx, nse, n, col } = M, metal = M.mat === 'paint' || M.mat === 'gfx', DM = o.geometry.attributes.dmg?.array;
      for (let i = 0; i < n; i++) {
        const b = idx[i] * 3, fx = W[i * 3], fy = W[i * 3 + 1], fz = W[i * 3 + 2], gx = 1 - fx, gy = 1 - fy, gz = 1 - fz, a = gx * gy * gz, c1 = fx * gy * gz, c2 = gx * fy * gz, c3 = fx * fy * gz, c4 = gx * gy * fz, c5 = fx * gy * fz, c6 = gx * fy * fz, c7 = fx * fy * fz;
        const dx = a * L[b] + c1 * L[b + 3] + c2 * L[b + 9] + c3 * L[b + 12] + c4 * L[b + 27] + c5 * L[b + 30] + c6 * L[b + 36] + c7 * L[b + 39], dy = a * L[b + 1] + c1 * L[b + 4] + c2 * L[b + 10] + c3 * L[b + 13] + c4 * L[b + 28] + c5 * L[b + 31] + c6 * L[b + 37] + c7 * L[b + 40], dz = a * L[b + 2] + c1 * L[b + 5] + c2 * L[b + 11] + c3 * L[b + 14] + c4 * L[b + 29] + c5 * L[b + 32] + c6 * L[b + 38] + c7 * L[b + 41];
        const h = HB + idx[i], e = Math.min(1.2, a * L[h] + c1 * L[h + 1] + c2 * L[h + 3] + c3 * L[h + 4] + c4 * L[h + 9] + c5 * L[h + 10] + c6 * L[h + 12] + c7 * L[h + 13]), k = Math.min(.2, e * .26), j = i * 3; P[j] = rest[j] + dx + nse[j] * k * .6; P[j + 1] = Math.max(-.45, rest[j + 1] + dy + nse[j + 1] * k * .6); P[j + 2] = rest[j + 2] + dz + nse[j + 2] * k * .6;
        if (DM) DM[i] = e;
      }
      const g = o.geometry; g.attributes.position.needsUpdate = true; if (DM) g.attributes.dmg.needsUpdate = true; g.computeVertexNormals();
    }
  }
  glassUpdate(st = this.pane) {
    if (!this.glass) return; const a = [], b = []; this.d.panes.forEach((p, i) => { if (st[i] === 0) a.push(...p.I); else if (st[i] === 1) b.push(...p.I); }); this.glass.geometry.setIndex(a.length ? a : [0, 0, 0]); this.crackM.geometry.setIndex(b.length ? b : [0, 0, 0]); this.crackM.visible = b.length > 0;
  }
  remove() { for (const b of this.boxes) owner.delete(b.c.handle); world.removeRigidBody(this.rb); scene.remove(this.g); this.meshes.forEach(m => m.o.geometry.dispose()); this.crackM?.geometry.dispose(); freeSlots.push(this.slot); const i = vehicles.indexOf(this); if (i >= 0) vehicles.splice(i, 1); this.dead = true; }
}
const TV = V3(), TQ = new THREE.Quaternion(), A1 = V3(), A2 = V3(), A3 = V3(), A4 = V3(), UPv = V3(), FWD = V3(), RGT = V3(), tmp3 = [0, 0, 0];

/* loose pieces */
class Debris {
  constructor(group, pos, q, vel, ang, size, mass, wheel, item) {
    this.item = item;
    this.g = group; this.slot = freeSlots.pop(); this.wheel = wheel; this.born = simT; if (group) scene.add(group);
    this.rb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(pos.x, Math.max(pos.y, groundY(pos.x, pos.z) + .15), pos.z).setRotation(q).setLinvel(vel.x, vel.y, vel.z).setAngvel(ang).setAngularDamping(.5).setLinearDamping(.08));
    const R = item && ITEMR[item.kind], S = item?.s, cd = item ? (R.box ? RAPIER.ColliderDesc.cuboid(R.box[0] * S, R.box[1] * S, R.box[2] * S) : R.cyl ? RAPIER.ColliderDesc.cylinder(R.cyl[1] * S, R.cyl[0] * S) : RAPIER.ColliderDesc.ball(R.ball * S)) : wheel ? RAPIER.ColliderDesc.cylinder(wheel.w / 2, wheel.r).setRotation({ x: 0, y: 0, z: Math.SQRT1_2, w: Math.SQRT1_2 }) : RAPIER.ColliderDesc.cuboid(Math.max(size[0] / 2, .03), Math.max(size[1] / 2, .03), Math.max(size[2] / 2, .03));
    world.createCollider(cd.setMass(mass).setFriction(wheel ? .7 : .5).setRestitution(wheel ? .45 : .22).setCollisionGroups(item ? GRP.load : GRP.deb), this.rb); this.pos = V3().copy(pos); this.q = new THREE.Quaternion().copy(q); this.sync(); debris.push(this);
    const same = debris.filter(d => !d.item === !item); if (same.length > (item ? q.cargo : q0debris())) (same.find(d => d.rb.isSleeping()) || same[0]).remove();
  }
  sync() { const t = this.rb.translation(), r = this.rb.rotation(); this.pos.set(t.x, t.y, t.z); this.q.set(r.x, r.y, r.z, r.w); }
  remove() { world.removeRigidBody(this.rb); if (this.g) { scene.remove(this.g); this.g.traverse(o => o.geometry?.dispose()); } freeSlots.push(this.slot); debris.splice(debris.indexOf(this), 1); this.dead = true; }
}
const q0debris = () => q.debris;
function pointVel(v, p, o) { return o.copy(p).sub(v.pos).cross(v.pwN).multiplyScalar(-1).add(v.pv); }

function detachPart(v, name, kick) {
  const P = v.d.parts[name]; if (!P || !v.pm[name][0]?.visible || freeSlots.length < 8) return; v.skin();
  const c = V3(...P.c); v.latAt(c.x, c.y, c.z, tmp3); c.x += tmp3[0]; c.y += tmp3[1]; c.z += tmp3[2]; const g = new THREE.Group();
  for (const o of v.pm[name]) { const n = new THREE.Mesh(o.geometry.clone().translate(-c.x, -c.y, -c.z), o.material); n.geometry.computeBoundingSphere(); n.castShadow = n.receiveShadow = true; g.add(n); o.visible = false; }
  const wp = v.toWorld(c), out = wp.clone().sub(v.pos).setY(0).normalize(), vel = v.vel.clone().multiplyScalar(rnd(.75, 1.15)).addScaledVector(out, rnd(1.5, 4.5) * kick).add(V3(rnd(-1.5, 1.5), rnd(.6, 3) * kick, rnd(-1.5, 1.5)));
  new Debris(g, wp, v.q, vel, { x: rnd(-7, 7), y: rnd(-5, 5), z: rnd(-7, 7) }, P.size, clamp(P.size[0] * P.size[1] * P.size[2] * 90, 4, 220));
}
function detachWheel(v, i, kick) {
  const w = v.wheels[i]; if (!w.on || freeSlots.length < 8) return; w.on = false; const p = v.toWorld(V3(w.x * 1.06, w.r, w.z)), out = V3(Math.sign(w.x), 0, 0).applyQuaternion(v.q), s = Math.max(v.speed, 5);
  new Debris(null, p, v.q, v.vel.clone().multiplyScalar(rnd(.8, 1.3)).addScaledVector(out, rnd(1.5, 5)).add(V3(0, rnd(1.5, 5) * kick, 0)), V3(-s / w.r, 0, 0).applyQuaternion(v.q), null, w.kind ? 90 : 24, { r: w.r, w: w.w, kind: w.kind }); stats.wheels++;
}

/* the load keeps going when the truck stops */
const heaps = [];
function spill(v) {
  if (v.spilled || !v.d.cargo) return; v.spilled = true; v.pm.cargo?.forEach(o => o.visible = false); const list = v.d.cargo.slice().sort(() => Math.random() - .5), n = Math.min(list.length, Math.max(6, Math.round(q.cargo * .42))), run = v.dir && !v.ran ? v.cruise || 0 : 0; v.ran = true;
  for (const c of list.slice(0, n)) { if (freeSlots.length < 10) break; v.latAt(c.x, c.y, c.z, tmp3); const p = v.toWorld(V3(c.x + tmp3[0], c.y + tmp3[1], c.z + tmp3[2])), k = rnd(.18, .62), vel = v.vel.clone().multiplyScalar(.8).add(V3(rnd(-3.6, 3.6), rnd(.4, 3.4), (v.dir || 0) * run * k + rnd(-2, 2))); if (c.back) vel.add(V3(0, 0, rnd(2, 7)).applyQuaternion(v.q)); new Debris(null, p, v.q, vel, { x: rnd(-6, 6), y: rnd(-5, 5), z: rnd(-6, 6) }, null, ITEMR[c.kind].m * c.s, null, c); }
  if (v.d.sand) { for (let i = 0; i < 26; i++) { v.toWorld(A1.set(rnd(-1, 1), rnd(2, 3), rnd(-1.4, 3.8)), A1); puff(A1, { x: rnd(-3, 3) + v.vel.x * .4, y: rnd(.5, 3.5), z: rnd(-3, 3) + (v.dir || 0) * run * .3 }, rnd(1.4, 2.6), 2.4, rnd(1.6, 3.4), COL.dust, .75); } v.heapT = simT + 1.6; }
  snd.cargo(v.pos, v.d.cargo[0].kind);
}

/* tyres and suspension on the flat road */
function tyres(v) {
  const rb = v.rb, d = v.d; if (rb.isSleeping()) return; v.sync(); const w = rb.angvel(); v.pw.set(w.x, w.y, w.z); v.pwN = v.pw; UPv.set(0, 1, 0).applyQuaternion(v.q); if (UPv.y < .35) return; cvY = v.pos.y; const n = v.wheels.length, ms = v.m / n, sag = d.heavy ? .09 : .075, k = ms * G / sag, c = 2 * .42 * Math.sqrt(k * ms);
  for (const wh of v.wheels) {
    if (!wh.on) continue; A1.set(wh.x, -d.com, wh.z).applyQuaternion(v.q); const gx = v.pos.x + A1.x, gz = v.pos.z + A1.z, h = A1.y + v.pos.y - groundY(gx, gz), comp = sag - h; wh.sus = clamp(-h, -.12, .16); if (comp <= 0) { wh.spin += wh.om * DT || 0; continue; }
    A2.copy(v.pw).cross(A1).add(v.vel); const jr = JUMP ? jumpSlope(gx, gz) : null; let N = k * comp * (comp > sag * 2.2 ? 2.2 : 1) - c * (jr ? A2.y - jr[0] * A2.x - jr[1] * A2.z : A2.y); if (N <= 0) continue; N = Math.min(N, ms * G * (v.jump ? 13 : 6));
    const st = wh.steer ? v.steer * wh.steer : 0; FWD.set(Math.sin(st), 0, -Math.cos(st)).applyQuaternion(v.q); FWD.y = 0; FWD.normalize(); RGT.set(-FWD.z, 0, FWD.x);
    const vl = A2.dot(FWD), vs = A2.dot(RGT), mu = v.grip * wx.grip * N * DT; let jl = v.drive / n * DT, js = -vs * ms * .42; if (v.brake > 0) jl = -clamp(vl * ms * .5, -v.brake * ms * DT, v.brake * ms * DT); if (wh.dmg > .5) jl -= clamp(vl * ms * .1, -ms * 2 * DT, ms * 2 * DT);
    const L = Math.hypot(jl, js), sl = L > mu ? mu / L : 1; jl *= sl; js *= sl; const lock = v.brake > 6 && Math.abs(vl) > 3; wh.slip = sl < .92 && (Math.abs(vs) > 1.2) || lock ? 1 : 0; wh.om = lock ? 0 : vl / wh.r; wh.spin += wh.om * DT;
    A3.copy(FWD).multiplyScalar(jl).addScaledVector(RGT, js); A3.y = 0; A4.copy(A1).add(v.pos); const roll = v.state === 'wreck' ? .15 : .6; A4.y += d.com * roll; rb.applyImpulseAtPoint(A3, A4, false); A4.copy(A1).add(v.pos); const ot = TERR && offRoad(gx, gz) > -.3, sz0 = jr ? jr[1] : ot ? clamp((groundY(gx, gz + .4) - groundY(gx, gz - .4)) / .8, -1.3, 1.3) : 0, sl0 = jr ? jr[0] : TERR ? ot ? clamp((groundY(gx + .4, gz) - groundY(gx - .4, gz)) / .8, -1.3, 1.3) : 0 : Math.abs(gx) > 6 && !(BRIDGE && Math.abs(gz) < BR.end) ? (groundY(gx + .3, gz) - groundY(gx - .3, gz)) / .6 : 0; rb.applyImpulseAtPoint({ x: -sl0 * N * DT, y: N * DT, z: -sz0 * N * DT }, A4, false);
  }
}

let simT = 0; const pairs = new Map(), stats = { wheels: 0 };
const nrm = V3(), pA = V3(), pB = V3(), mnW = V3(), mxW = V3(), dirL = V3(), mnL = V3(), mxL = V3();
function crushSide(v, pts, dirW, depth, sev) {
  dirL.copy(dirW).applyQuaternion(TQ.copy(v.q).conjugate()); mnL.set(9e9, 9e9, 9e9); mxL.set(-9e9, -9e9, -9e9); for (const p of pts) { v.toLocal(p, pA); mnL.min(pA); mxL.max(pA); }
  const r = v.crush(mnL, mxL, dirL, depth); { const zc = (mnL.z + mxL.z) / 2, h = v.d.heavy ? 1.35 : 1, sg = v.id % 2 ? 1 : -1, side = Math.hypot(dirL.x, dirL.y); if (side > .55) v.bend(clamp(zc, -v.d.L * .3, v.d.L * .3), dirL.x * depth * 1.15 * h, dirL.y * depth * 1.15 * h, depth * .16 * sg * h); else v.bend(v.d.L * .08 * sg, sg * depth * .42 * h, depth * .36 * h, depth * .14 * -sg * h); }
  const cx = (mnL.x + mxL.x) / 2, cyy = (mnL.y + mxL.y) / 2, cz = (mnL.z + mxL.z) / 2, dst = (x, y, z) => Math.hypot(Math.max(mnL.x - x, 0, x - mxL.x), Math.max(mnL.y - y, 0, y - mxL.y) * .7, Math.max(mnL.z - z, 0, z - mxL.z));
  for (const n in v.pd) { if (n === 'body') continue; if (n === 'cargo') { if (sev > 6 && depth > .01) v.spillT ??= simT + rnd(.02, .16); continue; } const P = v.d.parts[n], e = dst(...P.c); if (e < 1.7) v.pd[n] += depth * (1 - e / 1.7) * (sev > 9 ? 1.25 : 1); if (v.pd[n] > .12 + (v.id * 13 + n.length * 7) % 10 * .035) { v.pd[n] = -9e9; detachPart(v, n, clamp(sev / 14, .5, 1.5)); if (n === 'cdoor') v.spillT ??= simT + .1; } }
  v.wheels.forEach((w, i) => { if (!w.on) return; const e = dst(w.x, w.r, w.z); if (e < 1.1) { w.dmg += depth * (1 - e / 1.1); w.tz = clamp(w.dmg * .5, 0, .5) * (i % 2 ? 1 : -1); w.tx = clamp(w.dmg * .4, 0, .4); if (w.dmg > .3 + (v.id * 7 + i * 5) % 9 * .085) detachWheel(v, i, clamp(sev / 14, .5, 1.4)); } });
  v.d.panes.forEach((p, i) => { if (v.pane[i] > 1) return; const e = dst(...p.c); v.paneD ||= v.pane.map(() => 0); if (e < 2.6) v.paneD[i] += depth * (1 - e / 2.6) * 2; const was = v.pane[i], lam = p.name === 'wind' && v.id % 3, now = v.paneD[i] > (lam ? .5 : .09) ? 2 : lam && v.paneD[i] > .05 ? 1 : 0;   /* windscreens star first; side and rear glass is tempered and goes at once */ if (now > was) { v.pane[i] = now; v.gDirty = true; if (now === 2) shatter(v, p); } });
  return r;
}
const isStatic = v => !v;
function handlePairs(onHit) {
  pairs.clear();
  events.drainContactForceEvents(e => {
    const h1 = e.collider1(), h2 = e.collider2(), a = owner.get(h1), b = owner.get(h2); if (!a && !b || a === b) return; if (propOf.size && (!a || !b)) { const pr = propOf.get(a ? h2 : h1); if (pr) return propHit(pr, a || b); } if ((a && b) && (a.link === b)) return; const tr = !a || !b ? treeOf.get(a ? h2 : h1) : null, rl = RAIL && (!a || !b) && trainCol.has(a ? h2 : h1); const key = (rl ? 'R' : '') + (a ? a.id : tr ? 'T' + h1 : 'S') + '_' + (b ? b.id : tr ? 'T' + h2 : 'S'); let p = pairs.get(key); if (!p) pairs.set(key, p = { a, b, tree: tr, train: rl, J: 0, n: V3(), pts: [] }); p.J += e.totalForceMagnitude() * DT;
    const c1 = world.getCollider(h1), c2 = world.getCollider(h2); if (!c1 || !c2) return; world.contactPair(c1, c2, (m, fl) => { const n = m.normal(), s = fl ? -1 : 1, k = m.numSolverContacts(); p.n.x += n.x * s; p.n.y += n.y * s; p.n.z += n.z * s; for (let i = 0; i < k; i++) { const q2 = m.solverContactPoint(i); p.pts.push(V3(q2.x, q2.y, q2.z)); } });
  });
  for (const p of pairs.values()) {
    if (!p.pts.length || p.n.lengthSq() < 1e-6) continue; p.n.normalize(); const { a, b } = p, c = V3(); for (const x of p.pts) c.add(x); c.multiplyScalar(1 / p.pts.length); if (a) pointVel(a, c, pA); else pA.set(0, 0, 0); if (b) pointVel(b, c, pB); else pB.set(0, 0, 0); if (p.train) (a ? pB : pA).set(train.s * T_V, 0, 0); let vr = pA.sub(pB).dot(p.n); if (vr < 0) { vr = -vr; p.n.negate(); }  // n now points along a's closing motion
    if (vr < 1.1) continue; if ((!a || !b) && !p.tree && Math.abs(p.n.y) > .7 && vr < 3) continue;
    const sa = a ? a.d.stiff * (1 + a.hard) : 1e6, sb = b ? b.d.stiff * (1 + b.hard) : 1e6, Fc = 235e3 * Math.min(sa, sb) ** 1.5, J0 = Fc * DT, wa = a ? sb / (sa + sb) : 0, wb = b ? 1 - (a ? wa : 0) : 0, depth = Math.min(vr * DT, .3) * (p.J > J0 ? 1 : p.J / J0) * (p.train ? 1.7 : 1);
    let ra = 0, rb = 0; if (a) { ra = crushSide(a, p.pts, nrm.copy(p.n).negate(), depth * wa, vr); if (ra < .35) a.hard = Math.min(a.hard + .12, 14); } if (b) { rb = crushSide(b, p.pts, nrm.copy(p.n), depth * wb, vr); if (rb < .35) b.hard = Math.min(b.hard + .12, 14); }
    const give = Math.max(ra * wa, rb * wb) * 1.4, f = p.train ? Math.max(.4, Math.min(1, J0 / p.J)) : p.J > J0 && give > .3 ? J0 / p.J : 1; if (a) { a.f = Math.min(a.f, f); a.dv += p.J * f / a.m; } if (b) { b.f = Math.min(b.f, f); b.dv += p.J * f / b.m; } if (p.tree) { p.tree.J = (p.tree.J || 0) + p.J * f; if (p.tree.J > 15e3 * p.tree.T.s) downed.push([p.tree, a || b]); } onHit(a, b, c, vr, p.n, p.J * f, p.tree, p.train);
  }
}
Vehicle.prototype.hard = 0;
/* a fast vehicle rides up over the wreckage and comes down on top of it */
const HX = V3(), CC = V3();
function extents(v) { HX.set(v.d.W / 2, v.d.H / 2, v.d.L / 2); const m = M3.makeRotationFromQuaternion(v.q).elements; return { x: Math.abs(m[0]) * HX.x + Math.abs(m[4]) * HX.y + Math.abs(m[8]) * HX.z, y: Math.abs(m[1]) * HX.x + Math.abs(m[5]) * HX.y + Math.abs(m[9]) * HX.z, z: Math.abs(m[2]) * HX.x + Math.abs(m[6]) * HX.y + Math.abs(m[10]) * HX.z, cy: v.pos.y + m[5] * (v.d.H / 2 - v.d.com) }; }
const M3 = new THREE.Matrix4();
function heapTop(x, z, rx, rz, skip) { let top = 0; for (const o of vehicles) { if (o === skip || o.climb || o.state !== 'wreck' && o.state !== 'parked') continue; const e = extents(o); if (Math.abs(o.pos.x - x) < e.x * .8 + rx && Math.abs(o.pos.z - z) < e.z * .85 + rz) top = Math.max(top, e.cy + e.y); } return top; }
function climbStep(v) {
  const c = v.climb; c.t += DT; if (c.t < c.delay) return; v.sync(); const e = extents(v), low = e.cy - e.y, sd = c.dir, z1 = (c.z - v.pos.z) * sd, l = v.rb.linvel(); if (c.t > c.delay + 1.0 || z1 < 1.2 && low > c.H - .4 && c.t > c.delay + .25) { v.climb = null; v.wt = simT; v.rb.setLinvel({ x: l.x * .35, y: Math.min(l.y, 1), z: l.z * .3 }, true); return; }
  if ((c.n = (c.n || 0) + 1) % 6 === 1) c.H = Math.min(c.max, Math.max(heapTop((v.pos.x + c.x) / 2, (v.pos.z + c.z) / 2, e.x * .6, e.z * .5 + Math.abs(z1) / 2, v), .9)) + .25;
  const up = c.H - low, vy = up > 0 ? clamp(.8 + up * 2.2, .8, 3.2) : clamp(up * 4, -6, .2), open = smooth(1.5, .1, up), vz = sd * clamp(z1 * 2.2, -1, 13) * (.22 + .78 * open), vx = clamp((c.x - v.pos.x) * 2, -5, 5) * open, a = 60 * DT, m = (h, t) => h + clamp(t - h, -a, a); v.rb.setLinvel({ x: m(l.x, vx), y: m(l.y, vy), z: m(l.z, vz) }, true); const w = v.rb.angvel(); v.rb.setAngvel({ x: lerp(w.x, c.w.x, .06), y: lerp(w.y, c.w.y, .06), z: lerp(w.z, c.w.z, .06) }, true);
}
/* a loaded heavy does not stop: it bulldozes what it has hit down the road until its momentum is spent */
function plowStep(v, l, s) { const p = v.plow, u = (p.t - simT) / p.T, want = p.v * Math.pow(u, .6), dz = l.z * p.dir, a = clamp((want - dz) * 4, -4, 22); v.rb.setLinvel({ x: l.x * (1 - .5 * DT), y: l.y, z: l.z + p.dir * a * DT }, true); }
function physStep(onHit) {
  for (const v of vehicles) { if (v.climb) climbStep(v); if (v.kick && v.kick.t > 0) { const k = v.kick; k.t -= DT; const s = DT / .16; v.rb.applyTorqueImpulse({ x: k.a.x * s, y: k.a.y * s, z: k.a.z * s }, true); v.rb.applyImpulse({ x: 0, y: k.up * s, z: 0 }, true); } tyres(v); const l = v.rb.linvel(), w = v.rb.angvel(); v.pv.set(l.x, l.y, l.z); v.pw.set(w.x, w.y, w.z); v.pwN = v.pw; v.f = 1; }
  for (const v of vehicles) if (v.state === 'wreck' && !v.climb && simT > v.wt + .1 && !(v.fall && !v.wet)) { const l = v.rb.linvel(), s = Math.hypot(l.x, l.z); if (v.plow && simT < v.plow.t) { plowStep(v, l, s); continue; } if (s > .05 && !v.rb.isSleeping()) { const free = simT < (v.pushT || 0), k = Math.max(0, 1 - (free ? .8 : v.lost ? 1.5 + s * .16 : 2.6 + s * .55) * DT / s); v.rb.setLinvel({ x: l.x * k, y: l.y, z: l.z * k }, false); } }
  if (RAIL) trainStep(); world.step(events); if (RAIL) railDebris(); if (BRIDGE) spanStep(); if (RIVER || TH?.water) debrisWater(); simT += DT; handlePairs(onHit); while (downed.length) fellTree(...downed.pop());
  for (const v of vehicles) { if (v.f < 1) { const l = v.rb.linvel(), w = v.rb.angvel(), f = v.f; v.rb.setLinvel({ x: lerp(v.pv.x, l.x, f), y: lerp(v.pv.y, l.y, f), z: lerp(v.pv.z, l.z, f) }, true); v.rb.setAngvel({ x: lerp(v.pw.x, w.x, f), y: lerp(v.pw.y, w.y, f), z: lerp(v.pw.z, w.z, f) }, true); if (v.link && !v.link.dead) v.link.f = Math.min(v.link.f, f); } if (v.boxDirty) v.refit(); const w = v.rb.angvel(), m = Math.hypot(w.x, w.y, w.z); const wm = v.up ? 6 : v.d.heavy ? 2.3 : 4.6; if (m > wm) v.rb.setAngvel({ x: w.x * wm / m, y: w.y * wm / m, z: w.z * wm / m }, true); const l = v.rb.linvel(); const um = v.up ? 20 : v.burn && v.burn.t < .6 ? 4.5 : v.d.heavy ? 2.4 : 3.8; if (l.y > um) v.rb.setLinvel({ x: l.x, y: um, z: l.z }, true);   /* tonnes of steel do not float */ if (RAIL) railAfter(v); if (BRIDGE) spanAfter(v); if (HUMP) humpAfter(v); if (TERR) terrAfter(v); if (JUMP) jumpAfter(v); if (TH?.water) themeAfter(v); }
}
function makeRig(kind, x, z, variant, dir = -1, color) {                         // dir: -1 comes toward the camera side, +1 the other way
  const T = TRAFFIC[kind], col = color || pick(MODELS[T.body].colors), yaw = dir > 0 ? Math.PI : 0, v = new Vehicle(T.body, col, x, z, yaw, T.body === 'truck' ? variant % 4 : T.body === 'bus' ? variant % 2 : 0); v.kind = kind; v.dir = dir;
  if (T.trailer) { const vr = T.trailer === 'contTrailer' ? variant % 3 : 0, td = getDef(T.trailer, 'white', vr), h = v.d.hitch, k = td.hitch, t = new Vehicle(T.trailer, 'white', x, z - dir * (h[2] - k[2]), yaw, vr); const jd = RAPIER.JointData.spherical({ x: h[0], y: h[1] - v.d.com, z: h[2] }, { x: k[0], y: k[1] - td.com, z: k[2] }); v.joint = world.createImpulseJoint(jd, v.rb, t.rb, true); v.joint.setContactsEnabled(false); v.link = t; t.link = v; t.kind = kind; t.isTrailer = true; t.dir = dir; }
  return v;
}
function breakHitch(v) { if (v.joint) { world.removeImpulseJoint(v.joint, true); v.joint = null; } }
