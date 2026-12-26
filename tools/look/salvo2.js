// One burst with a free view of it: await (await import('/tools/look/salvo2.js')).one([[x, z], …]) picks the tree near these places that is seen best.
export const one = async (spots, at = [4.41, 4.45, 4.52, 4.65, 4.9, 5.3, 5.8, 6.6, 8], far = 15, ty = 7) => {
  const S = await import('/tools/look/salvo.js'), b = ff.war.barrage; let best = null;
  for (const [x, z] of spots) for (const t of ff.timber.crowns(x, z, 14)) for (let k = 0; k < 24; k++) { const a = k * 0.262, cx = t.x + Math.cos(a) * far, cz = t.z + Math.sin(a) * far, y = ff.ph.terrain.height(cx, cz); if (Math.abs(y - t.y) > 3) continue; const e = { x: cx, y: y + 1.7, z: cz }; let ok = 0; for (let q = 1; q < 11; q += 1.5) if (ff.ph.clear(e, { x: t.x - (t.x - cx) * 0.04, y: t.y + q, z: t.z - (t.z - cz) * 0.04 })) ok++; const sc = ok - ff.timber.near(e, 4).length * 1.5 - ff.war.sense.leaves.between(e, { x: t.x, y: t.y + 9, z: t.z }) * 3; if (!best || sc > best.sc) best = { sc, t, cx, cz }; }
  const { t, cx, cz } = best, keep = b.crowns; b.crowns = () => [t]; const o = await S.salvo(t.x, t.z, cx, cz, 1.7, ty, at); b.crowns = keep; return JSON.stringify([o, best.sc, t.x, t.z, cx, cz]);
};
