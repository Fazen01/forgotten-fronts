import { clamp01, lerp, smoothstep } from '../core/math';
import { bigwall } from './bigwall';
import { PIT, WILD } from './bigwallplan';
import { block, floors, smax, smin, vault, type Clay } from './clay';
import { beyond, crest, NORTH, way } from './greatwall';
import { noise } from './Land';
import { FACE } from './greatwall';
import type { P2 } from './shapes';
/** The sculpted places of the big Great Wall map: the hill beside the coal pit with its galleries, and the two stretches where the Wall runs on over the mountains, unrepaired for three hundred years, each with a ruined tower. tests/bigwallbake.test.ts turns them into triangles. */

// ------------------------------------------------------------------ the mine
/** A gallery from a to b (x, floor, z), half its width, height of its straight walls. */
interface Bore { a: readonly [number, number, number]; b: readonly [number, number, number]; half: number; spring: number }
const F = PIT.floor, ROOM = { x: 27.5, z: -180, a: 6.6, b: 5.2, y: F + 0.9, high: 3.4 } as const;
export const MINE = {
  /** The line of the hill's back, and how high it is. */ spine: [[-2, -176.5], [16, -179], [27, -168], [25, -150], [24, -142]] as P2[], top: 8.8, room: ROOM,
  /** From the pit into the room where coal was cut, on to the western valley, and up to the fields in the south. */
  bores: [{ a: [49, F, -179], b: [33, F + 0.9, -180.4], half: 1.4, spring: 1.4 }, { a: [22, F + 0.9, -180], b: [6, F + 5, -177.5], half: 1.35, spring: 1.4 }, { a: [6, F + 5, -177.5], b: [-14, 0.1, -176], half: 1.35, spring: 1.4 }, { a: [28.5, F + 0.9, -176], b: [27, F + 4.2, -160], half: 1.35, spring: 1.4 }, { a: [27, F + 4.2, -160], b: [23.5, 0.3, -133.5], half: 1.35, spring: 1.4 }] as Bore[],
  /** Two pillars of coal were left standing to hold the roof. */ pillars: [[25.6, -179.6, 0.95], [30.2, -181.2, 0.8]] as const,
  low: (x: number, z: number) => low(x, z),
};
const on = (b: Bore, x: number, z: number) => { const dx = b.b[0] - b.a[0], dz = b.b[2] - b.a[2], L = Math.hypot(dx, dz), u = ((x - b.a[0]) * dx + (z - b.a[2]) * dz) / L, s = ((x - b.a[0]) * dz - (z - b.a[2]) * dx) / L; return { u, s, L, y: lerp(b.a[1], b.b[1], clamp01(u / L)) }; };
/** How far beside the nearest gallery, seen from above (less than 0 = over it). */
const beside = (x: number, z: number) => { let d = Math.max(Math.abs(x - ROOM.x) - ROOM.a, Math.abs(z - ROOM.z) - ROOM.b); for (const b of MINE.bores) { const { u, s, L } = on(b, x, z), e = Math.max(-u, u - L, 0); d = Math.min(d, Math.hypot(Math.max(0, Math.abs(s) - b.half), e) - (Math.abs(s) < b.half && !e ? b.half - Math.abs(s) : 0)); } return d; };
/** Inside of the piece of ground that is sculpted here: metres from its edge. */
export const mineRoof = (x: number, z: number) => (x < -20 || x > 54 || z < -194 || z > -126 ? -1 : 5.2 + 0.8 * noise(x / 4, z / 4, 661) - beside(x, z));
/** So deep the ground lies under the galleries. */
const low = (x: number, z: number) => { let y = Math.max(Math.abs(x - ROOM.x) - ROOM.a, Math.abs(z - ROOM.z) - ROOM.b) < 1.6 ? ROOM.y : 1e9; for (const b of MINE.bores) { const o = on(b, x, z); if (Math.abs(o.s) < b.half + 1.6 && o.u > -1.6 && o.u < o.L + 1.6) y = Math.min(y, o.y); } return y - 0.7; };
/** The ground as it would lie without galleries. */
const roof = (x: number, z: number) => { const { land, roof } = bigwall(); return land.height(x, z, roof); };
const rough = (x: number, y: number, z: number, s: number, seed: number) => noise((x + y * 0.6) / s, (z - y * 0.8) / s, seed);
const columns = new Map<string, { top: number; edge: number; b: { s: number; y: number; half: number; spring: number; end: number }[] }>();
const column = (x: number, z: number) => { const k = `${x},${z}`; let c = columns.get(k); if (!c) { if (columns.size > 400000) columns.clear(); c = { top: roof(x, z), edge: mineRoof(x, z), b: MINE.bores.map((b) => { const o = on(b, x, z); return { s: o.s, y: o.y, half: b.half, spring: b.spring, end: Math.max(-o.u, o.u - o.L) }; }) }; columns.set(k, c); } return c; };
/** The seam of coal lies between grey rock and rises gently towards the west; it has been cut a little deeper than the rock. */
const bed = (x: number, y: number, z: number) => y - F - 0.067 * (49 - x) + 0.25 * noise(x / 5, z / 5, 664), seam = (x: number, y: number, z: number) => { const s = bed(x, y, z); return smoothstep(0.64, 0.72, s) * smoothstep(2.18, 2.10, s); };
/** What is dug out: less than 0 inside. */
const dug = (x: number, y: number, z: number, c = column(x, z)) => {
  let d = 9; for (const b of c.b) { if (b.end > 3 || Math.abs(b.s) > 5) continue; const w = 0.16 * rough(x, y, z, 1.7, 662) + 0.13 * seam(x, y, z), a = Math.max(vault(b.s, y - b.y, b.half + w, b.spring), b.y - y), e = b.end - 0.6; d = Math.min(d, e > 0 && a > 0 ? Math.hypot(a, e) : Math.max(a, e)); }
  const w = 0.35 * rough(x, y, z, 2.2, 663) + 0.16 * seam(x, y, z); let r = Math.max(block(x - ROOM.x, 0, z - ROOM.z, ROOM.a + w, 9, ROOM.b + w, 1.6), y - ROOM.y - ROOM.high + 0.05 * ((x - ROOM.x) ** 2 + (z - ROOM.z) ** 2) * 0.5 + 0.5 * w, ROOM.y - y); for (const [a, b, q] of MINE.pillars) r = Math.max(r, q + 0.25 * w + 0.22 * Math.max(0, y - ROOM.y - 2) + 0.2 * Math.max(0, 0.8 - y + ROOM.y) - Math.hypot(x - a, z - b)); return Math.min(d, r);
};
/** Lamps in the galleries, right under the roof: which one, how far along. */
let lit: (readonly [number, number, number])[] | null = null;
export const mineLamps = () => (lit ??= ([[0, 4.2], [0, 12], [1, 6], [2, 1.5], [2, 11], [3, 8], [4, 3], [4, 14]] as const).map(([k, u]) => { const b = MINE.bores[k], L = Math.hypot(b.b[0] - b.a[0], b.b[2] - b.a[2]), t = u / L; return [lerp(b.a[0], b.b[0], t), lerp(b.a[2], b.b[2], t), lerp(b.a[1], b.b[1], t)] as const; }).concat([[ROOM.x + 0.2, ROOM.z + 1.6, ROOM.y], [ROOM.x + 0.6, ROOM.z - 3.0, ROOM.y]]).map(([x, z, y]) => { let h = y + 1.8; while (h < y + 5 && dug(x, h, z) < -0.03) h += 0.04; return [x, h - 0.02, z] as const; }));
const mine: Clay = {
  key: 'mine', lo: [-20, F - 1.6, -193], hi: [54, 11.5, -126.5], step: 0.22, tris: 26000, dark: [1.9, 0.2],
  f: (x, y, z) => { const c = column(x, z), t = (y - c.top - 0.03 + 0.55 * smoothstep(1.3, 0, c.edge)) * 0.8; if (c.edge < -0.6) return Math.max(t, 0.6); return smax(smax(t, -dug(x, y, z, c), 0.25), -c.edge, 0.2); },
  hollow: (x, z) => beside(x, z) < 1.2, get lamps() { return mineLamps().map(([x, y, z]) => [x, y - 0.2, z] as const); },
  mat: (x, y, z, _nx, ny) => { const c = column(x, z); if (dug(x, y, z, c) < 0.45 && y < c.top - 0.5) { if (ny > 0.6) return 'minefloor'; const s = bed(x, y, z); return s > 0.68 && s < 2.14 ? 'coalseam' : 'minerock'; } return ny > 0.72 ? 'minespoil' : 'minerock'; },
};

