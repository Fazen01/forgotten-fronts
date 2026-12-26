// The jungle test place from a few fixed spots: await (await import('/tools/look/jungle.js')).start(), then at(...) or SPOTS
export const start = async () => {
  const r = await (await import('/tools/look/go.js')).go(35), { ff, G } = window, hf = ff.ph.terrain; ff.stage.auto.enabled = false; ff.men.group.visible = false; if (!document.getElementById('bare')) { const s = document.createElement('style'); s.id = 'bare'; s.textContent = 'body > *:not(canvas):not(#view){visibility:hidden!important}'; document.head.append(s); }
  window.at = (x, z, tx, tz, up = 1.65, ty = 1.6, n = 6) => { ff.player.body.teleport({ x, y: hf.height(x, z) + 0.05, z }); G.eye(x, up, z, tx, ty, tz); for (let i = 0; i < n; i++) ff.loop.advance(1 / 60); return { ...ff.stage.info, ...ff.jungle.counts }; };
  window.SPOTS = { edge: [-8, 56, 8, 10], inside: [6, 26, 14, 8], out: [14, 6, 2, -14, 1.65, 2.6], beach: [30, -52, 0, -44, 1.65, 3.5], rows: [-70, 10, -72, -30, 1.65, 4.5], deep: [20, 20, 8, 4, 1.65, 2.2], up: [18, 16, 12, 10, 1.65, 9], hill: [70, 40, 92, 62, 1.65, 1.5], far: [92, 62, 20, 10, 1.65, 4], path: [2, 44, 4, 0, 1.65, 2] };
  window.go = (n, ...a) => at(...SPOTS[n], ...a); return r;
};
