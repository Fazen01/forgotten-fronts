// Can you see into a hollow tree? Paints every inside surface pink and looks at each plant from all sides:
// await (await import('/tools/look/holes.js')).holes()  → per plant and version: the share of pink dots, and from where it is worst
// show(kind, version, angle, distance, eye height) draws one of those views on the screen.
import * as THREE from '/node_modules/three/build/three.module.js';
const S = 192, mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying vec3 n; void main(){ n = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec3 n; void main(){ gl_FragColor = gl_FrontFacing ? vec4(vec3(0.25 + 0.4 * max(0.0, dot(normalize(n), normalize(vec3(0.4, 0.7, 0.5))))), 1.0) : vec4(1.0, 0.0, 1.0, 1.0); }' });
const setup = () => { const sc = new THREE.Scene(), m = new THREE.Mesh(undefined, mat), top = new THREE.Mesh(undefined, mat), floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x224411 })), cam = new THREE.PerspectiveCamera(70, 1, 0.05, 200); m.frustumCulled = top.frustumCulled = false; sc.background = new THREE.Color(0x335577); sc.add(m, top, floor); return { sc, m, top, floor, cam }; };
const aim = (o, k, v, a, d, y, tilt, way) => { const plain = (g) => { const p = new THREE.BufferGeometry(); if (g) { p.setAttribute('position', g.getAttribute('position')); p.setAttribute('normal', g.getAttribute('normal')); p.setIndex(g.index); } return p; }; o.m.geometry = (k.plain ??= [0, k.wood.length - 1].map((l) => plain(k.wood[l])))[v]; o.floor.rotation.set(0, 0, 0); o.floor.quaternion.setFromAxisAngle(new THREE.Vector3(Math.cos(way), 0, Math.sin(way)), tilt); const x = Math.cos(a) * d, z = Math.sin(a) * d, n = new THREE.Vector3(0, 1, 0).applyQuaternion(o.floor.quaternion), g = -(n.x * x + n.z * z) / n.y; o.cam.position.set(x, g + y, z); o.cam.lookAt(0, Math.min(g + y, 1.0), 0); };
export const holes = async (names = null) => {
  const { gl } = ff.stage, o = setup(), rt = new THREE.WebGLRenderTarget(S, S), px = new Uint8Array(S * S * 4), out = [], was = gl.getRenderTarget(); let last = performance.now();
  for (const k of ff.jungle.kinds) if (k.wood[0] && k.trunk > 0 && (!names || names.includes(k.name))) for (const v of [0, 1]) {
    if (!k.wood[v && k.wood.length - 1]) continue; let sum = 0, n = 0, worst = [0]; const near = k.trunk + 0.35;
    for (const d of [near, near + 1, near + 3, near + 9]) for (const y of [0.35, 1.1, 1.65]) for (const [tilt, way] of [[0, 0], [0.35, 0], [0.35, 2.1], [0.35, 4.2]]) for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + 0.13; aim(o, k, v, a, d, y, tilt, way); gl.setRenderTarget(rt); gl.render(o.sc, o.cam); gl.readRenderTargetPixels(rt, 0, 0, S, S, px); let p = 0; for (let j = 0; j < px.length; j += 4) if (px[j] > 200 && px[j + 1] < 60 && px[j + 2] > 200) p++; p /= S * S; sum += p; n++; if (p > worst[0]) worst = [p, +a.toFixed(2), +d.toFixed(2), y, tilt, way];
    }
    out.push(`${k.name} v${v}: mean ${(100 * sum / n).toFixed(2)} % worst ${(100 * worst[0]).toFixed(1)} % at ${worst.slice(1).join(', ')}`); if (performance.now() - last > 200) { await new Promise((r) => setTimeout(r)); last = performance.now(); }
  }
  gl.setRenderTarget(was); rt.dispose(); return out;
};
/** Several such views on one sheet: [[kind, version, angle, distance, eye height, tilt, way], ...] */
export const show = (list, cols = 4) => {
  const { gl } = ff.stage, o = setup(), N = 400, rt = new THREE.WebGLRenderTarget(N, N, { samples: 4 }), px = new Uint8Array(N * N * 4), cv = document.createElement('canvas'), was = gl.getRenderTarget(); cv.width = cols * N; cv.height = Math.ceil(list.length / cols) * N; const c = cv.getContext('2d');
  list.forEach(([name, v, ...at], i) => { aim(o, ff.jungle.kinds.find((k) => k.name === name), v, at[0], at[1], at[2], at[3] ?? 0, at[4] ?? 0); gl.setRenderTarget(rt); gl.render(o.sc, o.cam); gl.readRenderTargetPixels(rt, 0, 0, N, N, px); const im = c.createImageData(N, N); for (let y = 0; y < N; y++) im.data.set(px.subarray((N - 1 - y) * N * 4, (N - y) * N * 4), y * N * 4); c.putImageData(im, (i % cols) * N, Math.floor(i / cols) * N); c.fillStyle = '#fff'; c.font = '20px sans-serif'; c.fillText(name + ' v' + v, (i % cols) * N + 8, Math.floor(i / cols) * N + 24); });
  gl.setRenderTarget(was); cv.id = 'sheet'; cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;object-fit:contain;background:#000;z-index:99999;visibility:visible!important'; document.getElementById('sheet')?.remove(); document.body.append(cv);
};
/** The same from the player's own eyes: walks up against real trees of a kind from all sides, standing, crouching and lying, and looks around. */
export const bump = async (name, trees = 3, ways = 12) => {
  const { gl, cam: real } = ff.stage, hf = ff.ph.terrain, j = ff.jungle, k = j.kinds.find((q) => q.name === name), list = j.plants.filter((p) => p.kind === name).filter((p, i, a) => i % Math.max(1, Math.floor(a.length / trees)) === 0).slice(0, trees), o = setup(), rt = new THREE.WebGLRenderTarget(S, S), px = new Uint8Array(S * S * 4), was = gl.getRenderTarget(), body = ff.player.body, EYE = { stand: 1.65, crouch: 1.1, prone: 0.35 }; let worst = [0], n = 0, seen = 0, last = performance.now(); aim(o, k, 0, 0, 5, 1.6, 0, 0); o.cam.near = real.near; o.cam.updateProjectionMatrix(); o.floor.rotation.set(0, 0, 0);
  for (const p of list) {
    const g = new THREE.PlaneGeometry(16, 16, 40, 40).rotateX(-Math.PI / 2), q = g.getAttribute('position'); for (let i = 0; i < q.count; i++) q.setXYZ(i, q.getX(i) + p.x, hf.height(q.getX(i) + p.x, q.getZ(i) + p.z), q.getZ(i) + p.z); o.floor.geometry = g; o.m.position.set(p.x, p.y, p.z); o.m.scale.setScalar(p.scale); if (p.q) o.m.quaternion.set(...p.q); else o.m.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), p.rot); o.m.updateMatrixWorld();
    for (const stance of ['stand', 'crouch', 'prone']) for (let i = 0; i < ways; i++) {
      const a = (i / ways) * Math.PI * 2 + 0.1, x = Math.cos(a), z = Math.sin(a), r = 4.5; body.teleport({ x: p.x + x * r, y: hf.height(p.x + x * r, p.z + z * r) + 0.05, z: p.z + z * r }); for (let t = 0; t < (stance === 'stand' ? 150 : 330); t++) { body.step(1 / 60, { x: -x, z: -z, sprint: false, jump: false, stance }); ff.ph.fixed(1 / 60); }
      for (const v of [0, 1]) { o.m.geometry = k.plain[v]; for (const turn of [0, 0.9, -0.9, 1.8, -1.8]) for (const tip of [-0.5, 0.1]) { o.cam.position.set(body.pos.x, body.pos.y + EYE[stance], body.pos.z); o.cam.lookAt(body.pos.x - Math.cos(a + turn), body.pos.y + EYE[stance] + tip, body.pos.z - Math.sin(a + turn)); gl.setRenderTarget(rt); gl.render(o.sc, o.cam); gl.readRenderTargetPixels(rt, 0, 0, S, S, px); let c = 0; for (let b = 0; b < px.length; b += 4) if (px[b] > 200 && px[b + 1] < 60 && px[b + 2] > 200) c++; c /= S * S; n++; if (c > 0.002) seen++; if (c > worst[0]) worst = [c, stance, v, +a.toFixed(2), turn, tip, Math.hypot(body.pos.x - p.x, body.pos.z - p.z).toFixed(2), [p.x.toFixed(1), p.z.toFixed(1)].join(' ')]; } }
      if (performance.now() - last > 200) { await new Promise((q) => setTimeout(q)); last = performance.now(); }
    }
    g.dispose();
  }
  gl.setRenderTarget(was); rt.dispose(); return `${name}: ${seen} of ${n} looks see the inside, worst ${(100 * worst[0]).toFixed(1)} % ${worst.slice(1).join(' ')}`;
};
