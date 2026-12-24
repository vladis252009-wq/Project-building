import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { COPY, VO_WIN } from './copy.js';
import sxL from '../fonts/sx-latin.woff2'; import sxE from '../fonts/sx-latin-ext.woff2'; import sxC from '../fonts/sx-cyrillic.woff2';
import ssL from '../fonts/ss-latin.woff2'; import ssE from '../fonts/ss-latin-ext.woff2'; import ssC from '../fonts/ss-cyrillic.woff2';

const UR = {
  L: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215',
  E: 'U+0100-02BA,U+1E00-1E9F,U+2113', C: 'U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116' };
const FONTS = [['SX', sxL, 'L'], ['SX', sxE, 'E'], ['SX', sxC, 'C'], ['SS', ssL, 'L'], ['SS', ssE, 'E'], ['SS', ssC, 'C']];

const q = new URLSearchParams(location.search);
const cfg = { ratio: '9x16', lang: 'ro', hook: 'A', layer: 'full', brand: '', key: '', ...Object.fromEntries(q), ...(window.AD_CONFIG || {}) };
const SIZES = { '9x16': [1080, 1920], '1x1': [1080, 1080], '16x9': [1920, 1080] };
if (!SIZES[cfg.ratio] || !COPY[cfg.lang] || !'ABC'.includes(cfg.hook) || !['full', 'type', 'hud', 'impact', 'loop'].includes(cfg.layer)) throw new Error('Bad config ' + JSON.stringify(cfg));
const [W, H] = SIZES[cfg.ratio], TXT = COPY[cfg.lang], FPS = 30;
const T = { act: 3, over: 6.5, turn: 7.5, flip: 8.3, phone: 10, tap1: 10.9, tap2: 11.6, cta: 13, end: 16 };
const DUR = cfg.layer === 'impact' ? 1 : cfg.layer === 'loop' ? 6 : T.end;
const FULL = cfg.layer === 'full', IS3D = FULL || cfg.layer === 'loop' || cfg.layer === 'impact';
const C = { ink: '#14131A', white: '#FFFFFF', yel: '#FFC400', coral: '#FF4B33', blue: '#2B59FF', red: '#E8201F', mint: '#16C784', paper: '#FFF6E0' };

// ---------- layout (px). safe = strictest published guidance; see README ----------
const L = {
  '9x16': { safe: [65, 270, 875, 978], hud: [65, 316, 875, 62], cap: [65, 388, 875, 326], obj: [65, 728, 875, 508], phone: [502, 728, 406], cta: [65, 300, 875, 440], btn: [110, 800, 785, 150], ctaPhone: [502, 1300, 520], sim: 270, cols: 6 },
  '1x1': { safe: [54, 54, 972, 972], hud: [54, 100, 972, 60], cap: [54, 172, 972, 270], obj: [54, 456, 972, 560], phone: [540, 456, 446], cta: [54, 90, 972, 400], btn: [160, 560, 760, 140], ctaPhone: [540, 880, 480], sim: 54, cols: 8 },
  '16x9': { safe: [96, 54, 1728, 972], hud: [96, 100, 1728, 60], cap: [96, 200, 840, 420], obj: [1000, 200, 800, 780], phone: [1400, 200, 560], cta: [96, 200, 900, 400], btn: [110, 680, 740, 150], ctaPhone: [1400, 130, 460], sim: 54, cols: 12 },
}[cfg.ratio];

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, a, b) => clamp((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const outC = k => 1 - (1 - k) ** 3, inC = k => k ** 3, io = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2;
const back = k => 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2;
const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const hash = n => rng(Math.floor(n * 1000) + 7)();
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const strip = s => s.replace(/\[\[|\]\]/g, '');

const out = mk(W, H), octx = out.getContext('2d', { willReadFrequently: true });
const flat = mk(W, H), g = flat.getContext('2d'); // 2D layer
let AUD = [], recording = false;
const audit = (id, x, y, w, h) => { if (recording) AUD.push({ id, x, y, w, h }); };

// ---------- 3D ----------
let R, scene, cam, SC, visH, visW, px2w, bg, bgTex, sun, amb;
const CH = 0.8, DEP = 0.62;
let board, pieces = [], tiles, dayLabels, sw, phone, callPhone, scissors, boss, ui, arrow3, impactG;
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .34, metalness: 0, envMapIntensity: .3, ...o });

function bubbleGeo(w, h, d, r = .24) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.closePath();
  const b = Math.min(.07, d * .2);
  const G = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 4, curveSegments: 8 });
  G.translate(0, 0, -(d - 2 * b) / 2); return G;
}
function texPlane(w, h, res, draw) {
  const c = mk(Math.round(w * res), Math.round(h * res)), x = c.getContext('2d'); draw(x, c.width, c.height);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false }));
  m.userData = { c, x, t }; return m;
}
function fitFont(x, txt, fam, wt, maxW, maxS) { let s = maxS; x.font = `${wt} ${s}px ${fam}`; const w = x.measureText(txt).width; if (w > maxW) s = Math.floor(s * maxW / w); x.font = `${wt} ${s}px ${fam}`; return s; }
const label = (w, h, txt, col, fam = 'SS', wt = 800, k = .5) => texPlane(w, h, 160, (x, cw, ch) => { x.fillStyle = col; x.textAlign = 'center'; x.textBaseline = 'middle'; fitFont(x, txt, fam, wt, cw * .86, ch * k); x.fillText(txt, cw / 2, ch * .53); });
const shadowed = m => { m.traverse(o => { if (o.isMesh && !(o.material instanceof THREE.MeshBasicMaterial)) { o.castShadow = true; o.receiveShadow = true; } }); return m; };

