/* ===== 1. Core: helpers, renderer, quality ===== */
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';

const $ = id => document.getElementById(id);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const pick = a => a[Math.random() * a.length | 0];
function seeded(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// piecewise-linear curve with eased joints, used for car profiles
function curve(pts) {
  return z => {
    if (z <= pts[0][0]) return pts[0][1];
    for (let i = 1; i < pts.length; i++) if (z <= pts[i][0]) {
      const [a, b] = [pts[i - 1], pts[i]], p0 = pts[i - 2] || a, p3 = pts[i + 1] || b, h = b[0] - a[0] || 1, t = (z - a[0]) / h;
      const s = (b[1] - a[1]) / h;
      const lim = (l, r) => l * r <= 0 ? 0 : Math.sign(l) * Math.min(Math.abs(l + r) / 2, 3 * Math.min(Math.abs(l), Math.abs(r)));
      const sl = a === p0 ? s : (a[1] - p0[1]) / (a[0] - p0[0] || 1), sr = b === p3 ? s : (p3[1] - b[1]) / (p3[0] - b[0] || 1);
      const m0 = lim(sl, s) * h, m1 = lim(s, sr) * h, t2 = t * t, t3 = t2 * t;
      return (2 * t3 - 3 * t2 + 1) * a[1] + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * b[1] + (t3 - t2) * m1;
    }
    return pts[pts.length - 1][1];
  };
}
function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; }
function tex(c, srgb = true, rep = true) {
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; return t;
}

const store = {
  get(k, d) { try { const v = localStorage.getItem('hcbd.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('hcbd.' + k, JSON.stringify(v)); } catch { } }
};
const isTouch = matchMedia('(pointer:coarse)').matches || navigator.maxTouchPoints > 1;
const set = Object.assign({ quality: 'high', count: 12, gap: 1.5, v: 5, autoReplay: false, sound: true, shake: true, scene: 'night', angle: 1, place: 'road', ev: 'auto', tev: 'any', view: 1, job: 'any', jang: 6, cvar: 0, voice: true, labels: true }, store.get('settings5', {}));
const Q = {
  low:    { cap: 7, px: 1, cargo: 26,    shadow: 0,    trees: 34,  smoke: 200, debris: 26, clear: false, ambient: 0, shards: 700 },
  medium: { cap: 11, px: 1.75, cargo: 54,  shadow: 2048, trees: 70,  smoke: 420, debris: 44, clear: false, ambient: 0, shards: 1800 },
  high:   { cap: 16, px: 2.6, cargo: 90,    shadow: 4096, trees: 110, smoke: 680, debris: 80, clear: true,  ambient: 0, shards: 3200 }
};
let jpG = null, chG = null, CHAL = String(set.place).startsWith('c_') ? set.place.slice(2) : '', JUMP = set.place === 'jump' || !!CHAL, TH = null, RAIL = set.place === 'rail', BRIDGE = set.place === 'bridge', HUMP = set.place === 'hump', MOUNT = set.place === 'mount', RIVER = set.place === 'river', TERR = MOUNT || RIVER, FX = RAIL || BRIDGE || HUMP || TERR;
let q = Q[set.quality] || Q.medium;

const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = q.shadow > 0;
renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, 1, .3, 5200);
let pxScale = 1;
/* The picture is always a 9:16 frame drawn at 1080 x 1920 at most (1920 x 1080 when the phone is sideways), centred on black */
const FRAME = { high: 1, medium: .75, low: .5 };
function resize() {
  const iw = innerWidth, ih = innerHeight, tall = ih >= iw, ar = tall ? 9 / 16 : 16 / 9, w = Math.min(iw, ih * ar), h = w / ar, k = (FRAME[set.quality] || 1) * pxScale, st = $('stage').style;
  st.width = w + 'px'; st.height = h + 'px'; st.left = (iw - w) / 2 + 'px'; st.top = (ih - h) / 2 + 'px';
  renderer.setPixelRatio(1); renderer.setSize(Math.round((tall ? 1080 : 1920) * k), Math.round((tall ? 1920 : 1080) * k), false); camera.aspect = ar; camera.updateProjectionMatrix();
}
addEventListener('resize', resize);