// ------------------------------------------------------------------ the wild Wall
/** The nearest point of the Wall's northern line: how far along, how far beside (positive = home side). */
const LINE = NORTH.filter((m) => m.s > WILD.from - 8 && m.s < WILD.to + 8);
const place = (x: number, z: number): P2 => { let b = LINE[0], d = 1e9; for (const m of LINE) { const e = (m.x - x) ** 2 + (m.z - z) ** 2; if (e < d) { d = e; b = m; } } const a = x - b.x, c = z - b.z; return [b.s + a * b.dx + c * b.dz, a * b.dz - c * b.dx]; };
const TWR = beyond(WILD.tower, 0), /** Floor of the ruined tower, and how high over it the broken top of the Wall meets it. */ TWR_Y = crest(WILD.tower) + 0.2, SILL = way(WILD.tower - WILD.room) - 0.75 - TWR_Y;
const wild = (key: string, q: 1 | -1, seed: number): Clay => {
  const cols = new Map<string, { s: number; off: number; g: number; w: number; high: number; tooth: number; u: number; v: number; bite: number; crumb: number }>();
  const col = (X: number, Z: number) => {
    const k = `${X},${Z}`; let c = cols.get(k); if (c) return c; if (cols.size > 300000) cols.clear(); const x = X * q, z = Z * q, [s, off] = place(x, z), n = noise(s / 5.5, q * 7, seed), n2 = noise(s / 1.9, off / 1.9, seed + 1), gap = Math.abs(s - WILD.gap) - WILD.half - 0.7 * n2;
    /* the closer to the broken place, the lower it stands; past the tower it is only a ridge of stone that nobody climbs */ const full = way(s), worn = 0.55 * clamp01(0.5 + n) + 0.5 * smoothstep(5, 0.4, gap), far = s > WILD.tower ? 1.2 * clamp01(0.4 + noise(s / 7, 3, seed + 2)) : 0;
    c = { s, off, g: gap, w: full, high: full - worn * (0.8 + 0.3 * n2) + far, tooth: Math.max(0, noise(s / 2.1, off > 0 ? 11 : 17, seed + 3) + 0.25) * 1.7 * smoothstep(1.5, 5, gap), u: (x - TWR.x) * TWR.dx + (z - TWR.z) * TWR.dz, v: (x - TWR.x) * TWR.dz - (z - TWR.z) * TWR.dx, bite: noise(x / 3.1, z / 3.1, seed + 4), crumb: noise(x / 0.9, z / 0.9, seed + 5) }; cols.set(k, c); return c;
  };
  const solid = (X: number, y: number, Z: number) => {
    const c = col(X, Z), down = Math.max(0, c.w - y), n = 0.5 * noise((c.s + 3) / 2.3, y / 1.7 + (c.off > 0 ? 5 : 0), seed + 6), eaten = Math.max(0, n + 0.18 - 0.05 * down) * 0.7, side = Math.abs(c.off) - FACE - 0.075 * down + eaten, lip = Math.abs(c.off) > 2.25 - 0.1 * c.crumb ? c.tooth : 0;
    let d = Math.max(side * 0.95, (y - c.high - lip - 0.06 * c.crumb) * 0.85, -c.g * 0.7 + 0.35 * n); d = Math.max(d, WILD.from - c.s, c.s - WILD.to);
    /* the ruined tower: four walls that nobody has touched since the roof came down. One comes in over the top of the Wall and down the rubble, or through a door on either side */ const H = WILD.room, a = Math.abs(c.u), b = Math.abs(c.v), e = Math.max(a, b), t = y - TWR_Y; if (e < H + 3) {
      const th = 1.15, corner = smoothstep(0.62, 0.97, Math.min(a, b) / Math.max(e, 0.1)), over = c.u < -H + 1.6 && Math.abs(c.v + 2.3) < 1.25 + 0.3 * c.crumb, top = over ? SILL : 4.6 + 1.7 * c.bite + 2.6 * corner + (c.u > 1 ? 2.6 : 0) + 0.22 * c.crumb, shell = Math.max(e - H - 0.05 * Math.max(0, 6 - t) + 0.45 * eaten * smoothstep(0.4, 1.4, t), H - th - e, t - top, -t - 1.4);
      const door = Math.max(vault(c.u - 1.6, t, 1.05, 1.5), 2 - b, -t), slit = Math.max(Math.abs(t - 1.75) - 0.5, Math.min(Math.max(Math.abs(c.u + 2.9) - 0.32, 2 - b), Math.max(Math.abs(c.v - 2.6) - 0.32, 2 - a))), walls = Math.max(shell, -door, -slit);
      /* rubble of the fallen roof, a slope from the top of the Wall down to the floor */ const slide = t - (SILL - 0.1 - 0.66 * Math.max(0, c.u + H - 1.0) - 0.85 * Math.max(0, Math.abs(c.v + 2.3) - 1.2) + 0.10 * c.crumb), floor = t - 0.04 * c.crumb - 0.02, inside = Math.max(e - H + 0.12, -t - 1.4);
      d = Math.min(Math.max(d, -Math.max(e - H + 0.15, -t)), walls, Math.max(smin(slide * 0.8, floor, 0.3), inside));
    }
    return d;
  };
  const p = beyond(WILD.from, 0), r = beyond(WILD.to, 0), xs = [p.x * q, r.x * q], zs = [p.z * q, r.z * q];
  return {
    key, lo: [Math.min(...xs) - 7, crest(WILD.from) - 5, Math.min(...zs) - 7], hi: [Math.max(...xs) + 7, way(WILD.to) + 3, Math.max(...zs) + 7], step: 0.26, tris: 24000, dark: [1.4, 0.25], f: solid, hollow: () => false,
    mat: (X, y, Z, nx, ny, nz) => { const c = col(X, Z); void nx; void nz; if (Math.abs(c.u) < WILD.room + 1 && Math.abs(c.v) < WILD.room + 1) return ny > 0.6 && y - TWR_Y < SILL + 0.4 ? 'ruinrubble' : c.bite > 0.45 ? 'ruincore' : 'ruinbrick'; if (ny > 0.62) return c.g < 4 || c.s > WILD.tower ? 'ruinrubble' : 'ruinpaving'; return -c.g > -1.4 || noise(c.s / 2.3, y / 1.7 + (c.off > 0 ? 5 : 0), seed + 6) > 0.35 ? 'ruincore' : c.w - y > 4.4 ? 'ruinstone' : 'ruinbrick'; },
  };
};
export const CLAYS: Clay[] = [mine, wild('wildn', 1, 700), wild('wilds', -1, 740)];
const kept = new Map<string, number[]>();
/** Floors that lie over the ground, or under it. */
export const bigFloors = (x: number, z: number): readonly number[] => { if (Math.abs(z) < 116) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) { l = CLAYS.flatMap((c) => floors(c, x, z)); kept.set(k, l); } return l; };
