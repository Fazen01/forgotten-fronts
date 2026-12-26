import * as THREE from 'three';
import { rnd } from './Splinters';
/** Bullet marks: a 4x4 picture sheet drawn once at the start. Rows: wood, stone, brick, and metal (2) + snow + cloth. */
export const Mark = { Wood: 0, Stone: 4, Brick: 8, Metal: 12, Snow: 14, Cloth: 15 } as const;
/** How many different pictures each has. */ export const MARKS: Record<MarkKind, number> = { Wood: 4, Stone: 4, Brick: 4, Metal: 2, Snow: 1, Cloth: 1 };
export type MarkKind = keyof typeof Mark;
const S = 128;
type G = OffscreenCanvasRenderingContext2D;
const rgb = (r: number, g: number, b: number, a = 1) => `rgba(${Math.round(r)},${Math.round(g)},${Math.round(b)},${a})`;
/** Uneven round outline. */
const blob = (g: G, q: () => number, x: number, y: number, r: number, rough: number, n = 14, flat = 1) => { g.beginPath(); for (let i = 0; i < n; i++) { const a = (i / n) * 6.2832, k = r * (1 - rough + 2 * rough * q()); g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * k, y + Math.sin(a) * k * flat); } g.closePath(); };
const soft = (g: G, x: number, y: number, r: number, c0: string, c1: string) => { const f = g.createRadialGradient(x, y, 0, x, y, r); f.addColorStop(0, c0); f.addColorStop(1, c1); g.fillStyle = f; g.fillRect(x - r, y - r, 2 * r, 2 * r); };
/** Fibres torn out along the grain, pale inside, with a small black hole. */
function wood(g: G, q: () => number) {
  const lean = q() < 0.5 ? -1 : 1, more = 0.35 + 0.45 * q(); // most of it tears off on one side
  soft(g, 0, 0, 20, rgb(30, 20, 12, 0.5), rgb(30, 20, 12, 0)); for (let k = 0; k < 3; k++) { const s = q() < 0.5 ? -1 : 1, y = (q() - 0.5) * 9, l = 22 + 30 * q(); g.strokeStyle = rgb(24, 15, 9, 0.75); g.lineWidth = 0.8 + 0.8 * q(); g.beginPath(); g.moveTo(0, y); g.lineTo(s * l * 0.5, y + (q() - 0.5) * 3); g.lineTo(s * l, y + (q() - 0.5) * 5); g.stroke(); }
  for (let k = 0; k < 30; k++) { const s = q() < 0.68 ? lean : -lean, y = (q() + q() - 1) * 15, l = (7 + 30 * q() * q()) * (1 - Math.abs(y) / 24) * (s === lean ? 1 : more), x0 = s * 2, w = 0.8 + 1.7 * q(), t = q(), tip = y + (q() - 0.5) * 6; const f = g.createLinearGradient(x0, 0, x0 + s * (l + 4), 0), a = 0.55 + 0.4 * q(); f.addColorStop(0, rgb(128 + 60 * t, 92 + 56 * t, 56 + 48 * t, a)); f.addColorStop(0.4, rgb(176 + 52 * t, 138 + 54 * t, 90 + 54 * t, a)); f.addColorStop(1, rgb(150 + 40 * t, 112 + 40 * t, 72 + 40 * t, 0.12)); g.fillStyle = f; g.beginPath(); g.moveTo(x0, y - w); g.lineTo(x0 + s * l * 0.7, tip - w * 0.45); g.lineTo(x0 + s * (l + 4), tip); g.lineTo(x0 + s * l * 0.6, tip + w * 0.5); g.lineTo(x0, y + w); g.closePath(); g.fill(); g.strokeStyle = rgb(92, 60, 32, 0.55); g.lineWidth = 0.6; g.beginPath(); g.moveTo(x0, y + w); g.lineTo(x0 + s * l * 0.7, tip + w * 0.4); g.stroke(); }
  g.fillStyle = rgb(52, 32, 18, 0.95); blob(g, q, 0, 0, 7.4, 0.24, 13, 0.86); g.fill(); g.fillStyle = rgb(7, 5, 4); blob(g, q, 0.3, -0.4, 5.4, 0.16, 13, 0.9); g.fill();
}
/** A bowl knocked out of something hard: broken faces, dark under the upper edge, light at the bottom, dust around it. */
function stone(g: G, q: () => number, c: [number, number, number]) {
  soft(g, 0, 0, 58, rgb(c[0], c[1], c[2], 0.2), rgb(c[0], c[1], c[2], 0)); const R = 19 + 9 * q(), n = 11, out = Array.from({ length: n }, (_, i) => { const a = (i / n) * 6.2832 + (q() - 0.5) * 0.3, r = R * (0.68 + 0.62 * q()); return [Math.cos(a) * r, Math.sin(a) * r * 0.92] as const; }), mid = out.map(([x, y]) => [x * (0.42 + 0.2 * q()), y * (0.42 + 0.2 * q())] as const), lit = (y: number, k: number) => { const l = (0.58 + 0.42 * (y / R)) * k; return rgb(c[0] * l, c[1] * l, c[2] * l); };
  for (let i = 0; i < n; i++) { const a = out[i], b = out[(i + 1) % n], e = mid[(i + 1) % n], d = mid[i], k = 0.86 + 0.28 * q(); g.fillStyle = lit((a[1] + b[1]) / 2, k); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(e[0], e[1]); g.lineTo(d[0], d[1]); g.closePath(); g.fill(); g.fillStyle = lit((d[1] + e[1]) * 0.4, k * 0.72); g.beginPath(); g.moveTo(d[0], d[1]); g.lineTo(e[0], e[1]); g.lineTo(0, 0); g.closePath(); g.fill(); }
  g.strokeStyle = rgb(28, 25, 23, 0.55); g.lineWidth = 1.3; g.beginPath(); out.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y)); g.closePath(); g.stroke(); for (let k = 0; k < 4; k++) { const a = q() * 6.28, l = R * (1.3 + 0.9 * q()); g.lineWidth = 0.9; g.beginPath(); g.moveTo(Math.cos(a) * R * 0.8, Math.sin(a) * R * 0.8); g.lineTo(Math.cos(a + 0.12) * l * 0.8, Math.sin(a + 0.12) * l * 0.8); g.lineTo(Math.cos(a - 0.04) * l, Math.sin(a - 0.04) * l); g.stroke(); }
  for (let k = 0; k < 16; k++) { const a = q() * 6.28, r = R * (1.05 + 0.8 * q()), t = 0.8 + 0.4 * q(); g.fillStyle = rgb(c[0] * t, c[1] * t, c[2] * t, 0.8); blob(g, q, Math.cos(a) * r, Math.sin(a) * r, 1 + 1.6 * q(), 0.3, 6); g.fill(); } g.fillStyle = rgb(20, 18, 17, 0.9); blob(g, q, 0, -1, 4.6, 0.28, 10); g.fill();
}
/** Paint knocked off round a hole with a bright pressed rim. */
function metal(g: G, q: () => number) {
  g.fillStyle = rgb(118, 122, 126, 0.92); blob(g, q, 0, 0, 25, 0.2, 18); g.fill(); g.fillStyle = rgb(150, 154, 158, 0.9); blob(g, q, 0, 1, 20, 0.12, 16); g.fill(); for (let k = 0; k < 13; k++) { const a = q() * 6.28, l = 17 + 18 * q(); g.strokeStyle = rgb(176, 180, 184, 0.7); g.lineWidth = 0.7 + q(); g.beginPath(); g.moveTo(Math.cos(a) * 12, Math.sin(a) * 12); g.lineTo(Math.cos(a) * l, Math.sin(a) * l); g.stroke(); }
  const f = g.createLinearGradient(0, -15, 0, 15); f.addColorStop(0, rgb(58, 60, 64)); f.addColorStop(0.55, rgb(150, 153, 157)); f.addColorStop(1, rgb(236, 238, 240)); g.fillStyle = f; blob(g, q, 0, 0, 15, 0.07, 18); g.fill(); g.fillStyle = rgb(8, 8, 9); blob(g, q, 0, -0.5, 9.5, 0.1, 14); g.fill();
}
/** A pit in the snow on a roof. */
function pit(g: G, q: () => number) { soft(g, 0, 0, 34, rgb(150, 166, 196, 0.5), rgb(150, 166, 196, 0)); soft(g, 2, -1, 17, rgb(84, 100, 134, 0.85), rgb(110, 128, 164, 0)); soft(g, 1, -2, 9, rgb(34, 42, 62, 0.95), rgb(60, 74, 104, 0)); for (let k = 0; k < 9; k++) { const a = q() * 6.28, r = 16 + 20 * q(); g.fillStyle = rgb(214, 224, 240, 0.55); blob(g, q, Math.cos(a) * r, Math.sin(a) * r, 1.2 + 1.8 * q(), 0.3, 7); g.fill(); } }
/** Sacking or canvas with a small tear; what is inside trickles out. */
function cloth(g: G, q: () => number) { for (let k = 0; k < 34; k++) { const y = 4 + 40 * q() * q(), x = (q() - 0.5) * (6 + y * 0.35), t = q(); g.fillStyle = rgb(176 + 40 * t, 146 + 36 * t, 100 + 30 * t, 0.85 - y * 0.014); blob(g, q, x, y, 1.2 + 1.8 * q(), 0.3, 6); g.fill(); } for (let k = 0; k < 9; k++) { const a = (k / 9) * 6.28 + q() * 0.4, l = 8 + 7 * q(); g.strokeStyle = rgb(150, 128, 92, 0.8); g.lineWidth = 1; g.beginPath(); g.moveTo(Math.cos(a) * 5, Math.sin(a) * 4); g.lineTo(Math.cos(a) * l, Math.sin(a) * l * 0.8); g.stroke(); } g.fillStyle = rgb(26, 21, 15, 0.96); blob(g, q, 0, 0, 7, 0.26, 12, 0.7); g.fill(); }
export function markSheet() {
  const c = new OffscreenCanvas(4 * S, 4 * S), g = c.getContext('2d')!; for (let i = 0; i < 16; i++) { const q = rnd(i * 7 + 3); g.save(); g.beginPath(); g.rect((i % 4) * S + 2, (i >> 2) * S + 2, S - 4, S - 4); g.clip(); g.translate((i % 4) * S + S / 2, (i >> 2) * S + S / 2); if (i < 4) wood(g, q); else if (i < 8) stone(g, q, [178, 173, 165]); else if (i < 12) stone(g, q, [196, 112, 82]); else if (i < 14) metal(g, q); else if (i < 15) pit(g, q); else cloth(g, q); g.restore(); }
  const t = new THREE.CanvasTexture(c as unknown as HTMLCanvasElement); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; return t;
}
/** Which mark a material gets, and how wide the picture is in metres. */
export function markOf(material: string): { kind: MarkKind; size: number } | null { return /wood|log|planks|board/.test(material) ? { kind: 'Wood', size: 0.15 } : material === 'brick' ? { kind: 'Brick', size: 0.2 } : /stone|rock|concrete|plaster|masonry|ice|thick/.test(material) ? { kind: 'Stone', size: 0.2 } : /metal|steel|tin|iron|brass|fuel/.test(material) ? { kind: 'Metal', size: 0.09 } : /sandbag|burlap|canvas|cloth|hay/.test(material) ? { kind: 'Cloth', size: 0.12 } : /snow/.test(material) ? { kind: 'Snow', size: 0.13 } : null; }
