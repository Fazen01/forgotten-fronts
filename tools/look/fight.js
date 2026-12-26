// A real fight as the player sees it: await (await import('/tools/look/fight.js')).start(); F.go(40) lets 40 seconds pass; F.see(x, z, tx, tz, up, ty) looks from a spot; F.near('village') finds where men are.
export const start = async () => {
  await (await import('/tools/look/go.js')).go(20); await (await import('/tools/look/sheet.js')).ready?.(); G.hide(); if (ff.men) ff.men.group.visible = true; ff.botsOn = true; ff.stage.view.visible = false;
  window.F = {
    go(t) { for (let i = 0; i < Math.round(t * 60); i++) ff.loop.step(); return this.state(); },
    state() { const w = ff.war; return JSON.stringify({ t: Math.round(w.battle.tickets[0]) + ':' + Math.round(w.battle.tickets[1]), owners: w.battle.points.map((p) => p.id + p.owner), down: w.bots.filter((b) => b.down).length }); },
    see(x, z, tx, tz, up = 1.7, ty = 1.4) { G.eye(x, up, z, tx, ty, tz); G.run(0.1); return this.state(); },
    men(x, z, r = 30) { return JSON.stringify(ff.war.bots.filter((b) => !b.down && Math.hypot(b.pos.x - x, b.pos.z - z) < r).map((b) => [b.team, +b.pos.x.toFixed(1), +b.pos.y.toFixed(1), +b.pos.z.toFixed(1)])); },
    /** How men fall in a real battle: the camera jumps to everyone who is hit. One row of moments per man, kept as a picture. */
    async falls(name, rows = 6, at = [0.05, 0.25, 0.5, 0.9, 1.6, 3.2], max = 240, near = 4.2) {
      const c = document.createElement('canvas'), W = 420, H = 300, g = c.getContext('2d'), v = document.getElementById('view'), who = []; c.width = W * at.length; c.height = H * rows; let k = 0; const was = new Set(ff.war.bots.filter((b) => b.down));
      for (let i = 0; i < max * 60 && k < rows; i++) { const gl = ff.stage.gl, draw = gl.render; gl.render = () => {}; ff.loop.advance(1 / 60); gl.render = draw; /* everybody moves, nothing is drawn */ for (const b of ff.war.bots) { if (!b.down) { was.delete(b); continue; } if (was.has(b)) continue; was.add(b); if (k >= rows) continue;
        const p = b.pos, y = ff.ph.terrain.height(p.x, p.z); let spot = null; for (let q = 0; q < 12 && !spot; q++) { const a = b.a.yaw + Math.PI / 2 + q * 0.52, e = { x: p.x + Math.sin(a) * near, y: p.y + 1.25, z: p.z + Math.cos(a) * near }; if (ff.ph.clear(e, { x: p.x, y: p.y + 0.9, z: p.z }) && ff.ph.clear(e, { x: p.x, y: p.y + 0.3, z: p.z })) spot = e; } if (!spot) continue;
        let t = 0; for (const [j, s] of at.entries()) { G.eye(spot.x, spot.y - ff.ph.terrain.height(spot.x, spot.z), spot.z, p.x, p.y + 0.45 - y, p.z); G.run(s - t); t = s; const w = v.height * W / H; g.drawImage(v, (v.width - w) / 2, 0, w, v.height, j * W, k * H, W - 2, H - 2); } who.push([b.name, +p.x.toFixed(1), +p.z.toFixed(1)]); k++; for (const q of ff.war.bots) if (q.down) was.add(q); } }
      const b = await new Promise((r) => c.toBlob(r, 'image/png')); await fetch('http://127.0.0.1:5199/' + name + '.png', { method: 'POST', body: b }); return JSON.stringify(who);
    },
    /** Behind the back of bot n. */
    behind(n, d = 3.2) { const b = ff.war.bots[n], y = b.a?.yaw ?? b.yaw ?? 0, f = [-Math.sin(y), -Math.cos(y)]; G.eye(b.pos.x - f[0] * d, 2.1, b.pos.z - f[1] * d, b.pos.x + f[0] * 8, 1.2, b.pos.z + f[1] * 8); G.run(0.05); return [b.name, b.team, b.pos.x, b.pos.z, b.down]; },
  }; return 'ready';
};