const STY = [['#FFFFFF', C.ink], [C.coral, '#FFFFFF'], [C.blue, '#FFFFFF'], [C.ink, '#FFFFFF']];
function buildPieces(cols, rows, t0, t1) {
  const r = rng(cfg.ratio === '9x16' ? 11 : 23), hgt = Array(cols).fill(0), list = []; let last = -1, lastTxt = '';
  while (Math.max(...hgt) < rows && list.length < 90) {
    const w = [2, 3, 3, 4, 3, 2][Math.floor(r() * 6)]; const cand = [];
    for (let c = 0; c + w <= cols; c++) cand.push([Math.max(...hgt.slice(c, c + w)) + r() * 1.5, c]);
    cand.sort((a, b) => a[0] - b[0]); const c = cand[0][1], row = Math.max(...hgt.slice(c, c + w));
    if (row >= rows) break;
    for (let i = c; i < c + w; i++) hgt[i] = row + 1;
    let s; do s = Math.floor(r() * 4); while (s === last); last = s;
    let txt; do txt = TXT.msg[w][Math.floor(r() * TXT.msg[w].length)]; while (txt === lastTxt); lastTxt = txt;
    list.push({ w, c, row, s, txt, c0: Math.floor(r() * (cols - w + 1)), rx: r() - .5, ry: r() - .5 });
  }
  const n = list.length; list.forEach((p, i) => { p.T = lerp(t0, t1, 1 - (1 - i / (n - 1)) ** 1.25 * 1); p.i = i; });
  return list;
}
function pieceMesh(p, w = p.w - .06, h = CH - .05) {
  const o = new THREE.Group(); o.add(new THREE.Mesh(bubbleGeo(w, h, DEP), mat(STY[p.s][0])));
  const l = label(w, h, p.txt, STY[p.s][1]); l.position.z = DEP / 2 + .012; o.add(l); return shadowed(o);
}
function drawUI(t) { // booking page texture
  const { x, c } = ui.userData, w = c.width, h = c.height, done = t >= T.tap2 + .12, sel = t >= T.tap1;
  x.fillStyle = done ? C.mint : C.paper; x.fillRect(0, 0, w, h); x.textBaseline = 'middle';
  const rr = (X, Y, a, b, r, f) => { x.fillStyle = f; x.beginPath(); x.roundRect(X, Y, a, b, r); x.fill(); };
  if (done) {
    const k = back(pr(t, T.tap2 + .12, T.tap2 + .5)); x.save(); x.translate(w / 2, 250); x.scale(k, k);
    x.fillStyle = '#fff'; x.beginPath(); x.arc(0, 0, 130, 0, 7); x.fill(); x.strokeStyle = C.mint; x.lineWidth = 34; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(-58, 4); x.lineTo(-14, 48); x.lineTo(62, -44); x.stroke(); x.restore();
    x.textAlign = 'center'; x.fillStyle = C.ink; fitFont(x, TXT.ui.done, 'SX', 900, w * .86, 120); x.fillText(TXT.ui.done, w / 2, 480);
    fitFont(x, TXT.ui.when, 'SS', 800, w * .86, 64); x.fillText(TXT.ui.when, w / 2, 580); fitFont(x, TXT.ui.service, 'SS', 800, w * .86, 46); x.fillText(TXT.ui.service, w / 2, 660);
  } else {
    x.textAlign = 'left'; x.fillStyle = C.ink; fitFont(x, TXT.ui.title, 'SX', 900, w - 80, 104); x.fillText(TXT.ui.title, 40, 96);
    fitFont(x, TXT.ui.service, 'SS', 800, w - 80, 42); x.fillText(TXT.ui.service, 40, 170);
    x.textAlign = 'center';
    TXT.days.forEach((d, i) => { const X = 40 + i * 106; rr(X, 208, 94, 74, 20, i === 3 ? C.ink : '#fff'); x.fillStyle = i === 3 ? '#fff' : C.ink; x.font = '800 40px SS'; x.fillText(d, X + 47, 247); });
    ['09:00', '10:30', '12:00', '13:00', '14:30', '16:00'].forEach((s, i) => {
      const X = 40 + (i % 2) * 265, Y = 306 + Math.floor(i / 2) * 110, busy = i === 0 || i === 3, on = i === 4 && sel;
      const k = on ? 1 + .1 * Math.sin(pr(t, T.tap1, T.tap1 + .25) * Math.PI) : 1; x.save(); x.translate(X + 122, Y + 50); x.scale(k, k);
      rr(-122, -50, 244, 100, 24, on ? C.blue : busy ? '#EADFC4' : '#fff'); x.fillStyle = on ? '#fff' : busy ? '#8A8069' : C.ink; x.font = '800 48px SS'; x.fillText(s, 0, 3);
      if (busy) x.fillRect(-66, 1, 132, 5); x.restore();
    });
    rr(40, 640, w - 80, 106, 28, sel ? C.coral : '#D9CDB0'); x.fillStyle = sel ? '#fff' : '#6F664F'; fitFont(x, TXT.ui.confirm, 'SX', 900, w - 140, 78); x.fillText(TXT.ui.confirm, w / 2, 697);
  }
  // touch point
  const A = [162, 576], B = [w / 2, 693], S = [w * .85, 1010];
  if (t > T.tap1 - .5 && t < T.tap2 + .35) {
    const k1 = io(pr(t, T.tap1 - .5, T.tap1 - .08)), k2 = io(pr(t, T.tap1 + .18, T.tap2 - .08));
    const X = lerp(lerp(S[0], A[0], k1), B[0], k2), Y = lerp(lerp(S[1], A[1], k1), B[1], k2);
    const press = Math.max(1 - Math.abs(t - T.tap1) / .12, 1 - Math.abs(t - T.tap2) / .12, 0);
    x.fillStyle = 'rgba(20,19,26,.34)'; x.beginPath(); x.arc(X, Y, 46 - 12 * press, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 8; x.stroke();
  }
  ui.userData.t.needsUpdate = true;
}
function phoneMesh(screen) { // width 1, height 2
  const o = new THREE.Group(); o.add(new THREE.Mesh(new RoundedBoxGeometry(1.08, 2.08, .13, 6, .12), mat('#1B1A22', { roughness: .22 })));
  screen.position.z = .068; o.add(screen); return shadowed(o);
}
const rounded = (x, w, h) => { x.globalCompositeOperation = 'destination-in'; x.beginPath(); x.roundRect(0, 0, w, h, w * .1); x.fill(); x.globalCompositeOperation = 'source-over'; };
function scissorsMesh() {
  const o = new THREE.Group(), st = mat('#DDE3EA', { metalness: .75, roughness: .2, envMapIntensity: 1.1 }), ha = mat(C.coral);
  o.userData.b = [1, -1].map(s => {
    const b = new THREE.Group(), sh = new THREE.Shape(); sh.moveTo(-.09, 0); sh.lineTo(-.06, 1.55); sh.lineTo(.03, 1.75); sh.lineTo(.12, .1); sh.closePath();
    const bl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: .05, bevelEnabled: true, bevelSize: .015, bevelThickness: .015, bevelSegments: 2 }), st); if (s < 0) bl.scale.x = -1; bl.position.z = s * .04;
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(.075, .75, 4, 10), ha); arm.position.set(-s * .16, -.42, s * .04); arm.rotation.z = -s * .36;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.3, .085, 14, 36), ha); ring.position.set(-s * .4, -1.05, s * .04); ring.scale.y = 1.15;
    b.add(bl, arm, ring); o.add(b); return b; });
  const pin = new THREE.Mesh(new THREE.CylinderGeometry(.08, .08, .26, 20), mat(C.yel)); pin.rotation.x = Math.PI / 2; o.add(pin); return shadowed(o);
}
function bossMesh() {
  const o = new THREE.Group(), body = new THREE.Mesh(bubbleGeo(5, 2.75, 1.3, .7), mat(C.coral)); o.add(body);
  const l = texPlane(4.6, 1.5, 170, (x, w, h) => { x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; const s = Math.min(...TXT.bossLine.map(b => fitFont(x, b, 'SX', 900, w * .95, h * .54))); x.font = `900 ${s}px SX`; TXT.bossLine.forEach((b, i) => x.fillText(b, w / 2, h * (.28 + i * .5))); });
  l.position.set(0, -.12, .67); o.add(l);
  o.userData.eyes = [-1, 1].map(s => {
    const e = new THREE.Group(); e.position.set(s * .95, 1.35, .45);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(.52, 32, 24), mat('#fff', { roughness: .15 })), pu = new THREE.Mesh(new THREE.SphereGeometry(.22, 24, 18), mat(C.ink, { roughness: .1 })); pu.position.set(-s * .1, -.05, .4);
    const lid = new THREE.Mesh(new RoundedBoxGeometry(1.15, .32, .5, 4, .1), mat(C.ink)); lid.position.set(0, .42, .3); lid.rotation.z = s * .42; e.add(ball, pu, lid); o.add(e); e.userData.pu = pu; return e; });
  for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.24, .5, 4), mat('#fff')); c.rotation.x = Math.PI; c.rotation.y = Math.PI / 4; c.position.set(-1.8 + i * .6, -1.5, .3); o.add(c); }
  return shadowed(o);
}
function switchMesh() {
  const o = new THREE.Group(), base = mat('#8C8794'); const tr = new THREE.Mesh(new RoundedBoxGeometry(4.6, 2.1, .7, 10, .34), base);
  const shp = new THREE.Shape(); shp.absarc(1.25, 0, 1.05, -Math.PI / 2, Math.PI / 2); shp.absarc(-1.25, 0, 1.05, Math.PI / 2, Math.PI * 1.5); shp.closePath();
  tr.geometry = new THREE.ExtrudeGeometry(shp, { depth: .5, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 5, curveSegments: 32 });
  const kn = new THREE.Mesh(new THREE.CylinderGeometry(.92, .92, .5, 48), mat('#fff', { roughness: .2 })); kn.rotation.x = Math.PI / 2; kn.position.z = .9;
  const off = label(1.6, 1, 'OFF', '#fff', 'SX', 900, .8), on = label(1.6, 1, 'ON', '#fff', 'SX', 900, .8); off.position.set(1.05, 0, .66); on.position.set(-1.05, 0, .66);
  o.add(tr, kn, off, on); o.userData = { base, kn, off, on }; return shadowed(o);
}
function init3D() {
  R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setSize(W, H, false); R.setClearColor(0, 0);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.NoToneMapping;
  scene = new THREE.Scene(); const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .3;
  visW = L.cols; visH = L.cols * H / W; SC = visH / H; cam = new THREE.PerspectiveCamera(28, W / H, .1, 200); cam.userData.d = visH / 2 / Math.tan(14 * Math.PI / 180);
  px2w = (x, y) => [(x - W / 2) * SC, (H / 2 - y) * SC];
  amb = new THREE.HemisphereLight('#ffffff', '#d8ccba', .55); sun = new THREE.DirectionalLight('#fff', 1.75); sun.position.set(-visW * .35, visH * .55, 9); sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536); sun.shadow.radius = 4; sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
  const S = Math.max(visW, visH) * .75; Object.assign(sun.shadow.camera, { left: -S, right: S, top: S, bottom: -S, near: 1, far: 60 }); scene.add(amb, sun);
  const c = mk(256, Math.round(256 * CH)), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#E9E9E9'; x.beginPath(); x.roundRect(12, 12, 232, c.height - 24, 40); x.fill();
  bgTex = new THREE.CanvasTexture(c); bgTex.wrapS = bgTex.wrapT = THREE.RepeatWrapping; bgTex.colorSpace = THREE.SRGBColorSpace; bgTex.anisotropy = 4;
  const bw = L.cols + 20, rowsBG = 32; bgTex.repeat.set(bw, rowsBG);
  bg = new THREE.Mesh(new THREE.PlaneGeometry(bw, rowsBG * CH), new THREE.MeshStandardMaterial({ map: bgTex, roughness: .9, envMapIntensity: .12 })); bg.receiveShadow = true; bg.position.set(0, -visH / 2 + (rowsBG / 2 - 6) * CH, -.5); scene.add(bg);
  const rows = Math.floor(visH / CH + .15); board = new THREE.Group(); scene.add(board);
  pieces = buildPieces(L.cols, rows, cfg.layer === 'loop' ? .72 : -6, cfg.layer === 'loop' ? 4.7 : T.over - .02);
  if (cfg.layer !== 'impact') pieces.forEach(p => { p.m = pieceMesh(p); board.add(p.m); });
  if (cfg.layer === 'impact') { impactG = new THREE.Group(); const r = rng(5); for (let i = 0; i < 26; i++) { const w = [2, 3, 3, 4][i % 4], p = { w, s: i % 4, txt: TXT.msg[w][i % TXT.msg[w].length] }; const m = pieceMesh(p); const a = i / 26 * Math.PI * 2 + r() * .3; m.userData = { a, v: .75 + r() * .7, z: r() * cam.userData.d * .3, rx: (r() - .5) * 9, ry: (r() - .5) * 9, rz: (r() - .5) * 6 }; impactG.add(m); } scene.add(impactG); bg.visible = false; return; }
  if (!FULL) return;
  // calendar
  tiles = new THREE.Group(); scene.add(tiles); const [ox, oy, ow, oh] = L.obj, hdr = 64, cw = ow / 5, ch = (oh - hdr) / 5, hours = ['09:00', '10:30', '12:00', '14:30', '16:00'];
  for (let i = 0; i < 25; i++) { const col = i % 5, row = Math.floor(i / 5), m = new THREE.Group(), w = (cw - 12) * SC, h = (ch - 12) * SC, alt = (col * 2 + row * 3) % 4 === 0; m.add(new THREE.Mesh(bubbleGeo(w, h, .3, h * .28), mat(alt ? C.blue : '#fff'))); const l = label(w, h, hours[row], alt ? '#fff' : C.ink, 'SS', 800, .46); l.position.z = .162; m.add(l); const [a, b] = px2w(ox + cw * (col + .5), oy + hdr + ch * (row + .5)); m.userData.p = [a, b]; tiles.add(shadowed(m)); }
  dayLabels = new THREE.Group(); scene.add(dayLabels); TXT.days.forEach((d, i) => { const l = label(cw * SC, hdr * SC, d, '#fff', 'SX', 900, 1); const [a, b] = px2w(ox + cw * (i + .5), oy + hdr / 2); l.position.set(a, b, .05); dayLabels.add(l); });
  sw = switchMesh(); scene.add(sw);
  ui = texPlane(1, 2, 600, () => { }); phone = phoneMesh(ui); scene.add(phone);
  // rounded screen corners via alpha map
  const am = mk(300, 600), ax = am.getContext('2d'); ax.fillStyle = '#000'; ax.fillRect(0, 0, 300, 600); ax.fillStyle = '#fff'; ax.beginPath(); ax.roundRect(0, 0, 300, 600, 30); ax.fill(); ui.material.alphaMap = new THREE.CanvasTexture(am);
  if (cfg.hook === 'B') { const scr = texPlane(1, 2, 600, (x, w, h) => { x.fillStyle = C.ink; x.fillRect(0, 0, w, h); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; fitFont(x, TXT.ui.incoming, 'SS', 800, w * .85, 52); x.fillText(TXT.ui.incoming, w / 2, 150); fitFont(x, TXT.ui.caller, 'SX', 900, w * .9, 190); x.fillText(TXT.ui.caller, w / 2, 290); x.fillStyle = C.yel; x.beginPath(); x.arc(w / 2, 560, 130, 0, 7); x.fill(); x.fillStyle = C.ink; x.beginPath(); x.arc(w / 2, 520, 46, 0, 7); x.fill(); x.beginPath(); x.ellipse(w / 2, 640, 84, 56, 0, Math.PI, 0); x.fill(); [[160, C.red], [w - 160, C.mint]].forEach(([X, f], i) => { x.fillStyle = f; x.beginPath(); x.arc(X, 860, 82, 0, 7); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 20; x.lineCap = x.lineJoin = 'round'; x.beginPath(); if (i) { x.moveTo(X - 34, 862); x.lineTo(X - 8, 890); x.lineTo(X + 38, 834); } else { x.moveTo(X - 28, 832); x.lineTo(X + 28, 888); x.moveTo(X + 28, 832); x.lineTo(X - 28, 888); } x.stroke(); }); rounded(x, w, h); }); callPhone = phoneMesh(scr); scene.add(callPhone); }
  scissors = scissorsMesh(); scene.add(scissors);
  if (cfg.hook === 'C') { boss = bossMesh(); scene.add(boss); }
}
const colr = new THREE.Color(), colr2 = new THREE.Color(); const mix = (a, b, k) => colr.set(a).lerp(colr2.set(b), k);

