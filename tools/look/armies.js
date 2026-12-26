// The two armies of the jungle map side by side: await (await import('/tools/look/armies.js')).start(); await A('front'|'back'|'side'|'aim'|'run'|'low'), then a screenshot.
export const start = async (x = 132, z = -40) => {
  await (await import('/tools/look/go.js')).go(20); if (!window.M) await import('/tools/look/men.js'); await (await import('/tools/look/sheet.js')).ready?.(); const M = window.M, C = ['rifle', 'smg', 'mg', 'sniper']; M.at = { x, z }; ff.player.body.teleport({ x: x + 6, y: ff.ph.terrain.height(x + 6, z - 16) + 0.1, z: z - 16 });
  window.A = async (how = 'front', nat = null, cam = null) => {
    M.clear(); ff.men.group.visible = true; const pose = { front: {}, back: {}, side: {}, aim: { aim: true }, run: { v: 5.5 }, low: { stance: 'crouch', aim: true }, lie: { stance: 'prone', aim: true } }[how], yaw = { front: 0, aim: 0, low: 0, lie: 0, back: Math.PI, side: Math.PI / 2, run: -Math.PI * 0.25 }[how];
    const list = nat ? C.map((c) => [nat, c]) : C.flatMap((c) => [['us', c], ['jp', c]]); let k = 0; for (const [n, c] of list) await M.put(n, c, { x: (k++ - (list.length - 1) / 2) * (nat ? 1.15 : 1.0), z: 0, yaw, ...pose });
    M.cam = null; const v = cam ?? (nat ? [0, 1.35, -3.6, 0, 0.95, 0] : [0, 1.5, -5.6, 0, 0.95, 0]); G.eye(M.at.x + v[0], v[1], M.at.z + v[2], M.at.x + v[3], v[4], M.at.z + v[5]); await new Promise((r) => setTimeout(r, 500)); G.run(0.8); return M.dolls.length;
  }; return 'ready';
};
