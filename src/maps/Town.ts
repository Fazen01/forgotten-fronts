import { clamp, clamp01, lerp, smoothstep } from '../core/math';
import { DRY, Heightfield, type SurfaceId } from '../physics/Heightfield';
import { noise } from './Land';
/** Turns a plan of streets, squares and shores into ground: roadways of stone, raised pavements with kerbs, tram rails, quays that drop straight into the water, and puddles where water would gather. */
export type P2 = [x: number, z: number];
export type Stone = 'sett' | 'cobble';
export interface Street { pts: P2[]; /** Half the width of the roadway. */ half: number; /** Width of the pavements: both, or left and right seen from the start of the street. 0 = none. */ walk?: number | [number, number]; stone?: Stone; /** Tram tracks: how far their middle lies to the right of the middle of the street. */ rails?: number[] }
export interface Square { poly: P2[]; stone: Stone | 'slab'; /** Which way the rows of stones run, radians. */ turn?: number; /** A pavement around it. */ walk?: number }
/** A piece of land with water around it. Without lands the whole map is dry. */
export interface Shore { poly: P2[]; /** Where the shore is natural and not a wall. Let it change between two whole metres (x < -107, not x <= -107): the quay ends on a line of the ground's squares. */ wild?(x: number, z: number): boolean; /** Width of the paved edge along the wall. */ wide?: number }
export interface TownPlan { size: number; streets: Street[]; squares?: Square[]; shores?: Shore[]; /** Height of the land, also right up to the quays. */ land(x: number, z: number): number; /** Height of the water, and of its bed. */ water?: number; bed?(x: number, z: number): number; /** What lies between the streets. */ ground?(x: number, z: number): SurfaceId; /** Gateways: no pavement within r of these. */ gaps?: [x: number, z: number, r: number][]; /** Puddles wanted here, besides those that form by themselves: more than 0 = wetter. */ pools?: [x: number, z: number, r: number, k?: number][]; seed?: number }
/** How high a pavement lies above the street. */
export const KERB = 0.11;
/** Gauge of the Viipuri tram. */
const GAUGE = 1.0, FINE = 4, SUNK = 1.7, TILE = 8, REACH = 12;
/** Which part of the paving a corner belongs to. */
export const Part = { Slab: 0, Kerb: 1, Face: 2, Rail: 3, Wall: 4, Edge: 5 } as const;
/** Paving that lies on the ground: corners, slopes, and for each corner (along, across or up, part). */
export interface Paving { pos: Float32Array; normal: Float32Array; at: Float32Array; index: Uint32Array; /** The triangles people walk on and bump into: the first so many of index. */ solid: number }
/** Water level and direction of the stones, two samples a metre: r = water, g = direction (0..255 = half a turn), b = how close to a kerb. */
export interface Wet { n: number; data: Uint8Array }

