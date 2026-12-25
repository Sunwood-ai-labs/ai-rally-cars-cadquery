import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/meshopt_decoder.module.js';
import { CARS, T } from './text.js';

const q = new URLSearchParams(location.search);
const L = q.get('lang') === 'en' ? 'en' : 'ja', $ = s => document.querySelector(s), still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const t = T[L];
document.documentElement.lang = L;
document.title = t.title;
document.querySelectorAll('[data-t]').forEach(e => e.textContent = t[e.dataset.t]);
document.querySelectorAll('[data-ta]').forEach(e => e.setAttribute('aria-label', t[e.dataset.ta]));
document.querySelector('#how').href = `https://sunwood-ai-labs.github.io/dark-studio-xray-making-film/?lang=${L}`;

/* ---------- 3D の舞台 ---------- */
const canvas = $('#gl'), R = new THREE.WebGLRenderer({ canvas, antialias: true });
R.setPixelRatio(Math.min(devicePixelRatio, 2));
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.15;
const scene = new THREE.Scene(); scene.background = new THREE.Color('#0a0b0c');
const cam = new THREE.PerspectiveCamera(30, 1, .05, 80), ctl = new OrbitControls(cam, canvas);
ctl.enableDamping = true; ctl.enablePan = false; ctl.enableZoom = false; ctl.maxPolarAngle = 1.54; ctl.autoRotateSpeed = .5;

// 撮影スタジオの照明: 天井の大きな面と、左右の細長い面だけを映り込ませる
{
  const s = new THREE.Scene(), box = (w, h, x, y, z, p) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(p, p, p * 1.02), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 24, 16), new THREE.MeshBasicMaterial({ color: '#17191c', side: 1 })));
  box(9, 3.2, 0, 9, 1, 9); box(12, 1, 1, 3.5, 10, 7); box(12, .8, -1, 3, -10, 5); box(3, 4, 12, 4, 3, 3); box(2, 4, -12, 4, -3, 4);
  const g = new THREE.PMREMGenerator(R); scene.environment = g.fromScene(s, .03).texture; g.dispose();
}
const key = new THREE.DirectionalLight('#fff', 1.1); key.position.set(3, 7, 4); scene.add(key);
{
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  let g = x.createRadialGradient(256, 256, 0, 256, 256, 256); g.addColorStop(0, '#33363a'); g.addColorStop(.45, '#1a1c1e'); g.addColorStop(1, '#0a0b0c'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.filter = 'blur(9px)'; x.fillStyle = 'rgba(0,0,0,.9)'; x.fillRect(224, 182, 64, 148);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const f = new THREE.Mesh(new THREE.PlaneGeometry(15, 15), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false })); f.rotation.x = -Math.PI / 2; f.position.y = -.004; scene.add(f);
}

/* ---------- 車 ---------- */
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), cache = {};
const OUTER = /^(body|door_|hood|trunk|roof|glass|livery|aero|fender)/;
const ghost = new THREE.MeshPhysicalMaterial({ color: '#9fb2c2', transparent: true, opacity: .1, roughness: .2, depthWrite: false, side: 2 });
// 設計データは mm で前=X・左=Y・上=Z。GLB は m で前=Z・左=X・上=Y
const V = (x, y, z) => new THREE.Vector3(y / 1000, z / 1000, x / 1000);
const gold = new THREE.MeshStandardMaterial({ color: '#e0a24a', metalness: .75, roughness: .32, emissive: '#5a3300', emissiveIntensity: .55 });
const clean = s => s.replace(/[^\w]/g, '');
async function load(id) {
  if (cache[id]) return cache[id];
  const [g, d] = await Promise.all([loader.loadAsync(`data/${id}.glb`), fetch(`data/${id}.json`).then(r => r.json())]);
  const root = new THREE.Group(), by = {}, mats = {};
  g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { if (o.isMesh) { let n = o; while (n && !(clean(n.name) in by) && n.parent && n.parent !== g.scene) n = n.parent; (by[clean(n.name)] ??= []).push(o); } });
  const parts = d.parts.map(([name, group, stage, mat, x, y, z], i) => {
    const p = new THREE.Group(), ms = by[clean(name)] || []; if (!ms.length) console.error('missing part', name);
    for (const o of ms) {
      const w = o.matrixWorld.clone(), src = o.material; o.removeFromParent(); o.matrixAutoUpdate = false; o.matrix.copy(w); p.add(o);
      const k = src.name || src.uuid;
      o.material = o.userData.m = mats[k] ??= (() => {
        const c = src.color.clone().convertSRGBToLinear(), b = { color: c, metalness: src.metalness, roughness: src.roughness };
        if (mat === 'paint' || mat === 'gloss') return new THREE.MeshPhysicalMaterial({ ...b, metalness: .15, roughness: .42, clearcoat: 1, clearcoatRoughness: .05 });
        if (mat === 'glass') return new THREE.MeshPhysicalMaterial({ color: '#26313a', metalness: 0, roughness: .05, transparent: true, opacity: .38, depthWrite: false });
        if (mat === 'light') return new THREE.MeshStandardMaterial({ ...b, emissive: c, emissiveIntensity: .75 });
        if (mat === 'metal') return new THREE.MeshStandardMaterial({ ...b, metalness: .85, roughness: .32 });
        return new THREE.MeshStandardMaterial(b);
      })();
      o.userData.part = i;
    }
    root.add(p);
    return { name, group, stage, p, ms, c: new THREE.Vector3(x, y, z) };
  });
  // 記録にある組む順番のまま。同じ工程の中では低い部品から
  const order = parts.map((_, i) => i).sort((a, b) => parts[a].stage - parts[b].stage || parts[a].c.z - parts[b].c.z), n = parts.length;
  order.forEach((i, k) => parts[i].s = k / n);
  for (const a of parts) {
    const o = OUTER.test(a.group), y = a.c.y, big = Math.abs(y) < 60 ? 0 : Math.sign(y);
    a.off = V(a.c.x * .42, a.c.y * .55 + big * (o ? 520 : 240), (a.c.z - 300) * .75 + (o && !big ? 760 : o ? 260 : 180));
    a.far = a.off.clone().multiplyScalar(1.5).add(V(0, 0, 350));
  }
  return cache[id] = { root, parts, eye: d.eye, revisions: d.revisions };
}

