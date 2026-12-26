// Look at the game by hand from the browser console: await import('/tools/look/look.js'), then G.on() ...
const w = window, ff = w.ff, view = () => document.getElementById('view');
w.G = {
  on() { ff.loop.stop(); ff.loop.paused = false; document.body.classList.add('playing'); ff.botsOn = false; },
  run(t) { for (let i = 0; i < Math.round(t * 60); i++) ff.loop.advance(1 / 60); },
  sim(t) { for (let i = 0; i < Math.round(t * 60); i++) ff.loop.step(); },
  tap(c) { ff.input.press(c); ff.loop.advance(1 / 60); ff.input.release(c); },
  V(x, z, tx, tz, pitch = 0, up = 0.05) { const p = ff.player; p.body.teleport({ x, y: ff.ph.terrain.height(x, z) + up, z }); p.yaw = Math.atan2(-(tx - x), -(tz - z)); p.pitch = pitch; },
  pane() { let c = document.getElementById('sheet'); if (!c) { c = document.createElement('canvas'); c.id = 'sheet'; c.style.cssText = 'position:fixed;inset:0;z-index:99;width:100%;height:100%;background:#000'; document.body.append(c); } c.width = 1280; c.height = 800; return c; },
  hide() { document.getElementById('sheet')?.remove(); },
  shot(g, k, cols, rows, crop, label) { const s = view(), W = 1280 / cols, H = 800 / rows, X = (k % cols) * W, Y = Math.floor(k / cols) * H; g.drawImage(s, crop[0] * s.width, crop[1] * s.height, crop[2] * s.width, crop[3] * s.height, X, Y, W - 2, H - 2); g.fillStyle = '#ff0'; g.font = '13px sans-serif'; g.fillText(label, X + 6, Y + 16); },
  /** cols x rows pictures, dt seconds apart; before(i) runs ahead of each. */
  film(cols, rows, dt, crop = [0.2, 0.2, 0.8, 0.8], before) { const g = this.pane().getContext('2d'); for (let i = 0; i < cols * rows; i++) { before?.(i); this.run(dt); this.shot(g, i, cols, rows, crop, (i * dt).toFixed(2)); } },
  async cls(n, k) { await ff.setClass(n, k); await new Promise((r) => setTimeout(r, 150)); },
  fire(on) { on ? ff.input.press('Mouse0') : ff.input.release('Mouse0'); }, aim(on) { on ? ff.input.press('Mouse2') : ff.input.release('Mouse2'); },
};
G.ALL = [['fi', 'rifle', 0], ['su', 'rifle', 0], ['fi', 'smg', 0], ['su', 'smg', 0], ['fi', 'mg', 0], ['su', 'mg', 0], ['fi', 'at', 0], ['su', 'at', 0], ['fi', 'smg', 1], ['su', 'smg', 1], ['fi', 'sniper', 0], ['su', 'sniper', 0]];
/** Take a weapon in hand on open snow and wait until it is ready. */
G.take = async (n, k, s = 0) => { await G.cls(n, k); if (s) { ff.kit.i = s; ff.kit.cur.w.play?.('draw'); await ff.vm.show(ff.kit.cur.id); } { const [x, z, tx, tz] = G.spot ?? [-6, -150, -4, -100], p = ff.player; p.body.teleport({ x, y: ff.ph.terrain.height(x, z) + 0.05, z }); p.yaw = Math.atan2(-(tx - x), -(tz - z)); p.pitch = 0.02; } G.run(1.4); };
/** One row per weapon: a movement at even moments. */
G.rows = async (list, clip, cols, crop = [0.1, 0.1, 0.9, 0.9], from = 0, to = 1) => { const g = G.pane().getContext('2d'); let k = 0; for (const [n, c, s] of list) { await G.take(n, c, s); const w = ff.kit.cur.w; w.play(clip); const d = w.act.clip.dur * 0.98; G.run(d * from); for (let i = 0; i < cols; i++) { G.shot(g, k++, cols, list.length, crop, `${ff.kit.cur.id} ${(d * (from + (to - from) * i / (cols - 1))).toFixed(2)}`); G.run(d * (to - from) / (cols - 1)); } G.run(1); } };
/** Look from anywhere, without the weapon: position and what to look at, heights above the ground. G.eye() goes back to the player. */
G.eye = (x, y, z, tx, ty, tz) => {
  if (!G.c && !G.hooked) { G.hooked = true; const oc = ff.player.camera.bind(ff.player), vf = ff.vm.frame.bind(ff.vm), g = (a, b) => ff.ph.terrain.height(a, b); ff.player.camera = (c, ...a) => { oc(c, ...a); if (G.c) { const [x, y, z, tx, ty, tz] = G.c; c.position.set(x, g(x, z) + y, z); c.up.set(0, 1, 0); c.lookAt(tx, g(tx, tz) + ty, tz); c.updateMatrixWorld(true); } }; ff.vm.frame = (...a) => { vf(...a); ff.stage.view.visible = !G.c; }; }
  G.c = x === undefined ? null : [x, y, z, tx, ty, tz];
};
/** Look round a building in its own Blender coordinates (x right, y back, z up). o = [x, z, yaw] where it stands; views: [label, from x, y, z, to x, y, z]. */
G.house = (o, views, cols = 3, rows = 2, crop = [0.2, 0, 0.6, 1]) => { const g = G.pane().getContext('2d'), h = (a, b) => ff.ph.terrain.height(a, b), y0 = h(o[0], o[1]) - 0.03, c = Math.cos(o[2] || 0), s = Math.sin(o[2] || 0), W = (x, y, z) => { const X = o[0] + x * c - y * s, Z = o[1] - x * s - y * c; return [X, y0 + z - h(X, Z), Z]; }; const P = ff.player; views.forEach((v, i) => { const e = W(v[1], v[2], v[3]), t = W(v[4], v[5], v[6]); G.eye(...e, ...t); P.body.teleport({ x: e[0], y: h(e[0], e[2]) + 0.1, z: e[2] }); G.run(0.12); G.shot(g, i, cols, rows, crop, v[0]); }); };
// ------------------------------------------------------------ houses being shot at
/** Ready to look around: no bots, nobody dies. */
G.begin = async (at = 'camp') => { window.ffScreen?.('play'); G.on(); document.querySelector('#start')?.remove?.(); G.run(0.3); await ff.setClass?.(ff.nation ?? 'fi', 'rifle'); if (ff.war) { await ff.deploy(at); ff.war.you.hp = 1e6; } ff.botsOn = false; };
G.H = (n, k = 0) => ff.broken.structures.filter((s) => s.def.name === n)[k];
/** Local x, height, depth (towards the back) of a world point in building space, and back. */
G.in = (s, p) => { const a = 2 * Math.atan2(s.rot.y, s.rot.w), c = Math.cos(a), n = Math.sin(a), x = p.x - s.at.x, z = p.z - s.at.z; return [x * c - z * n, -(x * n + z * c), p.y - s.at.y]; };
G.boom = (s, l, r = 3.2, dmg = 420) => { const p = s.toWorld({ x: l[0], y: l[1], z: l[2] }); ff.blasts.explode({ at: p, radius: r, damage: dmg, breach: 900, owner: 1, kind: 'shell' }); return p; };
G.V = (s, v, c = 3, r = 2) => G.house([s.at.x, s.at.z, 2 * Math.atan2(s.rot.y, s.rot.w)], v, c, r);
/** Bullet from a point to a point, in building space. */
G.bullet = (s, a, b, ammo) => { const A = s.toWorld({ x: a[0], y: a[2], z: -a[1] }), B = s.toWorld({ x: b[0], y: b[2], z: -b[1] }), d = { x: B.x - A.x, y: B.y - A.y, z: B.z - A.z }, l = Math.hypot(d.x, d.y, d.z); ff.shots.fire({ from: A, dir: { x: d.x / l, y: d.y / l, z: d.z / l }, ammo: ammo ?? ff.kit.gun.def.ammo, owner: 9, spread: 0 }); };
/** Remember where bullets hit, and look at each spot from straight in front of it. */
G.hits = []; G.watch = () => { if (!G.seen) { G.seen = 1; ff.shots.events.on('impact', (e) => G.hits.push({ p: { ...e.hit.point }, n: { ...e.hit.normal }, m: e.hit.material })); } G.hits.length = 0; };
G.front = (list, d = 0.55, cols = 3, rows = 2) => { const g = G.pane().getContext('2d'), h = (a, b) => ff.ph.terrain.height(a, b); list.forEach((q, i) => { const e = { x: q.p.x + q.n.x * d + q.n.z * d * 0.35, y: q.p.y + q.n.y * d + 0.12 * d, z: q.p.z + q.n.z * d - q.n.x * d * 0.35 }; if (Math.abs(q.n.y) > 0.9) e.x += 0.2; G.eye(e.x, e.y - h(e.x, e.z), e.z, q.p.x, q.p.y - h(q.p.x, q.p.z), q.p.z); G.run(0.1); G.shot(g, i, cols, rows, [0.2, 0, 0.6, 1], q.m); }); };