const seg = (x: number, z: number, a: P2, b: P2) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = clamp01(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1e-9)), ex = x - a[0] - dx * t, ez = z - a[1] - dz * t; return { d: Math.hypot(ex, ez), /** How far to the right of the line. */ side: (dx * (z - a[1]) - dz * (x - a[0])) / (Math.hypot(dx, dz) || 1) }; };
/** Distance to the edge of a polygon, less than 0 inside. */
export function inPoly(x: number, z: number, p: P2[]) { let d = 1e9, on = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { d = Math.min(d, seg(x, z, p[j], p[i]).d); if (p[i][1] > z !== p[j][1] > z && x < ((p[j][0] - p[i][0]) * (z - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) on = !on; } return on ? -d : d; }
/** The smaller of two, rounded where they meet: that is what makes the kerb bend around a street corner. */
const join = (a: number, b: number, k: number) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
/** Direction of a line, as half a turn: 0..1. */
const heading = (a: P2, b: P2) => { const t = Math.atan2(b[1] - a[1], b[0] - a[0]) / Math.PI; return ((t % 1) + 1) % 1; };

export class Town {
  readonly hf: Heightfield; readonly paving: Paving; readonly wet: Wet; /** Tram rails: lines on the ground. */ readonly tracks: P2[][] = []; /** Lines along the top of every quay, in order, water on the outside. */ readonly quays: P2[][] = []; private n: number; private half: number;
  constructor(readonly plan: TownPlan) {
    const { size } = plan, n = (this.n = size + 1), o = (this.half = size / 2), h = new Float32Array(n * n), top = new Float32Array(n * n), surf = new Uint8Array(n * n), level = plan.water ?? DRY;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = i - o, z = j - o, k = j * n + i, land = plan.land(x, z); top[k] = land; h[k] = land; let s: SurfaceId = plan.ground?.(x, z) ?? 5, under = false, q = 9;
      const sh = this.shore(x, z); if (sh) { const bed = plan.bed?.(x, z) ?? level - 1.2; const bank = lerp(bed, land, smoothstep(5.5, -4.5, sh.d + 1.6 * noise(x / 7, z / 7, 41) + 0.7 * noise(x / 2.3, z / 2.3, 42))); if (sh.wild) { h[k] = top[k] = bank; if (h[k] < level + 0.28) s = 9; } else if (sh.d > -SUNK) { h[k] = lerp(bed, Math.min(bank, land - 0.35), smoothstep(4, 0.9, (q = this.toBank(x, z, sh)))); if (h[k] < level + 0.28) s = 9; under = q < 1.5; } }
      if (!under && (!sh || sh.d < (sh.wild ? 1.5 : 0))) { const r = this.road(x, z); if (r < 0.35) s = this.stone(x, z) === 'cobble' ? 13 : 11; if (this.raised(x, z) < 0) s = 12; } surf[k] = s;
    }
    const hf = (this.hf = new Heightfield(n, size, h, surf)); hf.summer = true; if (level > DRY) hf.water = new Float32Array(n * n).fill(DRY).map((_, k) => { const d = this.shore((k % n) - o, Math.floor(k / n) - o)?.d ?? -99; return d > (h[k] < level + 0.5 ? -7 : -2.5) ? level : DRY; });
    hf.top = top; hf.fine = new Uint8Array((size * FINE) ** 2); this.paving = this.pave(); this.wet = this.puddles(); const { n: m, data } = this.wet; hf.pool = (x, z) => { const i = Math.floor((x + o) * 2), j = Math.floor((z + o) * 2); return i < 0 || j < 0 || i >= m || j >= m ? 0 : data[(j * m + i) * 4] / 255; };
  }
  /** What lies near a spot, so that a whole city is laid out in a second and not in twenty: the pieces of street within reach, the squares, and how far the shore is if it is far. */
  private tiles = new Map<number, { streets: { s: Street; k: number[] }[]; squares: Square[]; far: { d: number; wild: boolean; of: Shore } | null }>();
  private near(x: number, z: number) {
    const i = Math.floor(x / TILE), j = Math.floor(z / TILE), key = (i + 512) * 1024 + j + 512, have = this.tiles.get(key); if (have) return have; const X = (i + 0.5) * TILE, Z = (j + 0.5) * TILE, r = TILE * 0.71 + REACH, sh = this.coast(X, Z), t = { streets: this.plan.streets.map((s) => ({ s, k: s.pts.slice(1).flatMap((p, k) => (seg(X, Z, s.pts[k], p).d < r + s.half ? [k] : [])) })).filter((q) => q.k.length), squares: (this.plan.squares ?? []).filter((q) => inPoly(X, Z, q.poly) < r), far: sh && Math.abs(sh.d) > r ? { ...sh, wild: false } : null }; this.tiles.set(key, t); return t;
  }
  /** Distance to the edge of the roadway, less than 0 on it. */
  road(x: number, z: number) { let d = 1e9; const t = this.near(x, z); for (const { s, k } of t.streets) { let m = 1e9; for (const i of k) m = Math.min(m, seg(x, z, s.pts[i], s.pts[i + 1]).d); d = d > 900 ? m - s.half : join(d, m - s.half, 5); } for (const q of t.squares) { const e = inPoly(x, z, q.poly); d = q.stone === 'slab' ? Math.max(d, -e) : join(d, e, 3); } return d; }
  /** Distance to where the pavements end toward the houses, less than 0 on street and pavement alike. */
  private walk(x: number, z: number) { let d = 1e9; const t = this.near(x, z); for (const { s, k } of t.streets) { const w = s.walk ?? 0, [l, r] = typeof w === 'number' ? [w, w] : w; if (!l && !r) continue; let m = 1e9, side = 0; for (const i of k) { const q = seg(x, z, s.pts[i], s.pts[i + 1]); if (q.d < m) { m = q.d; side = q.side; } } if (l && r) d = Math.min(d, m - s.half - (side > 0 ? r : l)); else d = Math.min(d, Math.max(m - s.half - (l || r), l ? side : -side)); } for (const q of t.squares) if (q.stone === 'slab' || q.walk) d = Math.min(d, inPoly(x, z, q.poly) - (q.walk ?? 0)); return d; }
  /** Less than 0 on a raised pavement. */
  raised(x: number, z: number) { let g = Math.max(-this.road(x, z), this.walk(x, z)); for (const [a, b, r] of this.plan.gaps ?? []) g = Math.max(g, r - Math.hypot(x - a, z - b)); return g; }
  /** Nearest shore: how far out (less than 0 = on land) and whether it is natural there. */
  shore(x: number, z: number): { d: number; wild: boolean; of: Shore } | null { if (!this.plan.shores?.length) return null; return this.near(x, z).far ?? this.coast(x, z); }
  private coast(x: number, z: number): { d: number; wild: boolean; of: Shore } | null { let b: { d: number; wild: boolean; of: Shore } | null = null; for (const s of this.plan.shores ?? []) { const d = inPoly(x, z, s.poly); if (!b || d < b.d) b = { d, wild: false, of: s }; } if (b) b.wild = !!b.of.wild?.(x, z); return b; }
  /** How far along a quay it is to where the shore turns natural, 9 if that is not near. The bank runs on for a bit in front of the wall and under the paving, so that no ditch opens between them. */
  private toBank(x: number, z: number, s: { d: number; of: Shore }) { let q = 9; if (s.of.wild && s.d < 7) for (let b = -4; b <= 4; b++) for (let a = -4; a <= 4; a++) { const r = Math.hypot(a, b); if (r < Math.min(q, 4.1) && s.of.wild(x + a, z + b) && Math.abs(inPoly(x + a, z + b, s.of.poly) - s.d) < 1.5) q = r; } return q; }
  /** Less than 0 on the paved edge of a quay. */
  private quay(x: number, z: number) { const s = this.shore(x, z); return !s || s.wild ? 9 : Math.max(s.d, -s.d - (s.of.wide ?? 3)); }
  /** The street or square a spot belongs to: its stone and which way the rows run. */
  private under(x: number, z: number): { stone: Stone; turn: number } { let d = 1e9, stone: Stone = 'sett', turn = 0; const t = this.near(x, z); for (const { s, k } of t.streets) for (const i of k) { const e = seg(x, z, s.pts[i], s.pts[i + 1]).d - s.half; if (e < d) { d = e; stone = s.stone ?? 'sett'; turn = heading(s.pts[i], s.pts[i + 1]) + 0.5; } } for (const q of t.squares) { const e = inPoly(x, z, q.poly); if (e < Math.max(d, -1.5) && e < 3) { d = e; if (q.stone !== 'slab') stone = q.stone; turn = (q.turn ?? 0) / Math.PI; } } const sh = this.shore(x, z); if (sh && !sh.wild && sh.d > -(sh.of.wide ?? 3)) { let m = 1e9; const p = sh.of.poly; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const e = seg(x, z, p[j], p[i]).d; if (e < m) { m = e; turn = heading(p[j], p[i]); } } } return { stone, turn: ((turn % 1) + 1) % 1 }; }
  private stone(x: number, z: number) { return this.under(x, z).stone; }

  /** Height of the paved level in one of the two triangles of a ground square, the same triangles the ground is drawn with. */
  private flat(x: number, z: number) { const { n, half: o, hf } = this, u = clamp(x + o, 0, n - 1 - 1e-4), v = clamp(z + o, 0, n - 1 - 1e-4), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * n + i, t = hf.top!; return a + b < 1 ? t[k] + (t[k + 1] - t[k]) * a + (t[k + n] - t[k]) * b : t[k + n + 1] + (t[k + n] - t[k + n + 1]) * (1 - a) + (t[k + 1] - t[k + n + 1]) * (1 - b); }
  private pave(): Paving {
    const { n, half: o, plan } = this, P: number[] = [], N: number[] = [], A: number[] = [], I: number[] = [], F = this.hf.fine!, fn = plan.size * FINE, level = plan.water ?? DRY;
    const add = (x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number, part: number) => { const l = Math.hypot(nx, ny, nz); P.push(x, y, z); N.push(nx / l, ny / l, nz / l); A.push(u, v, part); return P.length / 3 - 1; };
    /** Covers every place where g is less than 0, and gives back the outline as chains of points. */
    const cover = (g: (x: number, z: number) => number, lift: number, code: number) => {
      const seen = new Map<string, number>(), slope = { x: 0, y: 1, z: 0 }, put = (x: number, z: number) => { const key = `${Math.round(x * 512)},${Math.round(z * 512)}`; let i = seen.get(key); if (i === undefined) { this.lean(x, z, slope); seen.set(key, (i = add(x, this.flat(x, z) + lift, z, slope.x, slope.y, slope.z, 0, 0, Part.Slab))); } return i; }, cut = new Map<string, [string, string][]>(), at = new Map<string, P2>(), tri = (a: P2, b: P2, c: P2) => { const i = put(...a), j = put(...b), k = put(...c); if (i !== j && j !== k && i !== k) I.push(i, j, k); };
      for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) {
        const x = i - o, z = j - o, mid = g(x + 0.5, z + 0.5); if (mid > 1.1) continue; const full = mid < -1.1; if (full) { tri([x, z], [x, z + 1], [x + 1, z]); tri([x + 1, z], [x, z + 1], [x + 1, z + 1]); }
        const s = 1 / FINE, G: number[] = []; for (let b = 0; b <= FINE; b++) for (let a = 0; a <= FINE; a++) { G.push(full ? -1 : g(x + a * s, z + b * s)); if (a < FINE && b < FINE && (full || g(x + (a + 0.5) * s, z + (b + 0.5) * s) < 0)) F[(j * FINE + b) * fn + i * FINE + a] = code; } if (full) continue;
        for (let b = 0; b < FINE; b++) for (let a = 0; a < FINE; a++) { const q = (da: number, db: number) => ({ p: [x + (a + da) * s, z + (b + db) * s] as P2, g: G[(b + db) * (FINE + 1) + a + da] }); for (const t of [[q(0, 0), q(0, 1), q(1, 0)], [q(1, 0), q(0, 1), q(1, 1)]]) {
          const inn = t.filter((c) => c.g < 0).length; if (!inn) continue; if (inn === 3) { tri(t[0].p, t[1].p, t[2].p); continue; }
          const poly: P2[] = [], ends: P2[] = []; for (let e = 0; e < 3; e++) { const c = t[e], d = t[(e + 1) % 3]; if (c.g < 0) poly.push(c.p); if (c.g < 0 !== d.g < 0) { const [l, h] = c.p[0] < d.p[0] || (c.p[0] === d.p[0] && c.p[1] < d.p[1]) ? [c, d] : [d, c], f = l.g / (l.g - h.g), m: P2 = [l.p[0] + (h.p[0] - l.p[0]) * f, l.p[1] + (h.p[1] - l.p[1]) * f]; poly.push(m); ends.push(m); } }
          for (let e = 1; e + 1 < poly.length; e++) tri(poly[0], poly[e], poly[e + 1]); if (ends.length === 2) { const [p, r] = ends.map((m) => { const key = `${Math.round(m[0] * 4096)},${Math.round(m[1] * 4096)}`; at.set(key, m); return key; }); if (p !== r) for (const [f, to] of [[p, r], [r, p]]) { const l = cut.get(f); if (l) l.push([f, to]); else cut.set(f, [[f, to]]); } }
        } }
      }
      const chains: P2[][] = [], used = new Set<string>(), walkOn = (from: string) => { const c = [from]; for (;;) { const f = c[c.length - 1], e = cut.get(f)!.find(([a, b]) => !used.has(`${a}|${b}`)); if (!e) break; used.add(`${e[0]}|${e[1]}`); used.add(`${e[1]}|${e[0]}`); c.push(e[1]); } return c; };
      for (const loose of [true, false]) for (const [k, l] of cut) if ((!loose || l.length === 1) && l.some(([a, b]) => !used.has(`${a}|${b}`))) { const c = walkOn(k); if (c.length > 1) chains.push(c.map((q) => at.get(q)!)); } return chains;
    };
    const up = plan.streets.some((s) => s.walk) || plan.squares?.length ? cover((x, z) => { const q = this.quay(x, z), s = this.shore(x, z); return Math.max(this.raised(x, z), -q + 0.02, s ? s.d - (s.wild ? 1.5 : 0) : -9 /* never out over the water */); }, KERB, 1) : [], sea = plan.shores?.length ? cover((x, z) => this.quay(x, z), 0.02, 2) : [];
    // kerbs: a row of stones along the edge, and its face toward the street
    const out = (g: (x: number, z: number) => number, [x, z]: P2): P2 => { const e = 0.05, a = g(x + e, z) - g(x - e, z), b = g(x, z + e) - g(x, z - e), l = Math.hypot(a, b) || 1; return [a / l, b / l]; }, sheet = (a: number[], b: number[], flip: boolean) => { for (let i = 0; i + 1 < a.length; i++) if (flip) I.push(a[i], b[i], a[i + 1], a[i + 1], b[i], b[i + 1]); else I.push(a[i], a[i + 1], b[i], a[i + 1], b[i + 1], b[i]); };
    const g1 = (x: number, z: number) => this.raised(x, z); for (const c of up) { const rows: number[][] = [[], [], [], []]; let u = 0, turn = 0; c.forEach((p, i) => { if (i) u += Math.hypot(p[0] - c[i - 1][0], p[1] - c[i - 1][1]); const [nx, nz] = out(g1, p), y = this.flat(...p) + KERB; if (i) turn += (p[0] - c[i - 1][0]) * nz - (p[1] - c[i - 1][1]) * nx; rows[0].push(add(p[0] - nx * 0.15, y + 0.004, p[1] - nz * 0.15, 0, 1, 0, u, 0, Part.Kerb)); rows[1].push(add(p[0] - nx * 0.02, y + 0.007, p[1] - nz * 0.02, nx * 0.25, 1, nz * 0.25, u, 0.13, Part.Kerb)); rows[2].push(add(p[0], y - 0.014, p[1], nx, 0.45, nz, u, 0.16, Part.Face)); rows[3].push(add(p[0] + nx * 0.006, y - KERB - 0.16, p[1] + nz * 0.006, nx, 0.06, nz, u, 0.42, Part.Face)); }); for (let r = 0; r < 3; r++) sheet(rows[r], rows[r + 1], turn > 0); }
    // quays: a coping of long stones and a wall down to the bed. Where the shore turns natural both bend inland, or one could look in under the paving. The side toward the land has neither
    for (const l of this.walls(sea)) {
      const rows: number[][] = [[], [], [], [], [], []]; let u = 0, turn = 0; l.forEach(({ p, o, n: [nx, nz], y, down }, i) => {
        const at = (r: number, t: number, v: number, ny: number, k: number, up: number, part: number) => rows[r].push(add(p[0] + o[0] * t, v - down, p[1] + o[1] * t, nx * k, ny, nz * k, u, up, part)); if (i) { const q = l[i - 1].p; u += Math.hypot(p[0] - q[0], p[1] - q[1]); turn += (p[0] - q[0]) * nz - (p[1] - q[1]) * nx; }
        const low = Math.min(level, this.hf.height(p[0] + nx, p[1] + nz)) - 0.9; at(0, -0.55, y + 0.045, 1, 0, 0, Part.Edge); at(1, 0.05, y + 0.05, 1, 0.2, 0.6, Part.Edge); at(2, 0.07, y - 0.02, 0.3, 1, 0.67, Part.Edge); at(3, 0.06, y - 0.27, -0.1, 1, 0.92, Part.Edge); at(4, 0, y - 0.29, 0, 1, y - 0.29 - level, Part.Wall); at(5, 0.12, low + down, 0.05, 1, low - level, Part.Wall);
      }); for (let r = 0; r < 5; r++) sheet(rows[r], rows[r + 1], turn > 0); const line = l.filter((c, i) => !c.end || (l[i + 1] && !l[i + 1].end) || (i && !l[i - 1].end)).map((c) => c.p); if (turn > 0) line.reverse(); this.quays.push(line);
    }
    const solid = I.length; // rails: thin strips of steel on the stones, nothing to stumble over
    for (const s of plan.streets) for (const off of s.rails ?? []) { const mid = this.beside(s.pts, off); this.tracks.push(mid); for (const e of [-GAUGE / 2, GAUGE / 2]) { const l = this.beside(mid, e), a: number[] = [], b: number[] = []; let u = 0; l.forEach((p, i) => { const q = l[Math.min(l.length - 1, i + 1)], r = l[Math.max(0, i - 1)], k = Math.hypot(q[0] - r[0], q[1] - r[1]) || 1, nx = -(q[1] - r[1]) / k, nz = (q[0] - r[0]) / k, inn = e < 0 ? 1 : -1; if (i) u += Math.hypot(p[0] - r[0], p[1] - r[1]); const w = (t: number) => { const x = p[0] + nx * t * inn, z = p[1] + nz * t * inn; return [x, this.flat(x, z) + 0.012, z] as const; }, c = w(-0.045), d = w(0.075); a.push(add(...c, 0, 1, 0, u, 0, Part.Rail)); b.push(add(...d, 0, 1, 0, u, 1, Part.Rail)); }); sheet(a, b, e < 0); } }
    return { pos: Float32Array.from(P), normal: Float32Array.from(N), at: Float32Array.from(A), index: Uint32Array.from(I), solid };
  }
  /** The walls of the quays, from the outlines of their paved edge: along the water, and at each end around the corner to the back of the paving. o = which way is out, longer at corners so that the stones keep their width; n = the way the face looks. */
  private walls(sea: P2[][]) {
    type Col = { p: P2; o: P2; n: P2; y: number; down: number; end?: boolean }; const d0 = (x: number, z: number) => this.shore(x, z)?.d ?? -9, out = ([x, z]: P2): P2 => { const e = 0.05, a = d0(x + e, z) - d0(x - e, z), b = d0(x, z + e) - d0(x, z - e), l = Math.hypot(a, b) || 1; return [a / l, b / l]; };
    const backs = sea.flatMap((c) => [c[0], c[c.length - 1]]).filter((p) => d0(...p) < -1);
    /** From a corner at the water to where the paving ends on the land side. */
    const bend = ({ p: K, n: m }: Col): Col[] => {
      const wide = this.shore(...K)?.of.wide ?? 3; let E: P2 | null = null, far = wide * 2; for (const p of backs) { const r = Math.hypot(p[0] - K[0], p[1] - K[1]); if (r < far) { far = r; E = p; } } if (!E) return []; const d: P2 = [(E[0] - K[0]) / far, (E[1] - K[1]) / far], n = ([[-d[1], d[0]], [d[1], -d[0]]] as P2[]).find((q) => this.shore((K[0] + E![0]) / 2 + q[0] * 0.3, (K[1] + E![1]) / 2 + q[1] * 0.3)?.wild); if (!n) return [];
      const f = Math.max(0.5, 1 + m[0] * n[0] + m[1] * n[1]), o: P2 = [(m[0] + n[0]) / f, (m[1] + n[1]) / f], y = (p: P2) => this.flat(p[0] - n[0] * 0.1, p[1] - n[1] * 0.1), k = Math.ceil(far / 0.5), r: Col[] = [{ p: K, o, n: m, y: y(K), down: 0, end: true }, { p: K, o, n, y: y(K), down: 0, end: true }]; for (let i = 1; i <= k; i++) { const p: P2 = [K[0] + ((E[0] - K[0]) * i) / k, K[1] + ((E[1] - K[1]) * i) / k]; r.push({ p, o: n, n, y: y(p), down: 0, end: true }); }
      r.push({ p: [E[0] + d[0] * 0.4, E[1] + d[1] * 0.4], o: n, n, y: y(E), down: 0.4, end: true }); return r; // the last stone dives into the ground
    };
    return sea.flatMap((all) => { const c: P2[][] = [[]]; for (const p of all) { if (d0(...p) > -0.6) c[c.length - 1].push(p); else if (c[c.length - 1].length) c.push([]); }
      return c.filter((l) => l.length > 1).map((l): Col[] => { const line = l.filter((_, i) => !i || i === l.length - 1 || i % 2 === 0).map((p): Col => { const n = out(p); return { p, o: n, n, y: this.flat(...p), down: 0 }; }), a = bend(line[0]), b = bend(line[line.length - 1]); return [...a.reverse(), ...(a.length ? line.slice(1) : line).slice(0, b.length ? -1 : undefined), ...b]; }); });
  }
  private lean(x: number, z: number, out: { x: number; y: number; z: number }) { const e = 1, a = this.flat(x - e, z) - this.flat(x + e, z), b = this.flat(x, z - e) - this.flat(x, z + e), l = Math.hypot(a, 2 * e, b); out.x = a / l; out.y = (2 * e) / l; out.z = b / l; }
  /** A line beside another one, bends rounded, a point at least every metre. off > 0 = to the right. */
  private beside(p: P2[], off: number): P2[] {
    const q: P2[] = []; for (let i = 0; i < p.length; i++) { const a = p[i - 1], b = p[i], c = p[i + 1]; if (!a || !c) { q.push(b); continue; } const la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), turn = Math.abs(Math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]))); if (turn < 0.06) { q.push(b); continue; } const r = Math.min(11, la * 0.45, lc * 0.45), s: P2 = [b[0] - ((b[0] - a[0]) / la) * r, b[1] - ((b[1] - a[1]) / la) * r], e: P2 = [b[0] + ((c[0] - b[0]) / lc) * r, b[1] + ((c[1] - b[1]) / lc) * r], m = Math.max(4, Math.ceil(r * turn)); for (let k = 0; k <= m; k++) { const t = k / m, u = 1 - t; q.push([u * u * s[0] + 2 * u * t * b[0] + t * t * e[0], u * u * s[1] + 2 * u * t * b[1] + t * t * e[1]]); } }
    const l: P2[] = [q[0]]; for (let i = 1; i < q.length; i++) { const a = q[i - 1], d = Math.hypot(q[i][0] - a[0], q[i][1] - a[1]), m = Math.max(1, Math.ceil(d)); if (d < 0.02) continue; for (let k = 1; k <= m; k++) l.push([lerp(a[0], q[i][0], k / m), lerp(a[1], q[i][1], k / m)]); }
    return l.map((b, i) => { const a = l[Math.max(0, i - 1)], c = l[Math.min(l.length - 1, i + 1)], k = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; return [b[0] - ((c[1] - a[1]) / k) * off, b[1] + ((c[0] - a[0]) / k) * off]; });
  }
  /** Water gathers along the kerbs, in hollows and where it is level. */
  private puddles(): Wet {
    const { plan, hf, half: o } = this, n = plan.size * 2, data = new Uint8Array(n * n * 4), seed = plan.seed ?? 7, s0 = { x: 0, y: 1, z: 0 };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / 2 - o, z = (j + 0.5) / 2 - o, k = (j * n + i) * 4, s = hf.surface(x, z); if (s === 5 || s === 7 || s === 9 || s === 10) continue; const stone = s === 11 || s === 12 || s === 13, r = stone ? this.road(x, z) : 1, g = r < 0 ? smoothstep(-1.5, -0.15, r) * smoothstep(3, 0.4, this.raised(x, z)) : 0; hf.lean(x, z, s0); const slope = Math.sqrt(Math.max(0, 1 - s0.y * s0.y));
      let w = 0.205 + 0.42 * noise(x / 6.5, z / 6.5, seed) + 0.2 * noise(x / 2.4, z / 2.4, seed + 1) + 0.12 * noise(x / 23, z / 23, seed + 2) + 0.21 * g - (r >= 0 && stone ? 0.16 : 0) - Math.max(0, slope - 0.012) * 7; for (const [a, b, q, m = 0.4] of plan.pools ?? []) w += m * smoothstep(q, q * 0.35, Math.hypot(x - a, z - b)); data[k] = clamp(Math.round(w * 255), 0, 255); data[k + 1] = Math.round(this.under(x + 0.35 * noise(x / 1.3, z / 1.3, 5), z + 0.35 * noise(x / 1.3, z / 1.3, 6)).turn * 255) % 255; data[k + 2] = Math.round(g * 255); data[k + 3] = 255;
    } return { n, data };
  }
}
