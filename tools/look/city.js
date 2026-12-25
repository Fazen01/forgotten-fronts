// The city: await (await import('/tools/look/city.js')).start(), then C([[label, from x, y, z, to x, y, z], ...], cols, rows): heights above the ground
await import('/tools/look/look.js');
window.C = (list, cols = 2, rows = 2, crop = [0, 0, 1, 1]) => { const ff = window.ff, G = window.G, g = G.pane().getContext('2d'); list.forEach(([l, x, y, z, tx, ty, tz], i) => { G.eye(x, y, z, tx, ty, tz); ff.player.body.teleport({ x, y: ff.ph.terrain.height(x, z) + 0.1, z }); G.run(0.12); G.shot(g, i, cols, rows, crop, l); }); return 'ok'; };
export const start = async () => (await import('/tools/look/go.js')).go(18);
