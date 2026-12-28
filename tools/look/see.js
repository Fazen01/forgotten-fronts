// A sheet of pictures from anywhere on a map, in world coordinates: window.RES = await (await import('/tools/look/see.js')).see(), then
// SEE([['name', ...GR(x, z, 1.7), ...GR(tx, tz, 1)], ...], cols, rows). GR = metres above the ground, AT('model', which) = places in front of and round a model.
export const see = async () => {
  const ready = await (await import('/tools/look/go.js')).go(30), ff = window.ff, h = (a, b) => ff.ph.terrain.height(a, b);
  /** Each: [name, eye x, y, z, target x, y, z, what to do before]. */
  window.SEE = (list, cols = 3, rows = 2, crop = [0.1, 0, 0.8, 1], dt = 0.12) => { const g = G.pane().getContext('2d'); list.forEach((v, i) => { const [l, x, y, z, tx, ty, tz] = v; G.eye(x, y - h(x, z), z, tx, ty - h(tx, tz), tz); ff.player.body.teleport({ x, y: window.FEET?.(x, y, z) ?? h(x, z) + 0.1, z }); v[7]?.(); G.run(dt); G.shot(g, i, cols, rows, crop, l); }); return 'ok'; };
  window.GR = (x, z, u) => [x, h(x, z) + u, z];
  window.AT = (n, i = 0) => { const s = ff.broken.structures.filter((s) => s.def.name === n)[i]; return (x, y, z) => { const p = s.toWorld({ x, y, z }); return [p.x, p.y, p.z]; }; };
  if (new URLSearchParams(location.search).get('area') === 'greatwall') { const Q = (window.Q = await import('/src/maps/greatwall.ts')); /* half (1 north, -1 south), metres along the Wall, beside its middle, above the way or the ground */ window.PP = (k, s, off, y) => { const p = Q.beyond(s, off); return [p.x * k, Q.way(s) + y, p.z * k]; }; window.OFF = (k, s, off, u) => { const p = Q.beyond(s, off); return window.GR(p.x * k, p.z * k, u); }; ff.sea.time = 200; }
  return ready;
};