/* ---------- 状態 ---------- */
let car, id, mode = 'out', build = 1, target = 1, playing = false, boom = 0, picked = null, dirty = true, focus = null;
const ease = x => { x = Math.min(1, Math.max(0, x)); return 1 - (1 - x) ** 3; };
const scrub = $('#t'), fill = e => e.style.setProperty('--p', `${100 * (e.value - e.min) / (e.max - e.min || 1)}%`);
const W = .09;
function pose() {
  if (!car) return; let n = 0; const T1 = build * (1 + W);
  for (const a of car.parts) {
    const u = (T1 - a.s) / W, on = u > 0; a.p.visible = on; if (!on) continue; if (u >= .5) n++;
    const e = 1 - ease(u); a.p.position.set(a.far.x * e + a.off.x * boom, a.far.y * e + a.off.y * boom, a.far.z * e + a.off.z * boom);
  }
  $('#count').innerHTML = `${n}<small>/ ${car.parts.length} ${t.parts}</small>`;
}
function skin() {
  for (const a of car.parts) for (const o of a.ms) o.material = mode !== 'ray' || a.group.startsWith('wheel_') ? o.userData.m : a.group === 'drive' ? gold : ghost;
}
const wide = () => innerWidth > 820;
function shot(m, jump) {
  const v = CARS[id].size, k = wide() ? .95 : .9, far = m === 'boom' ? 1.62 : 1;
  let p, a, f = 30;
  if (m === 'seat') { const [x, y, z] = car.eye; a = V(x + 800, y * .72, z - 170); p = V(x, y, z); f = wide() ? 70 : 84; }
  else if (m === 'ray') { p = new THREE.Vector3(8.6, 2.0, 1.5).multiplyScalar(v * k); a = new THREE.Vector3(0, .6, 0); }
  else { p = new THREE.Vector3(5.9, 1.75, 5.9).multiplyScalar(v * k * far); a = new THREE.Vector3(0, m === 'boom' ? 1.0 : wide() ? .78 : .62, 0); }
  focus = { p, a, f, p0: cam.position.clone(), a0: ctl.target.clone(), f0: cam.fov, t: jump || still ? 1 : 0 };
}
function setMode(m, jump) {
  mode = m; document.body.dataset.mode = m; document.querySelectorAll('#modes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === m)); skin(); shot(m, jump); dirty = true;
  ctl.maxPolarAngle = m === 'seat' ? 2.2 : 1.54;
}
function setPlay(on) { playing = on; $('#play').textContent = on ? t.pause : t.play; }
async function setCar(k, first) {
  if (k === id) return; id = k; const c = CARS[k], my = k; document.body.dataset.car = k;
  document.querySelectorAll('#cars button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k));
  $('#name').textContent = c.name; $('#where').textContent = c[L].where + (L === 'ja' ? '｜' : ' · ') + c.model; $('#idea').textContent = c[L].idea; $('#picked').textContent = '';
  $('#spec').innerHTML = c[L].spec.map(([v, u, n]) => `<div><dt>${n}</dt><dd>${v}<small>${u}</small></dd></div>`).join('');
  $('#whyT').innerHTML = c[L].why.map(([a, b]) => `<p><b>${a}</b><span>${b}</span></p>`).join('');
  const v = $('#v'); v.pause(); v.src = `media/${k}-making.mp4`; v.poster = `media/${k}-poster.jpg`; v.setAttribute('aria-label', `${c.name} ${t.filmH}`);
  $('#cmd').textContent = `git clone https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery\ncd ai-rally-cars-cadquery\nuv sync\ncd cars/${k}\nuv run python car.py`;
  $('#src').href = `https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/tree/main/cars/${k}`;
  const u = new URL(location); u.searchParams.set('car', k); history.replaceState(null, '', u); u.searchParams.set('lang', L === 'ja' ? 'en' : 'ja'); $('#lang').href = u.search; $('#lang').textContent = t.other; $('#lang').hreflang = L === 'ja' ? 'en' : 'ja';
  $('#load').textContent = t.loading;
  try { const got = await load(k); if (my !== id) return; if (car) scene.remove(car.root); car = got; scene.add(car.root); $('#load').textContent = ''; }
  catch (e) { console.error(e); $('#load').textContent = t.failed; return; }
  const r = $('#r'); r.max = car.revisions.length - 1; r.value = 0; rev();
  picked = null; boom = 0; const want = first && q.get('mode'); setMode(t.modes[want] ? want : 'out', first);
  if (first && q.has('t') || still) { build = +(q.get('t') ?? 1); setPlay(false); } else { build = 0; setPlay(true); }
  if (want === 'boom') boom = 1;
  dirty = true;
}
function rev() {
  const r = $('#r'), i = +r.value, [n, p, note] = car.revisions[i], rows = Math.ceil(car.revisions.length / 6), s = $('#shot'); fill(r);
  s.style.backgroundImage = `url(data/${id}-revisions.webp)`; s.style.backgroundPosition = `${i % 6 * 20}% ${rows > 1 ? Math.floor(i / 6) / (rows - 1) * 100 : 0}%`;
  $('#rn').textContent = t.rev(n, p); $('#rnote').textContent = note; $('#rnote').lang = 'ja'; s.setAttribute('aria-label', `${CARS[id].name} ${t.rev(n, p)}`); r.setAttribute('aria-valuetext', t.rev(n, p));
}

/* ---------- 操作 ---------- */
$('#cars').innerHTML = Object.entries(CARS).map(([k, c]) => `<button type="button" data-k="${k}" style="--c:${c.color}"><b>${c.name}</b><span>${c[L].where}</span></button>`).join('');
$('#modes').innerHTML = Object.entries(t.modes).map(([k, n]) => `<button type="button" data-m="${k}">${n}</button>`).join('');
$('#cars').onclick = e => { const b = e.target.closest('button'); if (b) setCar(b.dataset.k); };
$('#modes').onclick = e => { const b = e.target.closest('button'); if (b && car) { if (build < 1) { build = 1; setPlay(false); } setMode(b.dataset.m); } };
$('#play').onclick = () => { if (!car) return; if (playing) return setPlay(false); if (build >= 1) build = 0; if (mode !== 'out') setMode('out'); setPlay(true); };
scrub.oninput = () => { setPlay(false); build = scrub.value / 1000; if (mode === 'boom' || mode === 'seat') setMode('out'); dirty = true; };
$('#r').oninput = rev;
let down;
canvas.onpointerdown = e => { down = [e.clientX, e.clientY]; focus = null; };
canvas.onpointerup = e => {
  if (!car || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return; const b = canvas.getBoundingClientRect(), ray = new THREE.Raycaster();
  ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), cam);
  const h = ray.intersectObject(car.root, true).find(h => { for (let o = h.object; o; o = o.parent) if (!o.visible) return false; return h.object.material !== ghost; });
  $('#picked').textContent = h ? t.picked + car.parts[h.object.userData.part].name : '';
};
function size() {
  const w = canvas.clientWidth, h = canvas.clientHeight; if (canvas.width !== Math.floor(w * R.getPixelRatio()) || canvas.height !== Math.floor(h * R.getPixelRatio())) { R.setSize(w, h, false); cam.aspect = w / h; dirty = true; }
  // 広い画面では左の文字を避けて、車を少し右へ寄せる
  if (wide() && mode !== 'seat') cam.setViewOffset(w, h, -w * .045, h * .02, w, h); else cam.clearViewOffset(); cam.updateProjectionMatrix();
}
let last = performance.now(), seen = true;
new IntersectionObserver(e => seen = e[0].isIntersecting).observe(canvas);
R.setAnimationLoop(now => {
  const dt = Math.min(.05, (now - last) / 1000); last = now; if (!seen || !car) return; size();
  if (playing) { build = Math.min(1, build + dt / 13); if (build >= 1) setPlay(false); dirty = true; }
  const want = mode === 'boom' ? 1 : 0; if (Math.abs(boom - want) > .001) { boom = still ? want : boom + (want - boom) * Math.min(1, dt * 4); dirty = true; } else if (boom !== want) { boom = want; dirty = true; }
  if (focus) { focus.t = Math.min(1, focus.t + dt / 1.1); const e = focus.t * focus.t * (3 - 2 * focus.t); cam.position.lerpVectors(focus.p0, focus.p, e); ctl.target.lerpVectors(focus.a0, focus.a, e); cam.fov = focus.f0 + (focus.f - focus.f0) * e; if (focus.t >= 1) focus = null; }
  ctl.autoRotate = !still && !q.has('t') && mode !== 'seat' && !focus; if (dirty) { pose(); scrub.value = Math.round(build * 1000); fill(scrub); dirty = false; }
  ctl.update(); R.render(scene, cam); document.body.dataset.ready = id;
});
setPlay(false); cam.position.set(6, 2, 6);
setCar(CARS[q.get('car')] ? q.get('car') : 'kagari86', true);
