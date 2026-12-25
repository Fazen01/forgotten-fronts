// Look at soldiers posed on open snow: await import('/tools/look/men.js'), then M.put(...) and M.see(...)
const ff = window.ff, G = window.G, H = (x, z) => ff.ph.terrain.height(x, z), CL = { rifle: 0, smg: 1, mg: 2, sniper: 3, at: 4 };
const GUN = { fi: ['m2830', 'suomi', 'ls26', 'm27pe', 'l39'], su: ['m9130', 'ppd', 'dp27', 'm9130pe', 'svt38'] };
window.M = {
  dolls: [], at: { x: -6, z: -150 },
  /** One doll. d: x, z (from the middle), yaw, stance, v (speed ahead), side, aim, pitch, gun. */
  async put(n, c, d = {}) { const m = await ff.men.spawn(n, c, d.gun ?? GUN[n][CL[c]]), o = { m, x: this.at.x + (d.x ?? 0), z: this.at.z + (d.z ?? 0), yaw: d.yaw ?? 0, stance: d.stance ?? 'stand', v: d.v ?? 0, side: d.side ?? 0, aim: !!d.aim, pitch: d.pitch ?? 0, air: !!d.air, climb: !!d.climb, turn: d.turn ?? 0, walk: !!d.walk }; this.dolls.push(o); return o; },
  clear() { for (const o of this.dolls) ff.men.remove(o.m); this.dolls = []; for (const m of [...ff.men.fallen]) ff.men.remove(m); },
  tick(dt) { if (dt > 0) for (const o of this.dolls) { if (o.m.fall) continue; o.yaw += o.turn * dt; const f = { x: -Math.sin(o.yaw), z: -Math.cos(o.yaw) }, r = { x: Math.cos(o.yaw), z: -Math.sin(o.yaw) }, vx = f.x * o.v + r.x * o.side, vz = f.z * o.v + r.z * o.side; if (o.walk) { o.x += vx * dt; o.z += vz * dt; } const l = ff.men.detail(o.m, o.x, H(o.x, o.z), o.z, ff.stage.cam); o.m.mesh.visible = true; o.m.pose({ x: o.x, y: H(o.x, o.z), z: o.z, yaw: o.yaw, pitch: o.pitch, stance: o.stance, vx, vz, aim: o.aim, air: o.air, climb: o.climb }, dt, l); } },
  /** Camera at (x, h, z) from the middle, looking at (tx, th, tz). Pictures are taken with nothing in the hands. */
  see(x, h, z, tx = 0, th = 0.9, tz = 0, fov = 50) { this.cam = { x: this.at.x + x, z: this.at.z + z, h, tx: this.at.x + tx, tz: this.at.z + tz, th, fov }; },
  aimCam() { const c = this.cam, k = ff.stage.cam; if (!c) return; const y0 = H(c.tx, c.tz); k.position.set(c.x, Math.max(y0 + c.h, H(c.x, c.z) + 0.15), c.z); k.fov = c.fov; k.updateProjectionMatrix(); k.lookAt(c.tx, y0 + c.th, c.tz); },
};
ff.stage.onFrame((dt) => { M.tick(dt); M.aimCam(); }); ff.stage.view.visible = false; ff.player.body.teleport({ x: M.at.x, y: H(M.at.x, M.at.z - 30), z: M.at.z - 30 });
