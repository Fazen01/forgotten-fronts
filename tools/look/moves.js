// How soldiers move, as rows of moments: await (await import('/tools/look/moves.js')).start(x, z); await MV.rows('name', ['bolt', 'clip', 'mag', …]); pictures go to the catcher on port 5199.
export const start = async (x = 120, z = -40) => {
  const F = await import('/tools/look/falls.js'); if (!window.FL) await F.start(x, z); const M = window.M;
  /** nation, class, pose; then what happens at which second */
  const CASES = {
    idle: ['us', 'rifle', {}, 9, {}], bolt: ['us', 'rifle', { aim: true }, 1.35, { 0: (m) => m.shot(1) }], boltlow: ['jp', 'rifle', { aim: true, stance: 'prone' }, 1.35, { 0: (m) => m.shot(1) }], clip: ['us', 'rifle', {}, 2.4, { 0: (m) => m.busy(true) }], mag: ['us', 'smg', {}, 2.2, { 0: (m) => m.busy(true) }], pan: ['su', 'mg', {}, 2.2, { 0: (m) => m.busy(true) }], top: ['jp', 'mg', { stance: 'crouch' }, 2.2, { 0: (m) => m.busy(true) }],
    toss: ['us', 'rifle', {}, 1.35, { 0: (m) => m.toss() }], start: ['us', 'rifle', { walk: true }, 1.2, { 0.05: (m, o) => (o.v = 5.8) }], stop: ['us', 'rifle', { walk: true, v: 5.8 }, 1.2, { 0.1: (m, o) => (o.v = 0) }], turn: ['us', 'rifle', { walk: true, v: 5.4, turn: 2.4 }, 1.4, {}], walk: ['us', 'rifle', { v: 1.6 }, 1.1, {}], run: ['us', 'rifle', { v: 3.6 }, 0.8, {}], sprint: ['us', 'rifle', { v: 5.8 }, 0.62, {}], jpsprint: ['jp', 'smg', { v: 5.8 }, 0.62, {}],
    crouchwalk: ['us', 'smg', { v: 1.8, stance: 'crouch' }, 1, {}], crawl: ['us', 'rifle', { v: 0.7, stance: 'prone' }, 1.6, {}], hit: ['us', 'rifle', { aim: true }, 0.7, { 0.05: (m, o) => m.flinch({ x: Math.sin(o.yaw) * 2.6, y: 0, z: Math.cos(o.yaw) * 2.6 }, 0.45) }], side: ['us', 'rifle', { side: 3, aim: true }, 0.9, {}], back: ['us', 'rifle', { v: -2, aim: true }, 1, {}],
    land: ['us', 'rifle', {}, 1.1, { 0: (m, o) => { o.air = true; o.vy = 3.6; o.up = 0.01; } }],
  };
  window.MV = {
    async rows(name, list, { cols = 9, w = 222, h = 200, yaw = Math.PI * 0.62, dist = 1.75 } = {}) {
      const src = document.getElementById('view'), c = document.createElement('canvas'); c.width = w * cols; c.height = h * list.length; const g = c.getContext('2d');
      for (const [row, id] of list.entries()) {
        const [n, cls, pose, dur, then] = CASES[id]; M.clear(); const o = await M.put(n, cls, { x: 0, z: 0, yaw, ...pose }); for (let i = 0; i < 80; i++) M.tick(1 / 60); let t = 0, k = 0, done = new Set(), last = 0;
        const step = (dt) => { for (const [s, f] of Object.entries(then)) if (!done.has(s) && t >= +s) { done.add(s); f(o.m, o); } if (o.vy !== undefined) { o.vy -= 9.81 * dt; o.up += o.vy * dt; if (o.up <= 0) { o.up = 0; o.vy = undefined; o.air = false; } } M.lift = o.up ?? 0; M.tick(dt); t += dt; }; const H = ff.ph.terrain;
        const snap = () => { const j = o.m.p[0], jy = Math.max(0.45, j.y - H.height(j.x, j.z)); G.eye(j.x + dist, 0.9 + jy * 0.4, j.z + 0.9, j.x, jy * 0.95, j.z); const was = M.dolls; M.dolls = []; G.run(1 / 60); M.dolls = was; const W = src.width, Hh = src.height, sw = Hh * (w / h); g.drawImage(src, (W - sw) / 2, 0, sw, Hh, k * w, row * h, w - 1, h - 1); g.fillStyle = '#ff0'; g.font = '12px sans-serif'; g.fillText((k ? '' : id + ' ') + t.toFixed(2), k * w + 4, row * h + 13); k++; };
        while (k < cols) { const want = (dur * k) / (cols - 1); while (t < want - 1e-6) step(1 / 60); snap(); last = t; }
      }
      M.clear(); M.lift = 0; const b = await new Promise((r) => c.toBlob(r, 'image/png')); await fetch('http://127.0.0.1:5199/' + name + '.png', { method: 'POST', body: b }); return list.length;
    },
  }; return 'ready';
};
