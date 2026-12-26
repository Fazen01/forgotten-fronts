// Shows a picture that is bigger than the window piece by piece, dot for dot, so that ordinary screenshots can be put together again (tools/gen/tiles.py).
//   const T = await import('/tools/look/tiles.js'); T.keep(); await A.take(6, 64, undefined, 'huertgen'); await T.show('huertgen_air', 0, 0)   -> [columns, rows]
const kept = (window.KEPT ??= {}); let pane = null;
/** aerial.js hands its files to this instead of sending them away. */
export const keep = () => { window.A.post = async (n, a) => { kept[n] = a; return 'kept ' + n; }; return Object.keys(kept); };
export const have = () => Object.keys(kept);
/** What the picture window shows now, as a picture of its own. */
export const grab = (name) => { const v = document.getElementById('view'), c = document.createElement('canvas'); c.width = v.width; c.height = v.height; c.getContext('2d').drawImage(v, 0, 0); kept[name] = c; return [c.width, c.height]; };
const picture = async (n) => { const a = kept[n + '.f32'] ?? kept[n + '.png'] ?? kept[n]; if (!a) throw new Error('nothing kept as ' + n + ': ' + Object.keys(kept)); if (a instanceof HTMLCanvasElement) return a; const c = document.createElement('canvas'), g = c.getContext('2d');
  if (a instanceof Blob) { const b = await createImageBitmap(a); c.width = b.width; c.height = b.height; g.drawImage(b, 0, 0); return (kept[n] = c); }
  const { W, H } = window.A.last, d = new ImageData(W, H), q = d.data; c.width = W; c.height = H; /* light: 0 to 0.5 as a square root; heights: -6 to 45 m as grey */ if (a.length === W * H * 3) for (let i = 0; i < W * H; i++) { for (let k = 0; k < 3; k++) q[i * 4 + k] = 255 * Math.min(1, Math.sqrt(Math.max(0, a[i * 3 + k]) / 0.5)); q[i * 4 + 3] = 255; } else for (let i = 0; i < W * H; i++) { q[i * 4] = q[i * 4 + 1] = q[i * 4 + 2] = Math.max(0, Math.min(255, (a[i] + 6) * 5)); q[i * 4 + 3] = 255; } g.putImageData(d, 0, 0); return (kept[n] = c); };
/** back = colour behind a picture with see-through parts. */
export const show = async (name, i, j, back = '#000') => { const p = await picture(name); if (!pane) { pane = document.createElement('canvas'); pane.style.cssText = 'position:fixed;inset:0;z-index:2147483647'; document.body.append(pane); } const w = (pane.width = innerWidth), h = (pane.height = innerHeight), g = pane.getContext('2d'); pane.style.display = ''; pane.style.width = w + 'px'; pane.style.height = h + 'px'; g.fillStyle = back; g.fillRect(0, 0, w, h); g.drawImage(p, -i * w, -j * h); return [p.width, p.height, Math.ceil(p.width / w), Math.ceil(p.height / h), devicePixelRatio]; };
export const hide = () => { if (pane) pane.style.display = 'none'; };