function posePiece(p, t, t0 = 0) {
  const d = p.T < 0 ? .1 : lerp(.62, .34, clamp(p.i / pieces.length)), k = pr(t, p.T - d, p.T), x1 = -L.cols / 2 + p.c + p.w / 2, x0 = -L.cols / 2 + p.c0 + p.w / 2, y1 = -visH / 2 + (p.row + .5) * CH;
  p.m.visible = k > 0; if (!p.m.visible) return;
  const st = Math.round(clamp((k - .15) / .5) * 4) / 4, land = pr(t, p.T, p.T + .16), sq = land > 0 && land < 1 ? Math.sin(land * Math.PI) * .14 : 0;
  p.m.position.set(lerp(x0, x1, st), lerp(visH / 2 + CH, y1, k * .55 + inC(k) * .45) - sq * .3, 0); p.m.rotation.set(0, 0, k < 1 ? (x1 - x0) * .02 * Math.sin(k * 12) : 0); p.m.scale.set(1 + sq * .35, 1 - sq, 1);
}
const shakeAt = (t, t0, a, d = .4) => t < t0 || t > t0 + d ? 0 : a * (1 - (t - t0) / d) ** 2;

function draw3D(t) {
  let cx = 0, cy = 0, zoom = 1, roll = 0, sh = 0;
  if (cfg.layer === 'impact') {
    const k = t; impactG.children.forEach((m, i) => { const u = m.userData, r = (1 - (1 - pr(k, 0, 1)) ** 2) * u.v * Math.max(visW, visH) * .5; m.visible = k > 0 && k < .97; m.position.set(Math.cos(u.a) * r, Math.sin(u.a) * r * 1.05 - 6 * k * k, u.z * outC(k)); m.rotation.set(u.rx * k, u.ry * k, u.rz * k); m.scale.setScalar(clamp(k * 14) * (1 - inC(pr(k, .7, .97)))); });
  } else if (cfg.layer === 'loop') {
    pieces.forEach(p => { posePiece(p, t); if (t > 4.95) { const k = pr(t, 4.95 + p.row * .015, 5.75 + p.row * .015); p.m.position.y -= k * k * (visH + 3); p.m.position.z += k * 1.6; p.m.rotation.set(k * p.rx * 3, k * p.ry * 3, k * p.rx * 3); p.m.visible = k < 1; } });
    bg.material.color.copy(mix(C.yel, C.red, pr(t, 4.2, 4.75) * (1 - pr(t, 5.1, 5.6)))); sh = shakeAt(t, 4.72, .22);
    pieces.forEach(p => { if (p.T > 0) sh += shakeAt(t, p.T, .02, .14); });
  } else {
    const hookB = cfg.hook === 'B' && t < T.act, hookC = cfg.hook === 'C' && t < T.act, game = !hookB && !hookC && t < T.phone;
    // backdrop colour tells the story
    if (hookB) bg.material.color.set(C.blue); else if (hookC) bg.material.color.set('#5A1230');
    else if (t < T.flip) bg.material.color.copy(mix(C.yel, C.red, Math.max(pr(t, 5.4, 6.4) * .85, t >= T.over ? 1 : 0)));
    else if (t < T.cta) bg.material.color.copy(mix(C.red, C.mint, pr(t, T.flip, T.flip + .15))); else bg.material.color.set(C.yel);
    // game
    board.visible = game || hookC;
    if (board.visible) pieces.forEach(p => {
      posePiece(p, t); if (hookC) { p.m.visible = p.m.visible && p.T > 0; return; }
      if (t >= T.over && t < T.flip) { const j = shakeAt(t, T.over, .16, .5); p.m.position.x += Math.sin(p.i * 7 + t * 90) * j; }
      if (t >= T.flip) { const i = p.i % 25, a = T.flip + .02 + i * .018, k = pr(t, a, a + .5); const [tx, ty] = tiles.children[i].userData.p, e = io(k), P = p.m.position; P.set(lerp(P.x, tx, e), lerp(P.y, ty, e) + Math.sin(k * Math.PI) * 1.1, Math.sin(k * Math.PI) * 2.4); p.m.rotation.set(k * Math.PI * 2 * Math.sign(p.rx), 0, Math.sin(k * Math.PI) * p.ry * 2); p.m.scale.setScalar(1 - .75 * e); p.m.visible = k < .92; }
    });
    // calendar tiles
    tiles.visible = dayLabels.visible = t >= T.flip && t < T.phone;
    if (tiles.visible) { tiles.children.forEach((m, i) => { const a = T.flip + .02 + i * .018 + .42, k = pr(t, a, a + .25); m.visible = k > 0; m.scale.setScalar(Math.max(.001, back(k))); m.position.set(m.userData.p[0], m.userData.p[1], .1); const ex = inC(pr(t, T.phone - .22, T.phone)); m.position.x -= ex * (visW + 4); }); dayLabels.children.forEach(l => { l.material.opacity = pr(t, 8.9, 9.1) * (1 - pr(t, 9.75, 9.9)); }); }
    // switch
    sw.visible = t >= T.turn && t < T.flip + .32;
    if (sw.visible) { const [a, b] = px2w(L.obj[0] + L.obj[2] / 2, L.obj[1] + L.obj[3] * .45), u = sw.userData, k = back(pr(t, T.turn, T.turn + .3)), f = io(pr(t, T.flip - .14, T.flip)), ex = inC(pr(t, T.flip + .06, T.flip + .32)); const s = L.obj[2] * SC * .8 / 4.6; sw.scale.setScalar(Math.max(.001, s * k * (1 - ex) * (1 + shakeAt(t, T.flip, .18, .25)))); sw.position.set(a, b, 1.5 + ex * 3); sw.rotation.set(-.12 + ex * 2, lerp(.35, -.2, f), 0); u.kn.position.x = lerp(-1.25, 1.25, f); u.base.color.copy(mix('#8C8794', C.mint, f)); u.base.color.multiplyScalar(lerp(1, .8, f)); u.off.visible = f < .5; u.on.visible = f >= .5; }
    // phone
    phone.visible = t >= T.phone - .1;
    if (phone.visible) { const P = t < T.cta ? L.phone : L.ctaPhone, s = P[2] * SC, k = t < T.cta ? outC(pr(t, T.phone - .1, T.phone + .4)) : outC(pr(t, T.cta, T.cta + .5)), [a, b] = px2w(P[0], P[1] + P[2]); drawUI(t); phone.scale.setScalar(s); phone.position.set(a, lerp(b - visH, b, k), .5); const w = t < T.cta ? 0 : 1; phone.rotation.set(-.06 + (1 - k) * .8, (1 - k) * 1.4 + Math.sin(t * 1.6) * (.07 + w * .1), w * .05); }
    // scissors
    const inWork = t >= 11.75 && t < T.cta; scissors.visible = hookB || inWork;
    if (scissors.visible) { const [ox, oy, ow, oh] = L.obj; let X, Y, s; if (hookB) { X = ox + ow * .8; Y = oy + oh * .6; s = oh * SC * .24; } else { X = cfg.ratio === '16x9' ? 1020 : ox + ow * .87; Y = oy + oh * .62; s = Math.min(oh, 560) * SC * .22; }
      const [a, b] = px2w(X, Y), e = hookB ? 1 : outC(pr(t, 11.75, 12.05)); scissors.position.set(a + (1 - e) * (cfg.ratio === '16x9' ? -4 : 4), b, hookB ? .9 : 1.4); scissors.scale.setScalar(s); scissors.rotation.set(0, -.25, .28 + Math.sin(t * 4) * .06); const op = Math.abs(Math.sin(t * Math.PI * 2)) * .34 + .04; scissors.userData.b[0].rotation.z = op; scissors.userData.b[1].rotation.z = -op; }
    if (callPhone) { callPhone.visible = hookB; if (hookB) { const [ox, oy, ow, oh] = L.obj, s = Math.min(ow * .5, oh * .66) * SC, [a, b] = px2w(ox + ow * .33, oy + s / SC - 10), ring = (t % 1) < .62 ? 1 : 0; callPhone.scale.setScalar(s * (1.12 - .12 * outC(pr(t, 0, .25)))); callPhone.position.set(a + Math.sin(t * 95) * .045 * ring, b, .5 + ring * .25); callPhone.rotation.set(-.05, .22, .05 + Math.sin(t * 80) * .045 * ring); } }
    if (boss) { boss.visible = hookC; if (hookC) { const [ox, oy, ow, oh] = L.obj, tall = cfg.ratio === '9x16', s = (tall ? 142 : Math.min(ow / 5.2, oh / 4.7) * .87) * SC, [a, b] = px2w(ox + ow / 2, tall ? 985 : oy + oh * .57), k = outC(pr(t, 0, .3)), hit = Math.max(shakeAt(t, 1, .1, .3), shakeAt(t, 2, .16, .3)); boss.scale.setScalar(s * (1.1 - .1 * k + hit)); boss.position.set(a, b + Math.sin(t * 5) * .06, 1.2); boss.rotation.set(.04 + Math.sin(t * 3) * .05, Math.sin(t * 2.2) * .16, Math.sin(t * 4) * .03); boss.userData.eyes.forEach(e => { e.userData.pu.position.x = Math.sin(t * 3) * .14; }); } }
    // camera
    if (cfg.hook === 'A' && t < T.act) { zoom = lerp(1.3, 1.16, t / 3); cy = lerp(-visH * .1, -visH * .06, t / 3); roll = lerp(.05, -.03, t / 3); }
    if (game && t >= T.act) { zoom = lerp(1.05, 1, outC(pr(t, T.act, T.act + .4))); pieces.forEach(p => { if (p.T > 0 && t < T.over) sh += shakeAt(t, p.T, .025, .14); }); }
    sh += shakeAt(t, T.over, .3, .5) + shakeAt(t, T.flip, .22, .4) + shakeAt(t, 0, .12, .25) * (cfg.hook !== 'B') + shakeAt(t, T.act, .12, .25);
  }
  const D = cam.userData.d / zoom; cam.position.set(cx + Math.sin(t * 97) * sh, cy + Math.cos(t * 83) * sh, D); cam.up.set(Math.sin(roll), Math.cos(roll), 0); cam.lookAt(cam.position.x * .6, cam.position.y * (sh ? .9 : 1), 0); cam.updateProjectionMatrix();
  R.render(scene, cam);
}

