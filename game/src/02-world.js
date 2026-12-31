/* ===== 2. World: sky, light, highway, scenery ===== */
const SUN = new THREE.Vector3(.60, .60, -.16).normalize();
const FOGC = new THREE.Color(0xbfc9cc);
scene.fog = new THREE.Fog(FOGC, 160, 4600);

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: SUN }, t: { value: 0 }, nt: { value: 0 }, cv: { value: 0 }, lf: { value: 0 }, fc: { value: new THREE.Color(0, 0, 0) }, dt: { value: new THREE.Vector3(1, 1, 1) }, tn: { value: 0 }, ta: { value: new THREE.Color(0, 0, 1) }, tb: { value: new THREE.Color(1, 1, 1) } },
  vertexShader: `varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
  fragmentShader: `precision highp float;varying vec3 d;uniform vec3 sun,fc,dt;uniform float t,nt,cv,lf,tn;uniform vec3 ta,tb;
  highp float h(highp vec2 p){highp vec3 q=fract(vec3(mod(p,512.).xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  highp float n(highp vec2 p){highp vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  highp float f(highp vec2 p){highp float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
  void main(){vec3 v=normalize(d);float y=max(v.y,0.);
   if(tn>.5){float s0=max(dot(v,normalize(vec3(sun.x,.22,.9))),0.);gl_FragColor=vec4(min(mix(tb,ta,smoothstep(0.,1.,pow(y,.62)*tn))+vec3(1.,.93,.72)*(pow(s0,14.)*.16+pow(s0,60.)*.16),1.),1.);return;}
   vec3 c=mix(vec3(.40,.60,.80),vec3(.07,.25,.62),pow(y,.45));
   float s=max(dot(v,sun),0.);c+=vec3(1.,.82,.55)*(pow(s,8.)*.16+pow(s,90.)*.4)+vec3(1.,.95,.85)*smoothstep(.9993,.9998,s)*9.;
   if(v.y>.015){vec2 p=v.xz/(v.y+.12)*1.25+t;float k=f(p*1.3);float m=smoothstep(.47,.78,k)*smoothstep(.015,.16,v.y);
    float l=f(p*1.3+sun.xz*.16);c=mix(c,mix(vec3(.60,.66,.72),vec3(1.15,1.12,1.06),clamp((k-l)*3.+.62,0.,1.)),m*.62*smoothstep(.7,.25,v.y));}
   c=mix(c,vec3(.42,.36,.25),smoothstep(0.,-.12,v.y));
   c*=dt;if(nt<.5&&fc.x>0.)c=mix(c,fc,smoothstep(.10,-.005,v.y)*.75);
   if(nt<.5&&cv>.5){vec2 p=v.xz/(max(v.y,0.)+.14)*1.1+t*2.;float k=f(p),j=f(p*2.3+k);c=mix(mix(vec3(.15,.18,.205),vec3(.50,.54,.57),clamp(k*.75+j*.45-.12,0.,1.)),fc,smoothstep(.30,.0,v.y));c+=vec3(.55,.62,.75)*lf*(.10+.5*k*k);}
   if(nt>.5){vec3 mo=normalize(vec3(-.34,.42,.84));c=mix(fc,vec3(.004,.008,.022),pow(y,.42));float cl=clamp(cv,0.,1.);
    vec2 sp=v.xz/(v.y+.35)*95.;vec2 ce=floor(sp);float st=h(ce+3.);vec2 so=fract(sp)-.5-(vec2(h(ce+9.),h(ce+17.))-.5)*.6;c+=vec3(.85,.92,1.)*step(.955,st)*smoothstep(.16,.0,length(so))*(st-.95)*14.*smoothstep(.02,.25,v.y)*(1.-cl);
    float md=max(dot(v,mo),0.);c+=vec3(.80,.88,1.)*(pow(md,220.)*.05+pow(md,14.)*.012+smoothstep(.99955,.99975,md)*1.3)*(1.-cl);
    if(v.y>.01){vec2 p=v.xz/(v.y+.12)*1.25+t;float k=f(p*1.1);c=mix(c,mix(vec3(.012,.017,.028),vec3(.045,.052,.065),k),smoothstep(mix(.55,.1,cl),mix(.85,.5,cl),k)*mix(.35,.9,cl)*smoothstep(.01,.2,v.y));c+=vec3(.55,.62,.80)*lf*(.12+.6*k*k)*smoothstep(-.05,.3,v.y);}
    c=mix(c,fc,clamp(smoothstep(.10,-.01,v.y)+(cv>1.2?smoothstep(.75,.12,v.y)*.92:0.),0.,1.));}
   gl_FragColor=vec4(c,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(10, 40, 24), skyMat); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
{ const p = new THREE.PMREMGenerator(renderer), s = new THREE.Scene(), m = sky.clone(); s.add(m); const fl = (g, c, side) => { const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, side: side ?? THREE.FrontSide, fog: false })); s.add(o); return o; }; fl(new THREE.CircleGeometry(60, 40).rotateX(-Math.PI / 2), 0x4a4642).position.y = -1.2; const er = seeded(3); for (let i = 0; i < 70; i++) { const a = i / 70 * 6.283, h = 2 + er() * 5; fl(new THREE.PlaneGeometry(4.6, h), er() > .5 ? 0xa07f4e : 0x7d6039, THREE.DoubleSide).position.set(Math.sin(a) * 42, h / 2 - 1.5, Math.cos(a) * 42); s.children[s.children.length - 1].lookAt(0, h / 2 - 1.5, 0); }
  const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; scene.environment = p.fromScene(s, 0, .1, 100).texture; renderer.toneMapping = tm; }
scene.environmentIntensity = .62;
const sunL = new THREE.DirectionalLight(0xfff0d8, 3.4); scene.add(sunL, sunL.target);
const hemi = new THREE.HemisphereLight(0xc8dcf0, 0x9a8258, .95); scene.add(hemi); const wetU = { value: 0 };
function setupShadow() {
  renderer.shadowMap.enabled = q.shadow > 0; sunL.castShadow = q.shadow > 0; if (!q.shadow) return;
  sunL.shadow.mapSize.set(q.shadow, q.shadow); sunL.shadow.map?.dispose(); sunL.shadow.map = null;
  const c = sunL.shadow.camera; c.left = c.bottom = -62; c.right = c.top = 62; c.near = 10; c.far = 420; c.updateProjectionMatrix();
  sunL.shadow.bias = -.0004; sunL.shadow.normalBias = .05;
}
const shadowAt = new THREE.Vector3();
function placeShadow(p, span = 62) {
  const step = span / 256; shadowAt.set(Math.round(p.x / step) * step, CHAL && CH[CHAL].toon ? Math.round(p.y) : 0, Math.round(p.z / step) * step);
  sunL.target.position.copy(shadowAt); sunL.position.copy(shadowAt).addScaledVector(SUN, 200);
  const c = sunL.shadow.camera; if (Math.abs(c.right - span) > 4) { c.left = c.bottom = -span; c.right = c.top = span; c.updateProjectionMatrix(); }
}

/* Two-lane desert road along z. Lane toward the camera (-z) at x = -LANE, away from it at x = +LANE. */
const ROAD = { half: 5.1, lane: 1.95, chunk: 600 };
/* The road sits on a bank: flat to 6.4 m, then a slope down 1.5 m. The dirt track meets it on a level causeway. Physics uses the same planes. */
const BANK = { top: 6.4, foot: 11.5, drop: 1.5, tw: 5.2, ts: 4, t0: 20, t1: 40 };
/* a hillside standing right beside the road; it opens where the side road comes in */
function wallY(x, z) { const h = TH.wall[x < 0 ? 0 : 1], a = Math.abs(x) - 9; if (a <= 0) return 0; const zl = z - Math.round(z / 600) * 600, k = x < 0 ? smooth(9, 25, Math.abs(zl)) : 1; return k * Math.min(h, a * .85) * (1 + .10 * smooth(2, 9, a) * Math.sin(zl * .1047 + a * .3) + .06 * smooth(2, 9, a) * Math.sin(zl * .2094 * 2 + 1)); }
function groundY(x, z) { if (CHAL) return chalY(x, z); if (JUMP) return -BANK.drop * clamp((Math.abs(x) - BANK.top) / (BANK.foot - BANK.top), 0, 1) + jumpY(x, z); if (TERR) return terrY(x, z); if (TH?.wall && TH.wall[x < 0 ? 0 : 1]) return wallY(x, z); if (BRIDGE && Math.abs(z) < BR.end) return riverY(x, z); const a = Math.abs(x), D = BANK.drop; let y = -D * clamp((a - BANK.top) / (BANK.foot - BANK.top), 0, 1); if (BRIDGE) return y; if (HUMP) return y + humpY(x, z); if (RAIL) return Math.max(y, -D * clamp((Math.abs(z) - BANK.top) / (BANK.foot - BANK.top), 0, 1)); if (x < 0 && a > BANK.top && a < BANK.t1) { const zz = Math.abs(z - Math.round(z / 600) * 600); if (zz < BANK.tw + BANK.ts) y = Math.max(y, -D * clamp((a - BANK.t0) / (BANK.t1 - BANK.t0), 0, 1) - Math.max(0, zz - BANK.tw) * D / BANK.ts); } return y; }
const chunkOf = z => Math.round(z / ROAD.chunk);

function noiseFill(g, w, h, amt, rs) {
  const d = g.getImageData(0, 0, w, h), a = d.data;
  for (let i = 0; i < a.length; i += 4) { const n = (rs() - .5) * amt; a[i] += n; a[i + 1] += n; a[i + 2] += n; }
  g.putImageData(d, 0, 0);
}
const detailT = tex(canvas(256, 256, (g, w, h) => {
  g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); const r = seeded(4);
  for (let i = 0; i < 7000; i++) { const v = 70 + r() * 120 | 0; g.fillStyle = `rgba(${v},${v},${v},.5)`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2); }
}), false);
function withDetail(m, scale, k, bump = 0, extra = '') {
  m.onBeforeCompile = s => {
    s.uniforms.dT = { value: detailT }; s.uniforms.uW = wetU;
    s.vertexShader = 'varying vec2 vWP;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vWP=(modelMatrix*vec4(transformed,1.)).xz;');
    s.fragmentShader = 'varying vec2 vWP;uniform sampler2D dT;uniform float uW;float dH,dP;\n' + s.fragmentShader.replace('#include <map_fragment>',
      `#include <map_fragment>\n dH=texture2D(dT,vWP*${scale.toFixed(3)}).r;float dM=texture2D(dT,vWP*${(scale * .137).toFixed(4)}+.3).r,dL=texture2D(dT,vWP*${(scale * .013).toFixed(5)}+.7).r;diffuseColor.rgb*=mix(1.,dH*dM*4.,${k.toFixed(2)});dP=smoothstep(.44,.56,dL+(dM-.5)*.25);diffuseColor.rgb*=mix(1.,.62-.22*dP,uW);${extra}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n roughnessFactor=mix(roughnessFactor,${scale > .4 ? 'mix(.42,.15,dP)' : '.72'},uW);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n {float h=dH*(1.-uW*.75)*${bump.toFixed(4)}*clamp(1.4-length(fwidth(vWP))*8.,0.,1.);vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition),R1=cross(dy,normal),R2=cross(normal,dx);float dt=dot(dx,R1);normal=normalize(abs(dt)*normal-sign(dt)*(dFdx(h)*R1+dFdy(h)*R2));}`);
  }; m.customProgramCacheKey = () => 'dt' + scale + k + bump + extra; return m;
}
const roadTex = tex(canvas(1024, 2048, (g, W, H) => {           // 10.2 m wide x 20.4 m long, 1 cm a pixel
  const r = seeded(11), m = W / 10.2, wrap = f => { for (const o of [-H, 0, H]) { g.save(); g.translate(0, o); f(); g.restore(); } };
  g.fillStyle = '#7b786a'; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 150; i++) { const x = r() * W, y = r() * H, a = 40 + r() * 170, b = 30 + r() * 220, t = r() * 3, c = `rgba(${r() > .5 ? '148,143,124' : '78,76,68'},${.05 + r() * .10})`; wrap(() => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, a, b, t, 0, 7); g.fill(); }); }
  for (const lane of [-1.95, 1.95]) { for (const o of [-.86, .86]) { const x = W / 2 + (lane + o) * m, gr = g.createLinearGradient(x - 46, 0, x + 46, 0); gr.addColorStop(0, 'rgba(60,58,53,0)'); gr.addColorStop(.5, 'rgba(60,58,53,.30)'); gr.addColorStop(1, 'rgba(60,58,53,0)'); g.fillStyle = gr; g.fillRect(x - 46, 0, 92, H); } const x = W / 2 + lane * m, gr = g.createLinearGradient(x - 34, 0, x + 34, 0); gr.addColorStop(0, 'rgba(38,36,33,0)'); gr.addColorStop(.5, 'rgba(38,36,33,.22)'); gr.addColorStop(1, 'rgba(38,36,33,0)'); g.fillStyle = gr; g.fillRect(x - 34, 0, 68, H); }
  noiseFill(g, W, H, 52, r);
  for (let i = 0; i < 15000; i++) { const v = r() > .55 ? 165 + r() * 50 : 48 + r() * 26; g.fillStyle = `rgba(${v | 0},${v * .97 | 0},${v * .88 | 0},.5)`; g.fillRect(r() * W, r() * H, 1 + r() * 2, 1 + r() * 2); }
  const crack = (x, y, dx, n, w, c) => { const p = [[x, y]]; for (let k = 0; k < n; k++) p.push([x += dx * 16 + (r() - .5) * 22, y += (1 - Math.abs(dx)) * 18 + (r() - .5) * 14]); wrap(() => { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = 'round'; g.beginPath(); p.forEach(([a, b], i) => i ? g.lineTo(a, b) : g.moveTo(a, b)); g.stroke(); }); };
  for (let i = 0; i < 8; i++) crack(r() * W, r() * H, (r() - .5) * .5, 22 + r() * 30, 1.6, 'rgba(35,33,30,.75)'); for (let i = 0; i < 5; i++) crack(60 + r() * 120, i * H / 5 + r() * 160, 1, 48, i % 2 ? 7 : 2, i % 2 ? 'rgba(34,33,32,.72)' : 'rgba(40,38,34,.7)'); for (let i = 0; i < 3; i++) crack(r() * W, r() * H, .1, 50, 8, 'rgba(36,35,34,.6)');
  const line = (x, w, c) => { g.fillStyle = c; g.fillRect(x, 0, w, H); const id = g.getImageData(Math.floor(x) - 2, 0, w + 4, H), d = id.data; for (let i = 0; i < d.length; i += 4) if (r() < .13) { const v = 98 + r() * 30; d[i] = v; d[i + 1] = v * .97; d[i + 2] = v * .87; } g.putImageData(id, Math.floor(x) - 2, 0); };
  line(W / 2 - 20, 12, '#d2a21c'); line(W / 2 + 8, 12, '#d2a21c'); line(W / 2 - 4.02 * m, 11, '#dcdad0'); line(W / 2 + 4.02 * m, 11, '#dcdad0');
  for (let i = 0; i < 2600; i++) { const e = r() < .5, d = Math.pow(r(), 2.6) * 120, s = 4 + r() * 24, x = e ? d : W - d, y = r() * H; g.fillStyle = `rgba(158,132,92,${.10 + r() * .26})`; g.beginPath(); g.ellipse(x, y, s * .45, s, 0, 0, 7); g.fill(); }
}));
const groundPx = (base, seed, stones, straw) => (g, W, H) => {
  const r = seeded(seed), wrap = (x, y, R, f) => { for (const a of [-W, 0, W]) for (const b of [-H, 0, H]) if (x + a > -R && x + a < W + R && y + b > -R && y + b < H + R) f(x + a, y + b); }; g.fillStyle = base; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 420; i++) { const x = r() * W, y = r() * H, R = 20 + Math.pow(r(), 2) * 150, c = r() > .5 ? '206,180,134' : '112,88,58', a = .05 + r() * .13; wrap(x, y, R, (X, Y) => { const q0 = g.createRadialGradient(X, Y, 0, X, Y, R); q0.addColorStop(0, `rgba(${c},${a})`); q0.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q0; g.fillRect(X - R, Y - R, R * 2, R * 2); }); }
  noiseFill(g, W, H, 46, r); for (let i = 0; i < stones; i++) { const x = r() * W, y = r() * H, s = .8 + Math.pow(r(), 5) * 7, v = 120 + r() * 90; g.fillStyle = 'rgba(50,36,22,.5)'; g.beginPath(); g.ellipse(x + s * .5, y + s * .6, s, s * .7, 0, 0, 7); g.fill(); g.fillStyle = `rgb(${v | 0},${v * .86 | 0},${v * .67 | 0})`; g.beginPath(); g.ellipse(x, y, s, s * .7, r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < straw; i++) { const x = r() * W, y = r() * H, a = r() * 6.28, l = 4 + r() * 15; g.strokeStyle = `hsla(${36 + r() * 12},${30 + r() * 25}%,${38 + r() * 34}%,.6)`; g.lineWidth = .8 + r(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
};
const fieldTex = tex(canvas(1024, 1024, groundPx('#ad8d5e', 21, 2600, 9000))), trackTex = tex(canvas(512, 512, (g, W, H) => { groundPx('#b3956a', 5, 900, 300)(g, W, H); for (const y of [.33, .67]) { const q0 = g.createLinearGradient(0, H * (y - .09), 0, H * (y + .09)); q0.addColorStop(0, 'rgba(206,180,138,0)'); q0.addColorStop(.5, 'rgba(206,182,142,.75)'); q0.addColorStop(1, 'rgba(206,180,138,0)'); g.fillStyle = q0; g.fillRect(0, H * (y - .09), W, H * .18); } noiseFill(g, W, H, 26, seeded(8)); }));
const edgeA = tex(canvas(64, 256, (g, W, H) => { const r = seeded(2), d = g.createImageData(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = 1 - Math.abs(y / H - .5) * 2, a = clamp((v - .06) * 3.2 + (r() - .5) * .9 + Math.sin(x * .39) * .12, 0, 1) * 255, i = (y * W + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = a; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }), false);

const S = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .85, ...o });
const roadMat = withDetail(new THREE.MeshStandardMaterial({ map: roadTex, roughness: .88, envMapIntensity: .5 }), .43, .42, .012, 'diffuseColor.rgb*=.86+.28*dL;');
const GX = 'diffuseColor.rgb*=mix(.74,1.22,smoothstep(.36,.64,dL))*mix(vec3(1.),vec3(1.05,1.,.82),smoothstep(.42,.6,dM));';
const fieldMat = withDetail(new THREE.MeshStandardMaterial({ map: fieldTex, roughness: 1, envMapIntensity: .3 }), .21, .6, .05, GX);
const trackMat = withDetail(new THREE.MeshStandardMaterial({ map: trackTex, alphaMap: edgeA, transparent: true, depthWrite: false, roughness: 1, envMapIntensity: .3, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), .21, .5, .04, 'diffuseColor.rgb*=.9+.2*dL;');
const ground = new THREE.Mesh(new THREE.PlaneGeometry(8800, 8800).rotateX(-Math.PI / 2), fieldMat);
{ const u = ground.geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 800, u.getY(i) * 800); }
ground.position.y = -1.95; ground.receiveShadow = true; scene.add(ground);

/* geometry merge helper for static scenery (position/normal/uv/color) */
function mergeGeo(list) {
  let n = 0, ni = 0; list = list.map(([g, c]) => { if (!g.index) { const a = []; for (let i = 0; i < g.attributes.position.count; i++) a.push(i); g.setIndex(a); } n += g.attributes.position.count; ni += g.index.count; return [g, new THREE.Color(c)]; });
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), C = new Float32Array(n * 3), I = new Uint32Array(ni); let o = 0, oi = 0;
  for (const [g, c] of list) { const a = g.attributes, k = a.position.count; P.set(a.position.array, o * 3); N.set(a.normal.array, o * 3); U.set(a.uv.array, o * 2);
    for (let i = 0; i < k; i++) { C[(o + i) * 3] = c.r; C[(o + i) * 3 + 1] = c.g; C[(o + i) * 3 + 2] = c.b; } for (let i = 0; i < g.index.count; i++) I[oi + i] = g.index.array[i] + o; o += k; oi += g.index.count; }
  const m = new THREE.BufferGeometry(); m.setAttribute('position', new THREE.BufferAttribute(P, 3)); m.setAttribute('normal', new THREE.BufferAttribute(N, 3)); m.setAttribute('uv', new THREE.BufferAttribute(U, 2)); m.setAttribute('color', new THREE.BufferAttribute(C, 3)); m.setIndex(new THREE.BufferAttribute(I, 1)); return m;
}
const bx = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const cy = (r1, r2, h, x, y, z, s = 8) => new THREE.CylinderGeometry(r1, r2, h, s).translate(x, y, z);

/* desert plants. Atlas: bush twigs | yucca spikes / dry grass | shaggy bark */
const leafTex = tex(canvas(1024, 1024, (g) => {
  const r = seeded(9); g.clearRect(0, 0, 1024, 1024); g.lineCap = 'round';
  for (let i = 0; i < 34; i++) { let x = 256 + (r() - .5) * 60, y = 500, a = -Math.PI / 2 + (r() - .5) * 2.3; g.strokeStyle = `hsl(${28 + r() * 10},${22 + r() * 14}%,${26 + r() * 16}%)`; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 13; k++) { a += (r() - .5) * .5; x += Math.cos(a) * 30; y += Math.sin(a) * 30; g.lineTo(x, y); } g.stroke(); }
  for (let i = 0; i < 2100; i++) { const a = -r() * Math.PI, d = Math.pow(r(), .55) * 232, x = 256 + Math.cos(a) * d, y = 470 + Math.sin(a) * d * 1.9 + 20, s = 4 + r() * 6; if (x < 14 || x > 498 || y < 14 || y > 498) continue; g.save(); g.translate(x, y); g.rotate(r() * 6.28); const l = 24 + r() * 26; g.fillStyle = `hsl(${54 + r() * 26},${24 + r() * 22}%,${l}%)`; g.beginPath(); g.ellipse(0, 0, s, s * .4, 0, 0, 7); g.fill(); g.restore(); }
  for (let i = 0; i < 190; i++) { const a = -Math.PI / 2 + (r() - .5) * 2.9, l = 150 + r() * 210, x = 768 + (r() - .5) * 26, y = 420 + r() * 40, X = clamp(x + Math.cos(a) * l, 522, 1014), Y = clamp(y + Math.sin(a) * l, 10, 500), w = 6 + r() * 6, nx = -Math.sin(a) * w, ny = Math.cos(a) * w; g.fillStyle = `hsl(${58 + r() * 24},${26 + r() * 20}%,${20 + r() * 27}%)`; g.beginPath(); g.moveTo(x + nx, y + ny); g.lineTo(X, Y); g.lineTo(x - nx, y - ny); g.fill(); }
  for (let i = 0; i < 84; i++) { const x = 256 + (r() - .5) * 120, l = 110 + Math.pow(r(), .8) * 350, b = (r() - .5) * 400; g.strokeStyle = `hsl(${38 + r() * 13},${32 + r() * 26}%,${40 + r() * 30}%)`; g.lineWidth = 2.4 + r() * 2.6; g.beginPath(); g.moveTo(x, 1016); g.quadraticCurveTo(x + b * .25, 1016 - l * .6, clamp(x + b, 12, 500), 1016 - l); g.stroke(); }
  g.fillStyle = '#6b543a'; g.fillRect(512, 512, 512, 512); for (let i = 0; i < 2600; i++) { const v = 24 + r() * 34; g.strokeStyle = `hsla(${26 + r() * 12},${22 + r() * 18}%,${v}%,.8)`; g.lineWidth = 2 + r() * 3; const x = 512 + r() * 512, y = 512 + r() * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 9, y + 16 + r() * 28); g.stroke(); }
}), true, false);
const leafMat = new THREE.MeshStandardMaterial({ map: leafTex, alphaTest: .4, alphaToCoverage: true, side: THREE.DoubleSide, roughness: .95, vertexColors: true, envMapIntensity: .4 });
leafMat.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0')); };
function uvRect(g, u0, v0, u1, v1) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, lerp(u0, u1, u.getX(i)), lerp(v0, v1, u.getY(i))); return g; }
const UVB = [.01, .51, .49, .99], UVY = [.51, .51, .99, .99], UVG = [.01, .01, .49, .49], UVK = [.52, .02, .98, .48];
const upN = (g, c, k = .5) => { const P = g.attributes.position, N = g.attributes.normal, v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).sub(c).normalize(); v.y += k; v.normalize(); N.setXYZ(i, v.x, v.y, v.z); } return g; };
function joshua(seed) {                                                    // branching trunk with spiky rosettes at every tip
  const r = seeded(seed), L = [], Y = new THREE.Vector3(0, 1, 0), cen = new THREE.Vector3(0, 3.4, 0);
  const limb = (p, d, len, rad, dep) => {
    const e = p.clone().addScaledVector(d, len), m = p.clone().lerp(e, .5).add(new THREE.Vector3((r() - .5) * len * .2, len * .06, (r() - .5) * len * .2)); L.push([uvRect(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([p, m, e]), 4, rad, 6), ...UVK), 0xffffff]);
    const spikes = (at, dir, n, s) => { for (let i = 0; i < n; i++) { const a = r() * 6.28, u = r() * 1.5 - .45, t = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)).multiplyScalar(Math.sqrt(Math.max(.1, 1 - u * u))).addScaledVector(Y, u + .15).addScaledVector(dir, .5).normalize(), g = uvRect(new THREE.PlaneGeometry(s, s).translate(0, s * .38, 0), ...UVY); g.rotateY(r() * 6.28); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(Y, t)); g.translate(at.x, at.y, at.z); upN(g, at.clone().addScaledVector(Y, -.4), .3); const sh = .72 + .4 * clamp(t.y * .6 + .5, 0, 1); L.push([g, new THREE.Color(sh * 1.05, sh, sh * .86)]); } };
    if (dep <= 0) return spikes(e, d, 11, 1.05 + r() * .4); if (dep < 2) spikes(m, d, 3, .8);
    const n = dep === 3 ? 3 : 2 + (r() > .55 ? 1 : 0); for (let i = 0; i < n; i++) { const a = r() * 6.28 + i * 6.28 / n, sp = .55 + r() * .5; limb(e, d.clone().add(new THREE.Vector3(Math.cos(a) * sp, .22 + r() * .3, Math.sin(a) * sp)).normalize(), len * (.62 + r() * .22), rad * .72, dep - 1); }
  }; limb(new THREE.Vector3(0, -.2, 0), new THREE.Vector3((r() - .5) * .2, 1, (r() - .5) * .2).normalize(), 1.75 + r() * .5, .25, 3); return mergeGeo(L);
}
function bushGeo(seed, dry) { const r = seeded(seed), L = [], c = new THREE.Vector3(0, .1, 0); for (let i = 0; i < 15; i++) { const a = i * 2.4 + r(), t = .15 + r() * .75, s = 1.1 + r() * .5, g = uvRect(new THREE.PlaneGeometry(s, s).translate(0, s * .46, 0), ...UVB); g.rotateX(t * (i % 3 ? 1 : .3)); g.rotateY(a); g.translate(Math.sin(a) * .22, -.05, Math.cos(a) * .22); upN(g, c, .6); const k = .75 + r() * .4; L.push([g, dry ? new THREE.Color(k * 1.5, k * 1.12, k * .8) : new THREE.Color(k * 1.05, k, k * .8)]); } return mergeGeo(L); }
function tuftGeo(seed) { const r = seeded(seed), L = []; for (let i = 0; i < 3; i++) { const g = uvRect(new THREE.PlaneGeometry(.75, .62).translate(0, .29, 0), ...UVG); g.rotateX((r() - .5) * .5); g.rotateY(i * 1.05 + r() * .3); const N = g.attributes.normal; for (let k = 0; k < N.count; k++) N.setXYZ(k, 0, 1, 0); L.push([g, 0xffffff]); } return mergeGeo(L); }

