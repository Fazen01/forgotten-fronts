// Where can one fill up with ammunition on this map, and how far is it from each flag and camp?
// (await import('/tools/look/ammo.js')).where()
export async function where() {
  for (let i = 0; i < 60 && !document.body.classList.contains('ready'); i++) await new Promise((r) => setTimeout(r, 400));
  const ff = window.ff, a = ff.area, at = ff.stores.map((s) => [s.at.x, s.at.z]), near = (x, z) => Math.round(Math.min(...at.map(([u, v]) => Math.hypot(u - x, v - z))));
  return { piles: at.length, flags: (a.war?.flags ?? []).map((f) => `${f.id} ${near(f.x, f.z)} m`).join(', '), camps: Object.entries(a.camps ?? {}).map(([k, c]) => `${k} ${near(c.x, c.z)} m`).join(', ') };
}
/** Free level places for a pile close to (x, z): at least `from` and at most `to` metres away, room for a thing of `r` metres. Best first: close to something one can hide behind. */
export function spots(x, z, from = 6, to = 18, r = 1.6) {
  const ff = window.ff, g = (u, v) => ff.ph.terrain.height(u, v), l = []; for (let u = x - to; u <= x + to; u += 1) for (let v = z - to; v <= z + to; v += 1) {
    const d = Math.hypot(u - x, v - z); if (d < from || d > to) continue; const h = [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].map(([p, q]) => g(u + p, v + q)), lean = Math.max(...h) - Math.min(...h); if (lean > 0.25) continue;
    let room = 99; for (const s of ff.broken.structures) for (const p of s.pieces) { if (p.state === 'gone') continue; for (const c of p.def.boxes) { const w = s.toWorld(c.c), e = c.h; room = Math.min(room, Math.hypot(w.x - u, w.z - v) - Math.max(e.x, e.z)); } }
    if (room < r || ff.ph.overlapsCapsule({ x: u, y: h[0] + 1.1, z: v }, 0.5, r * 0.6, 0xffffffff, null)) continue; l.push({ at: [Math.round(u), Math.round(v)], d: Math.round(d), room: +room.toFixed(1), lean: +lean.toFixed(2), y: +h[0].toFixed(2) });
  }
  return l.sort((p, q) => p.room - q.room).slice(0, 10);
}
/** Pictures of the piles closest to these places, as one sheet: await A.pictures([[x, z], ...]) */
export async function pictures(list, cols = 3, rows = 2, away = 6.5) {
  const ff = window.ff, G = window.G, g = G.pane().getContext('2d'), out = []; list.forEach(([x, z], i) => {
    const s = ff.stores.reduce((a, b) => (Math.hypot(a.at.x - x, a.at.z - z) < Math.hypot(b.at.x - x, b.at.z - z) ? a : b)).at; let e = null;
    for (let k = 0; k < 16 && !e; k++) { const a = (k * 5 * Math.PI) / 8, p = { x: s.x + Math.cos(a) * away, y: 0, z: s.z + Math.sin(a) * away }; p.y = s.y + 2.1; if (ff.ph.terrain.height(p.x, p.z) < p.y - 0.8 && ff.ph.clear(p, { x: s.x, y: s.y + 0.6, z: s.z })) e = p; }
    e ??= { x: s.x + 2, y: s.y + 5, z: s.z + 2 }; ff.player.body.teleport({ x: e.x, y: ff.ph.terrain.height(e.x, e.z) + 0.1, z: e.z }); const gr = (q) => ff.ph.terrain.height(q.x, q.z); G.eye(e.x, e.y - gr(e), e.z, s.x, s.y - gr(s), s.z); G.run(0.15); G.shot(g, i, cols, rows, [0, 0, 1, 1], `${Math.round(s.x)} ${Math.round(s.z)}`); out.push([Math.round(s.x), Math.round(s.z)]);
  }); G.eye(); return out;
}
