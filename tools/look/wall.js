// A wall of pictures inside the page, so no picture catcher is needed: await import('/tools/look/wall.js'); everything the other tools send to the catcher is kept here instead.
// WALL.show(['k0','k1'], 2) covers the window with them (then take a screenshot), WALL.hide() takes them away.
const real = window.fetch.bind(window), kept = new Map();
window.fetch = async (u, o) => { const m = /127\.0\.0\.1:5199\/(.+)\.png/.exec(String(u?.url ?? u)); if (!m) return real(u, o); const old = kept.get(m[1]); if (old) URL.revokeObjectURL(old); kept.set(m[1], URL.createObjectURL(o.body)); return new Response('ok'); };
window.WALL = {
  kept,
  async show(names, cols = 2) {
    this.hide(); const d = document.createElement('div'); d.id = 'wall'; d.style.cssText = `visibility:visible !important;position:fixed;inset:0;z-index:99999;background:#000;display:grid;grid-template-columns:repeat(${cols},1fr);gap:3px;align-content:start;overflow:hidden`;
    for (const n of names) { const i = new Image(); i.src = kept.get(n) ?? ''; i.style.cssText = 'visibility:visible !important;width:100%;display:block'; d.append(i); await i.decode().catch(() => 0); } document.body.append(d); return names.filter((n) => !kept.has(n));
  },
  hide() { document.getElementById('wall')?.remove(); },
};
