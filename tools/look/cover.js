// Pictures for the menu, 1920 x 1080 (set the window to that size first): await (await import('/tools/look/cover.js')).start(), then await K.stage(men, cam, lens) and look, then await K.save('name').
// men: [nation, class, x, z, look, how]: where they stand, the compass direction in degrees they look (0 = north, 90 = east), how = run | walk | aim | low | lowrun | lie | stand
export const start = async () => {
  await (await import('/tools/look/go.js')).go(20); if (!window.M) await import('/tools/look/men.js'); await (await import('/tools/look/sheet.js')).ready?.(); G.hide(); const M = window.M; ff.botsOn = false; ff.stage.auto.enabled = false; ff.stage.pipe.setScale(1); document.body.classList.remove('choosing'); document.querySelectorAll('.hud').forEach((e) => { e.style.setProperty('display', 'none', 'important'); });
  G.eye(0, 5, 0, 1, 5, 1); const oc = ff.player.camera; let lens = 0; ff.player.camera = (c, ...a) => { oc(c, ...a); if (lens && G.c) { c.fov = lens; c.updateProjectionMatrix(); } };
  const HOW = { run: { v: 5.5 }, walk: { v: 1.7 }, aim: { aim: true }, low: { stance: 'crouch', aim: true }, lowrun: { stance: 'crouch', v: 2.2 }, lie: { stance: 'prone', aim: true }, stand: {} };
  window.K = { /** Look for a floor this high above the ground, so that men stand on bridges. */ top: 0,
    async stage(men, cam, fov = 50, wait = 1.2) {
      M.clear(); M.at = { x: 0, z: 0 }; M.top = this.top; ff.men.group.visible = true; for (const b of ff.war?.bots ?? []) b.man?.group && (b.man.group.visible = false); for (const [n, c, x, z, look, how, more] of men) await M.put(n, c, { x, z, yaw: -look * Math.PI / 180, ...HOW[how ?? 'stand'], ...more });
      M.cam = null; lens = fov; ff.player.body.teleport({ x: cam[0], y: ff.ph.terrain.height(cam[0], cam[2]) + 0.1, z: cam[2] }); G.eye(...cam); await new Promise((r) => setTimeout(r, 700)); G.run(wait); return M.dolls.length;
    },
    /** Several camera places in one picture, without soldiers: K.look([[x, up, z, tx, ty, tz], ...]) */
    async look(cams, fov = 50, cols = 2) { M.clear(); const g = G.pane().getContext('2d'), v = document.getElementById('view'), rows = Math.ceil(cams.length / cols), W = 1280 / cols, H = W * 9 / 16; for (let i = 0; i < cams.length; i++) { const c = cams[i]; lens = fov; ff.player.body.teleport({ x: c[0], y: ff.ph.terrain.height(c[0], c[2]) + 0.1, z: c[2] }); G.eye(...c); G.run(0.35); g.drawImage(v, (i % cols) * W, Math.floor(i / cols) * H, W - 3, H - 3); await new Promise((r) => setTimeout(r, 0)); } return rows; },
    /** The place where one starts here, as a small picture: K.here('jungle', turn to the left in radians, metres forward) */
    async here(name, turn = 0, on = 0, up = 1.8, ty = 2.6) { M.clear(); const { x, z, yaw } = ff.area.start, a = yaw + turn, X = x - Math.sin(yaw) * on, Z = z - Math.cos(yaw) * on; lens = 52; ff.player.body.teleport({ x: X, y: ff.ph.terrain.height(X, Z) + 0.1, z: Z }); G.eye(X, up, Z, X - Math.sin(a) * 30, ty, Z - Math.cos(a) * 30); G.run(1); return this.save(name); },
    async save(name) { G.run(1 / 60); const v = document.getElementById('view'), c = document.createElement('canvas'); c.width = 1920; c.height = 1080; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(v, 0, 0, 1920, 1080); const b = await new Promise((r) => c.toBlob(r, 'image/png')); const q = await fetch('http://127.0.0.1:5199/' + name + '.png', { method: 'POST', body: b }); return [v.width, v.height, b.size, await q.text()].join(' '); },
  }; return 'ready';
};
