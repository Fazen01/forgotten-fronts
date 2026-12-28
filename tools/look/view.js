/** Pictures at absolute heights: V([[name, x, y, z, toX, toY, toZ], ...], columns). */
const { ready } = await import('/tools/look/again.js'); await ready();
window.V = (l, c = 2) => W(l.map(([n, x, y, z, a, b, d]) => [n, x, z, a, d, y - ff.hf.height(x, z), b - ff.hf.height(a, d)]), c);
/** Hold the fog at a height. */ window.FOG = (top, k = 1) => { const f = ff.sea; f.step = () => { f.top = top; f.thick = (2.35 / f.def.sight) * k; }; };
/** The same view at several moments: await SEQ([[value], ...] , (value) => ..., [x, y, z, toX, toY, toZ], columns). */
window.SEQ = async (values, set, [x, y, z, a, b, d], c = 3) => { const v = document.getElementById('view'); WALL.hide(); const h = ff.hf.height(x, z), names = []; for (const [i, q] of values.entries()) { set(q); ff.player.body.teleport({ x, y: h + 0.05, z }); for (let k = 0; k < 4; k++) { G.eye(x, y - h, z, a, b - ff.hf.height(a, d), d); G.run(0.05); } const n = 'seq' + i, bl = await new Promise((r) => { G.eye(x, y - h, z, a, b - ff.hf.height(a, d), d); G.run(0.02); v.toBlob(r, 'image/jpeg', 0.9); }); await fetch('http://127.0.0.1:5199/' + n + '.png', { method: 'POST', body: bl }); names.push(n); } await WALL.show(names, c); };
