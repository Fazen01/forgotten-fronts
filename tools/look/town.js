// Town houses: await (await import('/tools/look/town.js')).start(), then T.look([[house, label, from x, y, z, to x, y, z], ...], cols, rows) in the coordinates of the house
await import('/tools/look/look.js');
const at = (n, k = 0) => { const s = window.G.H(n, k); return [s.at.x, s.at.z, 2 * Math.atan2(s.rot.y, s.rot.w)]; };
window.T = {
  look(list, cols = 3, rows = 2, crop = [0.1, 0, 0.8, 1]) { const ff = window.ff, G = window.G, g = G.pane().getContext('2d'), h = (a, b) => ff.ph.terrain.height(a, b); list.forEach(([n, l, x, y, z, tx, ty, tz], i) => { const o = typeof n === 'string' ? at(n) : n, c = Math.cos(o[2]), s = Math.sin(o[2]), W = (x, y, z) => { const X = o[0] + x * c - y * s, Z = o[1] - x * s - y * c; return [X, h(o[0], o[1]) - 0.03 + z - h(X, Z), Z]; }, e = W(x, y, z), t = W(tx, ty, tz); G.eye(...e, ...t); ff.player.body.teleport({ x: e[0], y: h(e[0], e[2]) + 0.1, z: e[2] }); G.run(0.12); G.shot(g, i, cols, rows, crop, l); }); return list.length; },
};
export const start = async () => (await import('/tools/look/go.js')).go(16);
