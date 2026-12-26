// The things of the island map, one after another: await (await import('/tools/look/island.js')).start(), then await I('maja_a'). Views are written in the model's own measures: x, z (as in the game), height, then what to look at.
const place = (n, k = 0) => ff.broken.structures.filter((s) => s.def.name === n)[k];
const spot = (s, v) => { const p = s.toWorld({ x: v[0], y: v[1], z: v[2] }), q = s.toWorld({ x: v[3], y: v[4], z: v[5] }), g = ff.ph.terrain; return [p.x, p.z, q.x, q.z, p.y - g.height(p.x, p.z), q.y - g.height(q.x, q.z)]; };
/** Round the outside from four corners, r metres away, looking at height m. */
export const round = (r, up = 1.7, m = 1.5) => [[r * .8, up, r * .75, 0, m, 0], [-r * .85, up, r * .6, 0, m, 0], [r * .7, up, -r * .8, 0, m, 0], [-r * .7, up, -r * .75, 0, m, 0]];
export const start = async () => {
  const ship = await import('/tools/look/ship.js'); await ship.start(); window.round = round; window.place = place; window.sp = (n, v) => spot(typeof n === 'string' ? place(n) : n, v); window.big = () => { const e = document.getElementById('sheet'); e.style.width = '100%'; e.style.height = '100%'; };
  /** Several things on one sheet: await M(['maja_a', [from, to]], ...). */
  window.M = async (l, cols = 2) => { const r = await S(l.map(([n, v]) => sp(n, v)), cols); big(); return JSON.stringify(r); };
  window.I = async (n, views = round(9), cols = 2, k = 0) => { const s = typeof n === 'string' ? place(n, k) : n; if (!s) return 'no ' + n; return S(views.map((v) => spot(s, v)), cols); };
};
