// The real jungle map from fixed spots: await (await import('/tools/look/island_map.js')).start(), then await V('river') or V([[x, z, toX, toZ, eye, height looked at], ...])
export const SETS = {
  first: [[-60, -50, 8, -78, 1.7, 4], [27, -31, 8, -60, 1.7, 3], [-4, 58, 2, 8, 1.7, 2], [-16, 72, 4, -76, 1.7, 5]],
  river: [[-40, 30, -10, 8, 1.7, 2], [24, -22, 14, 6, 1.7, 2], [-46, 76, -30, 40, 1.7, 1], [46, 60, 20, 30, 1.7, 1]],
  village: [[14, 8, -14, 6, 1.65, 2], [-16, 14, 12, -2, 1.65, 2], [30, 4, 4, 8, 1.65, 2], [-1, 27, 4, -2, 1.65, 2]],
  bases: [[-96, -18, -120, -22, 1.65, 2], [-172, 40, -172, 10, 1.65, 2], [128, -20, 108, -14, 1.65, 2.5], [172, 40, 172, 8, 1.65, 2.5]],
  field: [[128, -40, 180, -44, 1.65, 2], [134, -38, 120, 80, 1.65, 14], [150, -30, 142, -3, 1.65, 3], [92, -30, 104, -14, 1.65, 3]],
  south: [[-20, -76, -60, 60, 1.65, 12], [60, -70, 40, -200, 1.65, 4], [66, 4, 60, 120, 1.65, 14], [-70, -40, -90, 90, 1.65, 14]],
  wild: [[-50, -44, -46, -30, 1.65, 3], [-4, 120, 4, 90, 1.65, 1.5], [-120, 60, -90, 84, 1.65, 3], [70, -30, 60, -60, 1.65, 3]],
  ridge: [[8, 100, -40, 0, 1.65, -8], [0, 96, 0, 80, 1.65, 1], [0, 72, 0, 0, 1.65, -10], [14, 96, 70, 40, 1.65, -6]],
};
export const start = async () => { await (await import('/tools/look/go.js')).go(20); const { ready, sheet } = await import('/tools/look/sheet.js'); await ready(); window.V = async (l, cols = 2) => { const i = await sheet(typeof l === 'string' ? SETS[l] : l, cols), e = document.getElementById('sheet'); e.style.inset = '0 auto auto 0'; e.style.width = innerWidth + 'px'; e.style.height = Math.round((innerWidth * e.height) / e.width) + 'px'; return JSON.stringify(i.map((q) => q.slice(1))); }; return 'ready'; };
SETS.lawns = [[-30, 60, 10, 50, 1.65, 1.5], [2, 62, 2, 20, 1.65, 2], [-30, -26, 10, -34, 1.65, 1.5], [-110, 66, -84, 82, 1.65, 1.5]];
SETS.bridges = [[-40, 26, -24, 12, 1.65, 1], [-28, 24, -26, 12, 1.0, 1.2], [42, 6, 24, 4, 1.65, 1.2], [30, 16, 28, 3, 0.9, 1.2]];
SETS.air = [[-60, 120, 0, 0, 40, 0], [90, 60, 20, -20, 45, 0], [-150, -20, -60, 0, 40, 0], [60, -110, 10, -40, 30, 0]];
