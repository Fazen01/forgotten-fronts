// What jumps when you walk? Takes a step, draws the same view twice: once with everything as it should be there, once with one part still as it was a step ago. What differs is what that part does by itself.
// await (await import('/tools/look/sheet.js')).ready(); await (await import('/tools/look/steady.js')).steady('path')
const L = 640, H = 400; let cv, cx; const grab = () => { cv ??= Object.assign(document.createElement('canvas'), { width: L, height: H }); cx ??= cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(ff.stage.gl.domElement, 0, 0, L, H); return cx.getImageData(0, 0, L, H).data; };
const diff = (a, b, map) => { let n = 0, s = 0; for (let i = 0; i < a.length; i += 4) { const d = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); s += d; if (d > 14) { n++; if (map) map[i / 4]++; } } return [100 * n / (L * H), s / (L * H)]; };
export const steady = async (spot, step = 0.25, count = 10, parts = null, map = null) => {
  const { stage: st, jungle: j, meadow: m, loop } = ff, [x0, z0, x1, z1, up = 1.65, ty = 1.6] = typeof spot === 'string' ? SPOTS[spot] : spot, D = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / D, uz = (z1 - z0) / D, hf = ff.ph.terrain, sum = {}, auto = st.gl.shadowMap.autoUpdate, cam = st.cam;
  at(x0, z0, x1, z1, up, ty); const life = [j.life, j.motes]; for (const o of life) if (o) o.group && (o.group.visible = false);
  const place = (k) => { const x = x0 + ux * step * k, z = z0 + uz * step * k; cam.position.set(x, hf.height(x, z) + up, z); cam.up.set(0, 1, 0); cam.lookAt(x + ux * 20, hf.height(x0, z0) + up + (ty - up) * 20 / D, z + uz * 20); cam.updateMatrixWorld(true); }, T = 1000, me = { x: x0, y: -50, z: z0 };
  const PARTS = { plants: () => j.update(cam, T, me), grass: () => m?.frame(cam), ground: () => ff.terrain.update(cam, st.reach), casters: null }, names = parts ?? ['nothing', 'plants', 'grass', 'ground', 'shadows'];
  const hooks = st.hooks.splice(0), draw = (shadow = true) => { st.gl.shadowMap.autoUpdate = shadow; st.gl.shadowMap.needsUpdate = shadow; st.farAge = 99; st.frame(0, 1); st.gl.shadowMap.autoUpdate = auto; };
  try { for (let k = 1; k <= count; k++) { place(k); for (const p of ['plants', 'grass', 'ground']) PARTS[p](); draw(); draw(); const right = grab().slice();
    for (const n of names) { if (n === 'shadows') { place(k - 1); for (const p of ['plants', 'grass', 'ground']) PARTS[p](); draw(); place(k); for (const p of ['plants', 'grass', 'ground']) PARTS[p](); draw(false); } else { if (PARTS[n]) { place(k - 1); PARTS[n](); } place(k); draw(); if (PARTS[n]) { place(k); } }
      const [a, b] = diff(right, grab(), map?.[n]); (sum[n] ??= [0, 0, 0]); sum[n][0] += a / count; sum[n][1] += b / count; sum[n][2] = Math.max(sum[n][2], a); for (const p of ['plants', 'grass', 'ground']) PARTS[p](); draw(); } if (k % 2 === 0) await new Promise((r) => setTimeout(r)); } }
  finally { st.hooks.push(...hooks); for (const o of life) if (o) o.group && (o.group.visible = true); }
  return Object.entries(sum).map(([k, [a, b, c]]) => `${k}: ${a.toFixed(3)} % of the dots (most ${c.toFixed(2)} %), mean ${b.toFixed(3)}`).join(' | ');
};