// ---------- 2D type ----------
function slab(id, lines, box, t0, t1, t, o = {}) {
  if (t < t0 || t >= t1) return; const [bx, by, bw, bh] = box, n = lines.length, pad = 26, gap = 10, lh = Math.min((bh - gap * (n - 1)) / n, o.max || 999);
  const plain = lines.map(strip); let fs = lh / 1.2; g.font = `900 ${fs}px SX`; const mw = Math.max(...plain.map(s => g.measureText(s).width)); if (mw > bw - pad * 2) fs *= (bw - pad * 2) / mw; g.font = `900 ${fs}px SX`;
  const h = fs * 1.2, tot = h * n + gap * (n - 1), left = cfg.ratio === '16x9' && !o.center, y0 = by + (o.top ? 0 : (bh - tot) / 2);
  lines.forEach((ln, i) => {
    const w = g.measureText(plain[i]).width + pad * 2, x = left ? bx : bx + (bw - w) / 2, y = y0 + i * (h + gap), hot = /^\[\[/.test(ln), d = t0 + i * .1, k = t0 === 0 ? lerp(.94, 1, outC(pr(t, 0, .12))) : back(pr(t, d - .07, d + .1)); if (k <= 0) return;
    if (k > .999 && t > d + .2) audit(id + i, x, y, w, h);
    g.save(); g.translate(x + w / 2, y + h / 2); g.scale(k, k); g.fillStyle = hot ? (o.hot || C.coral) : C.ink; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 14); g.fill();
    g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let cx = -w / 2 + pad; ln.split(/(\[\[.*?\]\])/).filter(Boolean).forEach(s => { g.fillStyle = !hot && /^\[\[/.test(s) ? C.yel : '#fff'; const v = strip(s); g.fillText(v, cx, fs * .355); cx += g.measureText(v).width; }); g.restore();
  });
}
function hud(t) {
  if (t >= T.phone) return; if (FULL && t < T.act && cfg.hook === 'C') { // boss bar
    const [x, y, w, h] = L.hud; g.fillStyle = C.ink; g.beginPath(); g.roundRect(x, y, w, h, 12); g.fill(); audit('hp', x, y, w, h); g.font = `900 40px SX`; g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('BOSS', x + 20, y + h / 2 + 2); const hx = x + 150, hw = w - 170; g.fillStyle = '#4A2230'; g.fillRect(hx, y + 16, hw, h - 32); g.fillStyle = C.red; g.fillRect(hx, y + 16, hw * lerp(.4, 1, outC(pr(t, 0, .8))), h - 32); return; }
  if (FULL && t < T.act && cfg.hook === 'B') return;
  const n = 12 + pieces.filter(p => p.T <= t).length, bk = t < T.flip ? 0 : Math.min(25, Math.floor(pr(t, T.flip + .44, T.flip + .9) * 25)), left = t < T.flip ? n : Math.round(n * (1 - pr(t, T.flip + .1, T.flip + .9)));
  const [x, y, w, h] = L.hud; g.fillStyle = C.ink; g.beginPath(); g.roundRect(x, y, w, h, 12); g.fill(); audit('hud', x, y, w, h);
  g.textBaseline = 'middle'; const a = `${TXT.hud[0]} ${left}`, b = `${TXT.hud[1]} ${bk}`; let s = 44; g.font = `900 ${s}px SX`; const tot = g.measureText(a).width + g.measureText(b).width + 100; if (tot > w) s = Math.floor(s * w / tot); g.font = `900 ${s}px SX`;
  g.textAlign = 'left'; g.fillStyle = t > 5.4 && t < T.flip ? '#FF8A7A' : '#fff'; g.fillText(a, x + 22, y + h / 2 + 2); g.textAlign = 'right'; g.fillStyle = t < T.flip ? '#B9B5C4' : '#5CF0B4'; g.fillText(b, x + w - 22, y + h / 2 + 2);
}
function simNote(t) { const s = 26; g.font = `800 ${s}px SS`; const w = g.measureText(TXT.sim).width + 28, h = 38, x = cfg.ratio === '16x9' ? L.safe[0] : L.safe[0] + (L.safe[2] - w) / 2, y = L.sim; g.fillStyle = 'rgba(20,19,26,.82)'; g.beginPath(); g.roundRect(x, y, w, h, 8); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(TXT.sim, x + 14, y + h / 2 + 2); audit('sim', x, y, w, h); }
function captions(t) {
  TXT.hooks[cfg.hook].beats.forEach(([a, b, l], i) => slab('hook' + i, l, L.cap, a, b, t, { max: 200 }));
  slab('act1', TXT.act1, L.cap, T.act, 4.8, t); slab('act2', TXT.act2, L.cap, 4.8, T.over, t);
  if (t >= T.over && t < T.turn) { const b = cfg.ratio === '16x9' ? [360, 300, 1200, 480] : cfg.ratio === '1x1' ? [54, 330, 972, 460] : [65, 560, 875, 480]; slab('over', ['[[GAME]]', '[[OVER]]'], b, T.over, T.turn, t, { hot: C.ink, center: 1 }); }
  if (t > T.phone + .4 && t < T.cta) audit('ui', L.phone[0] - L.phone[2] / 2, L.phone[1], L.phone[2], L.phone[2] * 746 / 600);
  slab('turn', TXT.turn, L.cap, T.turn + .1, T.phone, t, { hot: C.blue }); slab('pick', TXT.pick, L.cap, T.phone, 11.75, t, { hot: C.blue }); slab('work', TXT.work, L.cap, 11.75, T.cta, t, { hot: C.blue });
  if (t >= T.cta) {
    const c = [...L.cta]; if (cfg.brand) { const [x, y, w] = c; g.font = '900 72px SX'; let fs = 72; const bw0 = g.measureText(cfg.brand).width; if (bw0 > w - 40) { fs = 72 * (w - 40) / bw0; g.font = `900 ${fs}px SX`; } const bw = g.measureText(cfg.brand).width, X = cfg.ratio === '16x9' ? x : x + (w - bw) / 2; g.fillStyle = C.ink; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(cfg.brand, X, y + 62); audit('brand', X, y, bw, 76); c[1] += 90; c[3] -= 90; }
    slab('cta', TXT.cta, c, T.cta, 99, t, { hot: C.coral });
    const k = back(pr(t, 13.7, 13.95)); if (k > 0) { const [x, y, w, h] = L.btn, pul = t > 14 ? 1 + .028 * Math.max(0, Math.sin((t - 14) * Math.PI * 2)) : 1; g.save(); g.translate(x + w / 2, y + h / 2); g.scale(k * pul, k * pul); g.fillStyle = C.ink; g.beginPath(); g.roundRect(-w / 2, -h / 2 + 12, w, h, 34); g.fill(); g.fillStyle = C.blue; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 34); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; const fs = fitFont(g, TXT.button, 'SX', 900, w - 190, h * .72), tw = g.measureText(TXT.button).width, x0 = -(tw + 80) / 2; g.fillText(TXT.button, x0, fs * .35);
      const by = Math.sin(t * Math.PI * 4) * 7; g.strokeStyle = '#fff'; g.lineWidth = 14; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x0 + tw + 52, -30 + by); g.lineTo(x0 + tw + 52, 28 + by); g.moveTo(x0 + tw + 28, 4 + by); g.lineTo(x0 + tw + 52, 28 + by); g.lineTo(x0 + tw + 76, 4 + by); g.stroke(); g.restore(); if (t > 14) audit('btn', x - w * .015, y - h * .015, w * 1.03, h * 1.03 + 12); }
  }
}
// ---------- glitch / impact (max 2 bright flashes in any second) ----------
const HITS = cfg.layer === 'impact' ? [[0, 1]] : cfg.layer === 'loop' ? [[4.72, .8]] : FULL ? [[T.act, .6], [T.over, 1], [T.flip, .8], [T.cta, .45]] : [];
function glitch(t) {
  for (const [t0, a] of HITS) {
    const k = t - t0; if (k < -.001 || k > .34) continue; const s = a * (1 - k / .36), f = Math.floor(t * FPS + .5), tmp = glitch.c || (glitch.c = mk(W, H)), x = tmp.getContext('2d'); x.clearRect(0, 0, W, H); x.drawImage(out, 0, 0);
    if (cfg.layer !== 'impact') for (let i = 0; i < 9; i++) { const y = Math.floor(hash(f + i * 3.1) * H), h = Math.floor(16 + hash(f * 2 + i) * H * .07), d = Math.round((hash(f + i * 9.7) - .5) * 170 * s); octx.clearRect(0, y, W, h); octx.drawImage(tmp, 0, y, W, h, d, y, W, h); if (Math.abs(d) > 1) octx.drawImage(tmp, d > 0 ? W - d : 0, y, Math.abs(d), h, d > 0 ? 0 : W + d, y, Math.abs(d), h); }
    // hard-edged tracking bars
    for (let i = 0; i < 4; i++) { const y = hash(f * 5 + i * 2.3) * H, h = 6 + hash(f + i) * 26 * s; octx.fillStyle = [C.blue, C.coral, '#fff', C.ink][i]; octx.globalAlpha = .9 * s; octx.fillRect(hash(f + i * 4) * W * .5, y, W * (.25 + hash(f * 3 + i) * .4), h); octx.globalAlpha = 1; }
    // shock lines
    const cx = cfg.layer === 'impact' || cfg.ratio !== '16x9' ? W / 2 : W / 2, cy = H / 2, r = outC(k / .34) * Math.max(W, H) * .8; octx.save(); octx.translate(cx, cy); octx.fillStyle = '#fff'; octx.globalAlpha = .85 * s; for (let i = 0; i < 18; i++) { octx.rotate(Math.PI / 9); octx.beginPath(); octx.moveTo(r * .55 + 120, -7 * s); octx.lineTo(r + 160, 0); octx.lineTo(r * .55 + 120, 7 * s); octx.fill(); } octx.restore(); octx.globalAlpha = 1;
    if (k < 1.5 / FPS) { octx.fillStyle = `rgba(255,255,255,${.55 * a * (cfg.layer === 'impact' ? 1 : .7)})`; octx.fillRect(0, 0, W, H); }
  }
}
function draw(f) {
  const t = f / FPS; g.clearRect(0, 0, W, H); octx.globalAlpha = 1; octx.clearRect(0, 0, W, H);
  if (cfg.key) { octx.fillStyle = cfg.key; octx.fillRect(0, 0, W, H); }
  if (IS3D) { draw3D(t); octx.drawImage(R.domElement, 0, 0); }
  if (cfg.layer === 'full') { hud(t); captions(t); if (t < T.cta) simNote(t); }
  if (cfg.layer === 'type') captions(t); if (cfg.layer === 'hud') { if (t >= T.act) hud(t); if (t < T.cta) simNote(t); } if (cfg.layer === 'loop') simNote(t);
  octx.drawImage(flat, 0, 0); glitch(t); return out;
}
function cues() {
  const c = [], a = (t, type, gain = 1) => c.push({ t: +t.toFixed(3), type, gain });
  if (cfg.layer === 'impact') return [{ t: 0, type: 'impact', gain: 1 }];
  const hb = FULL && cfg.hook === 'B', hc = FULL && cfg.hook === 'C';
  pieces.forEach(p => { if (p.T > .02 && !((hb || hc) && p.T < T.act)) a(p.T, 'thud', .35 + .5 * p.i / pieces.length); });
  if (cfg.layer === 'loop') { a(4.72, 'impact', .9); a(4.95, 'whoosh', .7); return c; }
  if (hb) { a(0, 'ring'); a(1, 'ring'); a(2, 'ring'); for (let i = 0; i < 6; i++) a(.25 + i * .5, 'snip', .6); }
  if (hc) { a(0, 'impact', .9); a(1, 'stomp', .8); a(2, 'stomp', 1); } if (cfg.hook === 'A') a(0, 'impact', .55);
  a(2.7, 'whoosh', .6); a(T.act, 'glitch', .7); a(5.3, 'riser', .8); a(T.over, 'impact', 1); a(T.over, 'glitch', .8); a(6.7, 'gameover', .8); a(T.turn, 'whoosh', .7); a(T.flip - .05, 'switch', 1); a(T.flip, 'powerup', .9); for (let i = 0; i < 25; i += 2) a(T.flip + .44 + i * .018, 'pop', .4); a(T.phone - .15, 'whoosh', .7); a(T.tap1, 'tap', .9); a(T.tap2, 'tap', .9); a(T.tap2 + .12, 'confirm', .9); a(12, 'snip', .5); a(12.5, 'snip', .5); a(T.cta, 'glitch', .4); a(13.7, 'pop', .9); return c.sort((x, y) => x.t - y.t);
}
const ready = (async () => {
  await Promise.all(FONTS.map(async ([f, src, r]) => { const ff = new FontFace(f, `url(${src})`, { unicodeRange: UR[r], weight: f === 'SX' ? '900' : f === 'SS' ? '800' : '400' }); await ff.load(); document.fonts.add(ff); }));
  if (IS3D) init3D(); else { const v = L.cols * H / W; pieces = buildPieces(L.cols, Math.floor(v / CH + .15), -6, T.over - .02); }
  draw(0); return true;
})();
window.AD = { ready, cfg, W, H, FPS, DUR, frames: Math.round(DUR * FPS), T, safe: L.safe, cues, vo: { win: VO_WIN, lines: { hook: TXT.hooks[cfg.hook].vo, b1: TXT.vo[0], b2: TXT.vo[1], b3: TXT.vo[2], b4: TXT.vo[3] } }, draw, audit: f => { AUD = []; recording = true; draw(f); recording = false; return AUD; } };
document.getElementById('stage').appendChild(out);
const pick = (id, k) => { const e = document.getElementById(id); e.value = cfg[k]; e.onchange = () => { const s = new URLSearchParams(location.search); s.set(k, e.value); location.search = s; }; }; ['ratio', 'lang', 'hook'].forEach(k => pick(k, k));
if (!cfg.render) ready.then(() => { const s = performance.now(); (function loop() { draw(Math.floor((performance.now() - s) / 1000 * FPS) % window.AD.frames); requestAnimationFrame(loop); })(); }); else document.body.classList.add('render');
