// The Hürtgen Forest from many spots at once: await (await import('/tools/look/wood.js')).start(); await W([['name', x, z, tx, tz, up, ty], …], 2) shows them side by side (then take a screenshot).
export const start = async () => {
  await import('/tools/look/wall.js'); await (await import('/tools/look/fight.js')).start(); ff.stage.auto.enabled = false; ff.stage.pipe.q = { ...ff.stage.pipe.q, dots: 1 }; ff.stage.pipe.scale = -1; ff.stage.pipe.setScale(1);
  if (!document.getElementById('bare')) { const s = document.createElement('style'); s.id = 'bare'; s.textContent = 'body > *:not(canvas):not(#view):not(#wall){visibility:hidden!important}'; document.head.append(s); }
  window.W = async (list, cols = 2) => { const v = document.getElementById('view'); WALL.hide(); for (const [n, x, z, tx, tz, up = 1.66, ty = 1.4] of list) { ff.player.body.teleport({ x, y: ff.ph.terrain.height(x, z) + 0.05, z }); for (let i = 0; i < 4; i++) { G.eye(x, up, z, tx, ty, tz); G.run(0.05); } const b = await new Promise((r) => { G.eye(x, up, z, tx, ty, tz); G.run(0.02); v.toBlob(r, 'image/jpeg', 0.9); }); await fetch('http://127.0.0.1:5199/' + n + '.png', { method: 'POST', body: b }); } await WALL.show(list.map((l) => l[0]), cols); return JSON.stringify({ ...ff.jungle?.counts, tri: ff.stage.info?.triangles ?? ff.stage.gl.info.render.triangles, calls: ff.stage.info?.calls }); };
  return 'ready';
};
