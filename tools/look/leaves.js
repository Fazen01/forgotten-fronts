// How much of a man can really be seen through a plant, next to what the bots think (src/ai/Leaves.ts). await import('/tools/look/look.js'); await G.begin(); await import('/tools/look/leaves.js'); then await P.kind('shrub', 6)
const ff = window.ff, G = window.G, T = await import('/node_modules/.vite/deps/three.js');
const mark = new T.Mesh(new T.BoxGeometry(0.46, 1.15, 0.3), new T.MeshBasicMaterial({ color: 0xffffff, fog: false })); mark.frustumCulled = false; mark.visible = false; ff.stage.scene.add(mark);
const c = document.createElement('canvas'), W = 640, H = 400, g = (c.width = W, c.height = H, c.getContext('2d', { willReadFrequently: true }));
const snap = (col, top) => { mark.material.color.set(col); mark.material.depthTest = !top; mark.material.transparent = !!top; mark.material.needsUpdate = true; mark.renderOrder = top ? 999 : 0; G.run(1 / 60); const v = document.getElementById('view'); g.drawImage(v, v.width * 0.4, v.height * 0.3, v.width * 0.2, v.height * 0.4, 0, 0, W, H); return g.getImageData(0, 0, W, H).data; };
const diff = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (a[i] - a[i + 1] > 70 && a[i + 2] - a[i + 1] > 70 && b[i + 1] - b[i] > 70 && b[i + 1] - b[i + 2] > 70) n++; return n; };
window.P = {
  /** Look at a man behind plants of this kind from d metres. Returns [seen share, share the bots expect] for each. */
  async kind(n, many = 6, d = 14, behind = 0.8, side = 0) {
    const L = ff.leaves ?? ff.sense.leaves, h = (x, z) => ff.ph.terrain.height(x, z), out = []; let tried = 0;
    for (const { p, k } of L.plants) {
      if (p.n !== n || out.length >= many || Math.abs(p.x) > 230 || Math.abs(p.z) > 230) continue; if (tried++ > 400) break; const near = L.plants.filter((q) => q.p !== p && Math.hypot(q.p.x - p.x, q.p.z - p.z) < 5).length; if (near) continue;
      for (const a of [0.4, 2.5, 4.6]) { const r = k.r * p.s * 0.6 + behind, ux = Math.cos(a), uz = Math.sin(a), sx = -uz * side, sz = ux * side, t = { x: p.x + ux * r + sx, z: p.z + uz * r + sz }, e = { x: p.x - ux * d, z: p.z - uz * d }, ey = h(e.x, e.z) + 1.65, ty = h(t.x, t.z) + 1.15; if (L.plants.some((q) => q.p !== p && [0.2, 0.4, 0.6, 0.8].some((f) => Math.hypot(q.p.x - e.x - (t.x - e.x) * f, q.p.z - e.z - (t.z - e.z) * f) < 3)) || !ff.ph.clear({ x: e.x, y: ey, z: e.z }, { x: t.x, y: ty + 0.3, z: t.z })) continue;
        mark.position.set(t.x, ty, t.z); mark.rotation.y = Math.atan2(ux, uz); mark.visible = true; G.eye(e.x, 1.65, e.z, t.x, 1.15, t.z); ff.player.body.teleport({ x: e.x, y: h(e.x, e.z) + 0.1, z: e.z }); G.run(0.15); const seen = diff(snap(0xff00ff), snap(0x00ff00)), all = diff(snap(0xff00ff, true), snap(0x00ff00, true)); let want = 0, m = 0; for (let i = -2; i <= 2; i++) for (let j = -3; j <= 3; j++) { want += Math.exp(-L.between({ x: e.x, y: ey, z: e.z }, { x: t.x - uz * i * 0.09, y: ty + j * 0.16, z: t.z + ux * i * 0.09 }, 9)); m++; } out.push([+(seen / Math.max(1, all)).toFixed(2), +(want / m).toFixed(2), all]); break; }
    } mark.visible = false; return out;
  },
};