const chunks = [], TREES = [], treeKinds = [];
const vcMat = S(0xffffff, { vertexColors: true, roughness: .92 });
const hill = (x, z) => { const flat = TH ? TH.hill : HUMP ? .5 * smooth(30, 90, Math.abs(x)) : BRIDGE ? .5 * smooth(108, 160, Math.abs(z)) : RAIL ? .45 * smooth(16, 60, Math.abs(z)) : 1, w = 2 * Math.PI / ROAD.chunk, a = Math.abs(x); return smooth(26, 120, a) * (Math.sin(a * .045 + Math.sin(z * w * 3) * 1.2) * .5 + .5) * (Math.sin(z * w * 4 + a * .02) * .5 + .7) * 2.6 * flat * smooth(6, 34, Math.abs(z) + (x > 0 ? 30 : 0)); };
let mountains, farRoad;
function buildWorld() {
  pickTheme();
  fieldMat.map = TH ? GT[TH.g]() : FX ? grassTex : fieldTex; if (TERR || CHAL) { farRoad = mountains = null; ground.visible = false; return TERR ? buildTerr() : buildChal(); } const CH = ROAD.chunk, H2 = CH / 2, tr = seeded(1234), m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
  const plane = (w, l, x, y, z, ru, rv) => { const g = new THREE.PlaneGeometry(w, l).rotateX(-Math.PI / 2).translate(x, y, z), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * ru, u.getY(i) * rv); return g; };
  const road = plane(10.2, CH, 0, 0, 0, 1, CH / 20.4 * 1.02 | 0);
  const terrain = [-1, 1].map(sd => { const zs = []; for (let z = -H2; z <= H2 + .01; z += Math.abs(z) < 14.9 ? 1 : 5) zs.push(z); const ds = [5, 6.4, 7.4, 8.4, 9.4, 10.4, 11.5, 13, 15, 17.5, 20, 23, 26, 30, 35, 40, 46, 53, 61, 70, 80, 92, 105, 120, 136, 154, 175, 197, 220], nx = ds.length - 1, nz = zs.length - 1, P = [], U = [], I = []; for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const d = ds[i], z = zs[j]; P.push(sd * d, groundY(sd * d, FX || JUMP ? 300 : z) - .012 + hill(sd * d, z) * smooth(220, 170, d) - .45 * smooth(150, 220, d) - (TH?.sea && sd > 0 ? 1.15 * smooth(34, 56, d) : 0), z); U.push(sd * d / 11, z / 11); } for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, e = c + 1; sd > 0 ? I.push(a, c, b, b, c, e) : I.push(a, b, c, b, e, c); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const N = g.attributes.normal; for (let i = 0; i <= nx; i++) { const b = nz * (nx + 1) + i, n = V().fromBufferAttribute(N, i).add(V().fromBufferAttribute(N, b)).normalize(); N.setXYZ(i, n.x, n.y, n.z); N.setXYZ(b, n.x, n.y, n.z); } return g; });
  const track = (() => { const g = new THREE.PlaneGeometry(70, 9, 70, 12).rotateX(-Math.PI / 2).translate(-39.6, 0, 0), P = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < P.count; i++) { P.setY(i, groundY(P.getX(i), P.getZ(i)) + hill(P.getX(i), P.getZ(i)) + .02); u.setX(i, u.getX(i) * 9); } g.computeVertexNormals(); return g; })(), rut = plane(CH, 2.5, 0, 0, 0, 60, 1).rotateY(Math.PI / 2); // side track and worn gravel edges
  // roadside poles and wires
  const F = [], wood = 0x5d4a38; if (!TH?.noPoles) for (let z = -H2 + 30; z < H2; z += 60) { F.push([cy(.12, .18, 10.4, 14.5, 5, z, 8), wood], [bx(2.6, .13, .13, 14.5, 9.5, z), wood], [bx(1.7, .11, .11, 14.5, 8.8, z), wood]); for (const o of [-1.15, -.45, .45, 1.15]) F.push([cy(.05, .06, .2, 14.5 + o, 9.67, z, 6), 0x8fa39a]); for (const o of [-1.15, .45, 1.15]) for (let k = 0; k < 6; k++) { const z0 = z + k * 10, sag = t => 9.75 - 1.1 * 4 * (t / 60) * (1 - t / 60), a = sag(k * 10), b = sag(k * 10 + 10), g = new THREE.BoxGeometry(.028, .028, Math.hypot(10, b - a)); g.rotateX(-Math.atan2(b - a, 10)); F.push([g.translate(14.5 + o, (a + b) / 2, z0 + 5), 0x1c1c1c]); } }
  for (let z = -H2 + 15; z < H2; z += 50) for (const x of [-5.75, 5.75]) if (Math.abs(z) > 9) F.push([bx(.09, .95, .03, x, .42, z), 0xe9e6da], [bx(.092, .16, .034, x, .72, z), 0xc0301c]);
  const furn = mergeGeo(F.map(([g, c]) => { g.computeBoundingBox(); if (g.boundingBox.min.x > 10) g.translate(0, -BANK.drop, 0); return [g, c]; }));
  const rock = sd => { const g = new THREE.IcosahedronGeometry(1, 2), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = .78 + .16 * Math.sin(x * 4 + sd) * Math.cos(z * 3.3 + sd) + .13 * Math.sin(y * 6 + x * 3 + sd * 2); P.setXYZ(i, x * k * 1.25, y * k * .72, z * k); } g.computeVertexNormals(); return mergeGeo([[g, 0x8a7253]]); };
  const green = (g, r, gg, b) => { const c = g.attributes.color; for (let i = 0; i < c.count; i++) c.setXYZ(i, c.getX(i) * r, c.getY(i) * gg, c.getZ(i) * b); return g; }, kinds = TH ? TH.kinds() : FX ? [broadleaf(3), palm(12), green(bushGeo(1), .55, .92, .42), green(bushGeo(2), .62, .88, .4), green(tuftGeo(1), .5, .82, .3), rock(1)] : [joshua(3), joshua(12), bushGeo(1), bushGeo(2, 1), tuftGeo(1), rock(1)], TM = kinds.map(() => []);
  const put = (k, x, z, s, sy = 1) => { if (BRIDGE && Math.abs(z) < 105 || HUMP && k < 4 && (x < 0 && x > -66 && Math.abs(z) < (k < 2 ? 40 : x > -24 ? 26 : 14) || x > 0 && x < 28 && Math.abs(z) < 72)) return; if (RAIL && (Math.abs(z) < (k < 2 ? 15 : 13.5) || k < 4 && x < 0 && x > -34 && z > -44 && z < 0 || k < 4 && x > 0 && x < 24 && z < 0 && z > -30 || k === 5 && tr() < .7)) return; if (Math.abs(x) < 6.3 || x < 0 && Math.abs(z) < (k === 4 ? 2.9 : k > 1 ? 4.6 : 7)) return; if (x > 0 && x < 13 && z > -48 && z < 4 && k < 4) return; if (TH && x > 0 && x < 17 && z > -66 && z < 2 && k < 4) return; if (TH && x < 0 && x > -14 && z > -50 && z < -7 && k < 4) return; if (k < 2 && Math.abs(x) < 46) TREES.push({ k, i: TM[k].length, x, z, s }); TM[k].push(m4.compose(V(x, groundY(x, z) + hill(x, z) * smooth(220, 170, Math.abs(x)) - .07, z), qq.setFromAxisAngle(up, tr() * 6.28), V(s, s * sy, s)).clone()); };
  if (TH) TH.plant(put, tr); else {
  for (let i = 0; i < 32; i++) put(i % 2, -(11 + Math.pow(tr(), 1.2) * 46), 8 + tr() * 105, .75 + tr() * .5);                 // the grove past the side track
  for (let z = 22; z < 150; z += 9 + tr() * 7) put(tr() < .5 ? 0 : 1, -(12 + tr() * 5), z, .8 + tr() * .4); for (let z = -150; z < 150; z += 15 + tr() * 12) if (z > 8 || z < -52) put(tr() < .5 ? 0 : 1, 12 + tr() * 6, z, .75 + tr() * .45); for (let z = -140; z < -14; z += 11 + tr() * 9) put(tr() < .5 ? 0 : 1, -(12 + tr() * 5), z, .75 + tr() * .45);
  for (const [x, z, s] of [[-11.5, 11, 1.15], [-15, 16, .95], [-13, -9.5, .8], [-19, -7, .9]]) put(0, x, z, s);
  for (let i = 0; i < 95; i++) { const sd = tr() < .6 ? -1 : 1; put(tr() < .5 ? 0 : 1, sd * (12 + Math.pow(tr(), 1.3) * 190), (tr() - .5) * CH, .6 + tr() * .65); }
  for (let i = 0; i < 900; i++) { const sd = tr() < .5 ? -1 : 1; put(tr() < .55 ? 2 : 3, sd * (6.6 + Math.pow(tr(), 1.9) * 150), (tr() - .5) * CH, .45 + tr() * 1.05, .75 + tr() * .4); }
  for (let i = 0; i < 60; i++) put(2 + i % 2, -(8 + tr() * 16), (tr() < .5 ? 1 : -1) * (5 + tr() * 12), .8 + tr() * .9);
  for (let i = 0; i < 7000; i++) { const sd = tr() < .5 ? -1 : 1; put(4, sd * (5.9 + Math.pow(tr(), 2.1) * 60), (tr() - .5) * CH, .5 + tr() * .85, .7 + tr() * .7); }
  for (let i = 0; i < 260; i++) put(5, (tr() < .5 ? -1 : 1) * (6 + Math.pow(tr(), 1.6) * 90), (tr() - .5) * CH, .08 + Math.pow(tr(), 4) * .9);
  }
  for (let c = -2; c <= 2; c++) {
    const G = new THREE.Group(), add = (g, m, cast) => { const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.castShadow = !!cast; G.add(o); return o; };
    const cut = BRIDGE && c === 0, holed = g => { const I = g.index.array, P = g.attributes.position, J = []; for (let i = 0; i < I.length; i += 3) if (![0, 1, 2].every(k => Math.abs(P.getZ(I[i + k])) <= BR.end + .1)) J.push(I[i], I[i + 1], I[i + 2]); const o = g.clone(); o.setIndex(J); return o; };
    terrain.forEach(g => add(cut ? holed(g) : g, fieldMat)); for (const s of [-1, 1]) for (const h of cut ? [-1, 1] : [0]) { const e = add(rut, trackMat); e.position.set(s * 5.15, .004, 0); if (h) { e.scale.z = 1 / 3; e.position.z = h * 200; } e.renderOrder = -2; } if (!FX && !JUMP) add(track, trackMat).renderOrder = -1; for (const h of cut ? [-1, 1] : [0]) { const r0 = h ? plane(10.2, 200, 0, 0, h * 200, 1, 10) : road; add(r0, roadMat).position.y = .012; } if (TH) buildTheme(G); add(cut ? mergeGeo(F.filter(([g]) => { g.computeBoundingBox(); return Math.abs((g.boundingBox.min.z + g.boundingBox.max.z) / 2) > BR.end + 1; })) : furn, vcMat, true);
    const trees = []; treeKinds[0] = kinds[0]; treeKinds[1] = kinds[1]; kinds.forEach((g, k) => { const o = new THREE.InstancedMesh(g, k < 5 && !(TH?.vcTrees && k < 2) ? leafMat : vcMat, TM[k].length); TM[k].forEach((m, i) => o.setMatrixAt(i, m)); if (k < 4) { const C = new THREE.Color(); const cr = seeded(k + 5); for (let i = 0; i < TM[k].length; i++) { const v = .78 + cr() * .4; o.setColorAt(i, C.setRGB(v * (1 + cr() * .16), v, v * (.82 + cr() * .2))); } } o.castShadow = k !== 4; o.receiveShadow = true; o.userData.full = TM[k].length; o.userData.keep = k < 2 ? 1 : 0; o.computeBoundingSphere(); G.add(o); trees.push(o); });
    G.userData = { trees, k: null, base: TM }; scene.add(G); chunks.push(G);
  }
  { const g = new THREE.PlaneGeometry(10.2, 9000).rotateX(-Math.PI / 2), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setY(i, u.getY(i) * 440); farRoad = new THREE.Mesh(BRIDGE ? mergeGeo([[plane(10.2, 4000, 0, 0, 2300, 1, 196), 0xffffff], [plane(10.2, 4000, 0, 0, -2300, 1, 196), 0xffffff]]) : g, roadMat); farRoad.position.y = -.08; scene.add(farRoad); }   // the road itself runs on to the horizon
  // distant ranges, hazed by the fog
  const nx = 40, nz = 180, P = [], C = [], I = [], cA = new THREE.Color(0x7c6350), cB = new THREE.Color(0xa58b6c), rg = (x, z) => { let h = 0, a = 1, f = 1; for (let o = 0; o < 6; o++) { h += a * (1 - Math.abs(Math.sin(x * .0016 * f + o * 2.1 + Math.sin(z * .0011 * f + o) * 1.4) * Math.cos(z * .0013 * f + o * 1.7))); a *= .5; f *= 2.05; } return h / 1.97; };
  for (const sd of [-1, 1]) { const base = P.length / 3; for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, z = -4300 + 8600 * j / nz, x = sd * ((sd < 0 ? 900 : 1900) + u * 1700), n = rg(x, z), env = Math.sin(Math.min(1, u * 1.6) * 1.57) * (.45 + .55 * Math.sin(z * .0011 + sd * 1.2 + 1)), h = Math.max(0, Math.pow(n, 1.9) * env) * (sd < 0 ? 560 : 380); P.push(x, h - 4, z); const c = cA.clone().lerp(cB, clamp(n * 1.3 - .4, 0, 1)); C.push(c.r, c.g, c.b); } for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = base + j * (nx + 1) + i, b = a + 1, c = a + nx + 1, e = c + 1; sd > 0 ? I.push(a, c, b, b, c, e) : I.push(a, b, c, b, e, c); } }
  const mg = new THREE.BufferGeometry(); mg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); mg.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); mg.setIndex(I); mg.computeVertexNormals(); mountains = new THREE.Mesh(mg, S(0xffffff, { vertexColors: true, roughness: 1, envMapIntensity: .4 })); mountains.frustumCulled = false; mountains.material.color.setRGB(...(TH?.mcol || [1, 1, 1])); scene.add(mountains); themeWater(); if (RAIL) buildRail(); if (BRIDGE) buildSpan(); if (HUMP) buildHump(); if (JUMP) buildArena(); ground.visible = !BRIDGE;
}
/* trees that have been knocked down stay down */
const felled = new Set(), ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
function dressTrees(g) { for (const T of TREES) { const m = g.userData.trees[T.k], down = felled.has(g.userData.k + ':' + T.k + ':' + T.i); if (!!T['d' + g.id] === down) continue; T['d' + g.id] = down; m.setMatrixAt(T.i, down ? ZERO : g.userData.base[T.k][T.i]); m.instanceMatrix.needsUpdate = true; } }
function updateWorld(z) { if (TERR || CHAL) { sky.position.copy(camera.position); return; }
  if (FX) z = 0; const k = FX ? 0 : chunkOf(z); chunks.forEach((g, i) => { const want = k + i - 2; if (g.userData.k !== want) { g.userData.k = want; g.position.z = want * ROAD.chunk; dressTrees(g); } });
  ground.position.z = Math.round(z / 220) * 220; mountains.position.z = ground.position.z; farRoad.position.z = Math.round(z / 20.4545) * 20.4545; sky.position.copy(camera.position);
}
function applyWorldQuality() { setupShadow(); applyScene(); chunks.forEach(g => g.userData.trees.forEach(t => t.count = Math.round(t.userData.full * (t.userData.keep ? Math.max(.6, q.trees / 110) : q.trees / 110)))); }
