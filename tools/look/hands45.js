// The Pacific weapons in the hands: await (await import('/tools/look/hands45.js')).start(); H.look('us') or H.look('jp') shows all of them from the hip and aimed; H.move('us', 'reload') a movement of each in steps.
export const start = async () => {
  await (await import('/tools/look/go.js')).go(20); await (await import('/tools/look/sheet.js')).ready?.(); G.spot = [128, -34, 100, -60]; G.eye(); ff.stage.view.visible = true; if (ff.men) ff.men.group.visible = false;
  const L = (n) => [[n, 'rifle', 0], [n, 'smg', 0], [n, 'mg', 0], [n, 'sniper', 0], [n, 'smg', 1]];
  window.H = {
    async look(n, crop = [0.15, 0.1, 0.8, 0.9]) { const g = G.pane().getContext('2d'); let k = 0; for (const [a, c, s] of L(n)) { await G.take(a, c, s); G.shot(g, k, 5, 2, crop, ff.kit.cur.id); G.aim(true); G.run(0.9); G.shot(g, k + 5, 5, 2, [0, 0, 1, 1], ff.kit.cur.id + ' aimed'); G.aim(false); G.run(0.5); k++; } return Object.keys(ff.kit.cur.w.clips ?? {}).join(); },
    async move(n, clip, cols = 6, which = null, from = 0, to = 1) { const l = L(n).filter((_, i) => !which || which.includes(i)); await G.rows(l, clip, cols, [0.1, 0.1, 0.9, 0.9], from, to); return 'ok'; },
  }; return 'ready';
};
