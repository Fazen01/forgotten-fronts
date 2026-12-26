// How soldiers fall, as rows of moments: await (await import('/tools/look/falls.js')).start(x, z); await FL.rows('name', ['chest', 'head', …]); pictures go to the catcher on port 5199.
export const start = async (x = 132, z = -40) => {
  await (await import('/tools/look/go.js')).go(20); if (!window.M) await import('/tools/look/men.js'); await (await import('/tools/look/sheet.js')).ready?.(); const M = window.M; M.at = { x, z }; M.cam = null; G.hide?.(); ff.stage.view.visible = false; document.querySelector('#start')?.style.setProperty('display', 'none'); ff.men.group.visible = true; ff.player.body.teleport({ x: x + 6, y: ff.ph.terrain.height(x + 6, z - 16) + 0.1, z: z - 16 });
  const S = Math.sin, C = Math.cos;
  /** pose, where he is hit (joint, height above it), which way the shot goes (0 = from the front, 90 = from his right …), how hard, how fast he runs */
  const CASES = { chest: [{ aim: true }, 2, 0.05, 0, 2.6], back: [{}, 2, 0.05, 180, 2.6], side: [{ aim: true }, 1, 0.05, 90, 2.6], head: [{ aim: true }, 3, 0.12, 0, 2.6], headrun: [{ v: 5.6 }, 3, 0.12, 0, 2.6], run: [{ v: 5.6 }, 2, 0.05, 20, 2.6], runback: [{ v: 5.6 }, 2, 0.05, 180, 2.6], runleg: [{ v: 5.6 }, 11, 0.0, 40, 2.6], leg: [{ aim: true }, 11, 0.0, 0, 2.6], belly: [{ v: 1.6 }, 1, 0.0, -20, 2.2], crouch: [{ stance: 'crouch', aim: true }, 2, 0.05, 0, 2.6], crouchrun: [{ stance: 'crouch', v: 2.2 }, 2, 0.05, 70, 2.6], prone: [{ stance: 'prone', aim: true }, 3, 0.05, 0, 2.6], burst: [{ aim: true }, 2, 0.05, 10, 4.5], blast: [{ v: 3 }, null, 0, 30, 7], shoulder: [{ aim: true }, 4, 0.0, 0, 2.6] };
  window.FL = {
    async rows(name, list, { times = [0, 0.13, 0.27, 0.42, 0.6, 0.85, 1.2, 1.8, 3.2], yaw = Math.PI * 0.62, w = 222, h = 200, seed = 1, n = 'us', cls = 'rifle', dist = 1.75 } = {}) {
      const src = document.getElementById('view'), c = document.createElement('canvas'); c.width = w * times.length; c.height = h * list.length; const g = c.getContext('2d'), out = [];
      for (const [row, id] of list.entries()) {
        const [pose, joint, up, from, push] = CASES[id.split(':')[0]], sd = +(id.split(':')[1] ?? seed); M.clear(); let q = sd * 7919 + 13; const rnd = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646; for (let i = 0; i < 5; i++) rnd();
        const o = await M.put(n, cls, { x: 0, z: 0, yaw, ...pose }), v = o.v, f = { x: -S(yaw), z: -C(yaw) }; o.walk = v > 0; o.x -= f.x * v * 0.9; o.z -= f.z * v * 0.9; for (let i = 0; i < 54; i++) M.tick(1 / 60); o.x = M.at.x; o.z = M.at.z; M.tick(1 / 60);
        const a = yaw + Math.PI + (from * Math.PI) / 180, d = { x: -S(a), z: -C(a) }, p = joint === null ? null : { x: o.m.p[joint].x - d.x * 0.1, y: o.m.p[joint].y + up, z: o.m.p[joint].z - d.z * 0.1 }; let t = 0; const cx = M.at.x + f.x * v * 0.18, cz = M.at.z + f.z * v * 0.18, side = 1; const cam = () => { const j = o.m.p[0], jy = Math.max(0.35, j.y - ff.ph.terrain.height(j.x, j.z)); G.eye(j.x + dist * side, 0.9 + jy * 0.4, j.z + 0.9, j.x, jy * 0.85, j.z); }; void cx; void cz;
        cam(); let k = 0; const snap = () => { cam(); G.run(1 / 60); const W = src.width, H = src.height, sw = H * (w / h); g.drawImage(src, (W - sw) / 2, 0, sw, H, k * w, row * h, w - 1, h - 1); k++; }; snap();
        o.m.die({ x: f.x * v, y: 0, z: f.z * v }, p, { x: d.x * push, y: joint === null ? push * 0.55 : 0.1, z: d.z * push }, rnd, joint === 3 ? 'head' : joint === 11 ? 'legs' : joint === 4 ? 'arms' : 'torso'); if (p) o.m.stain(p); while (k < times.length) { o.m.fall.step(1 / 120); t += 1 / 120; if (t >= times[k]) { o.m.write(); snap(); } } let e = t; while (!o.m.fall.asleep && e < 12) { o.m.fall.step(1 / 60); e += 1 / 60; } out.push(id + ' ' + e.toFixed(1) + ' s'); g.fillStyle = '#ff0'; g.font = '14px sans-serif'; g.fillText(id, 4, row * h + 14);
      }
      M.clear(); const b = await new Promise((r) => c.toBlob(r, 'image/png')); await fetch('http://127.0.0.1:5199/' + name + '.png', { method: 'POST', body: b }); return out;
    },
  }; return 'ready';
};
