// The broken ship from fixed spots, inside and out: await (await import('/tools/look/ship.js')).start(), then await S('out') and look at the page. Points on board are written in the ship's own measures (tools/blender/laiva.py): X along her, Y to port, Z above the keel.
const Q = Math.sin(0.16), C = Math.cos(0.16), R = Math.PI / 180, D = 8.2, Z1 = D + 2.55, Z2 = Z1 + 2.42, F = D + 2.35;
const at = (u, v) => [6 + u * C + v * Q, -78 - u * Q + v * C], half = (px, pz, pitch, roll) => (X, Y, Z) => { const a = roll * R, b = pitch * R; let x = X - px, y = Y, z = Z - D; [y, z] = [y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)]; [x, z] = [x * Math.cos(b) - z * Math.sin(b), x * Math.sin(b) + z * Math.cos(b)]; return [...at(y, x + px), z + pz]; };
const h = { a: half(-5.5, 6.2, 3, 6), b: half(5.5, 4.7, 3, -8), c: (X, Y, Z) => [...at(Y, X), Z] };
const see = (k, p, q) => { const a = h[k](...p), b = h[k](...q), g = ff.ph.terrain; return [a[0], a[1], b[0], b[1], a[2] - g.height(a[0], a[1]), b[2] - g.height(b[0], b[1])]; }, eye = (k, X, Y, tx, ty, tz, up = 1.62) => { const p = h[k](X, Y, 0), g = ff.ph.terrain.height(p[0], p[1]), q = h[k](tx, ty, tz); return [p[0], p[1], q[0], q[1], up, q[2] - ff.ph.terrain.height(q[0], q[1])]; };
export const SETS = {
  out: () => [eye('c', 14, 34, -4, 0, 7), eye('c', 10, -33, -10, 0, 6), see('c', [-44, 24, 5], [-26, 0, 6]), see('c', [-20, -27, 7], [-24, 0, 6])],
  gap: () => [eye('c', 1, 14, 0, -4, 3), eye('c', 0, -15, 0, 4, 3), eye('c', 2.5, 0, -12, 0, 4.2), eye('c', -2.2, 1, 12, 0, 4)],
  hold: () => [eye('a', -6.8, 1, -14.5, 1, 4), eye('a', -16, 3, -27, -1, 4), eye('a', -27, 3.6, -15, -1, 5), eye('b', 6.6, 0, 15, 0, 5.4)],
  engine: () => [see('a', [-28.6, -3.2, D - 2.5], [-38, .6, D - 3.6]), see('a', [-38.2, -4.8, D - 2.5], [-30, .4, D - 3.4]), see('a', [-34, -2.4, D - 2.5], [-29, 1, D - 3]), see('a', [-29.6, -3.7, D + 1.4], [-37, 3, D + .6])],
  rooms: () => [see('a', [-29.4, .2, D + 1.62], [-36, 3.2, D + .9]), see('a', [-34, -.4, Z1 + 1.62], [-28.9, .9, Z1 + 1.1]), see('a', [-30.2, -2.2, Z1 + 1.62], [-34.6, 1.6, Z1 + .9]), see('b', [14.6, 2.2, D + 1.62], [17, -1.8, D + .7])],
  deck: () => [see('a', [-7.2, 3.6, D + 1.62], [-28, -1, D + 3.4]), see('a', [-33.5, 1, Z2 + 1.62], [-8, -1, D]), see('b', [6.8, -3.6, D + 1.62], [15, .6, D + 2]), see('b', [14.5, .2, F + 1.62], [18, .4, F + .5])],
  more: () => [see('a', [-41.8, -4, D + 1.62], [-36, 1.4, D + 4]), see('a', [-31.2, -5.4, Z1 + 1.62], [-6, 3, D + 1]), see('b', [18.6, -1.2, F + 1.62], [6, 1, D - 1]), eye('b', 21.5, -10, 13, 0, 9.5)],
};
export const start = async () => {
  for (let i = 0; i < 80 && !(window.ff && ff.ph && ff.ph.terrain && ff.breakView && ff.stage); i++) await new Promise((r) => setTimeout(r, 400)); const { ready, sheet } = await import('/tools/look/sheet.js'); await ready(); window.h = h; window.see = see; window.eye = eye;
  /** One set of four, or own spots; where the page is drawn 1.5 times too large, the sheet is made smaller. */
  window.S = async (n, cols = 2) => { const i = await sheet(typeof n === 'string' ? SETS[n]() : n, cols), e = document.getElementById('sheet'), k = matchMedia('(min-resolution: 1.4dppx)').matches ? 1.5 : 1; e.style.inset = '0 auto auto 0'; e.style.width = 1280 / k + 'px'; e.style.height = 800 / k + 'px'; return i.map((q) => q.slice(1)); };
};
