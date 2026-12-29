import { clamp, type V3 } from '../core/math';
import type { Snow } from './Snow';
/** Ground surfaces: they change speed, grip, sound, bullet impact and AI path cost. */
export const Surface = { Snow: 0, Road: 1, Ice: 2, Mud: 3, Rock: 4, /** From here on: summer. */ Grass: 5, Dirt: 6, Forest: 7, Field: 8, Bed: 9, Dry: 10, /** The town: hewn stones in rows, slabs of a pavement, round stones. */ Sett: 11, Slab: 12, Cobble: 13, /** A carpet of fallen beech leaves. */ Leaves: 14, /** Broken bricks. */ Rubble: 15, /** The desert: loose sand, a plain of small stones, clay that has dried and cracked. */ Sand: 16, Gravel: 17, Clay: 18 } as const;
export type SurfaceId = (typeof Surface)[keyof typeof Surface];
export const SURFACE: Record<SurfaceId, { name: string; speed: number; grip: number; cost: number; material: string }> = {
  0: { name: 'snow', speed: 0.84, grip: 9, cost: 1.35, material: 'snow' }, 1: { name: 'road', speed: 1, grip: 12, cost: 1, material: 'snow' }, 2: { name: 'ice', speed: 0.92, grip: 1.7, cost: 1.5, material: 'ice' }, 3: { name: 'mud', speed: 0.9, grip: 9, cost: 1.2, material: 'dirt' }, 4: { name: 'rock', speed: 0.95, grip: 11, cost: 1.3, material: 'rock' },
  5: { name: 'grass', speed: 0.97, grip: 11, cost: 1.15, material: 'dirt' }, 6: { name: 'dirt', speed: 1, grip: 12, cost: 1, material: 'dirt' }, 7: { name: 'forest', speed: 0.95, grip: 11, cost: 1.2, material: 'dirt' }, 8: { name: 'field', speed: 0.86, grip: 10, cost: 1.55, material: 'dirt' }, 9: { name: 'bed', speed: 0.92, grip: 9, cost: 1.25, material: 'dirt' }, 10: { name: 'dry', speed: 0.98, grip: 11, cost: 1.12, material: 'dirt' },
  11: { name: 'sett', speed: 1, grip: 12, cost: 1.04, material: 'stone' }, 12: { name: 'slab', speed: 1, grip: 12, cost: 1, material: 'stone' }, 13: { name: 'cobble', speed: 1, grip: 12, cost: 1.06, material: 'stone' }, 14: { name: 'leaves', speed: 0.95, grip: 10.5, cost: 1.2, material: 'dirt' }, 15: { name: 'rubble', speed: 0.93, grip: 10.5, cost: 1.15, material: 'stone' },
  16: { name: 'sand', speed: 0.94, grip: 10, cost: 1.15, material: 'dirt' }, 17: { name: 'gravel', speed: 1, grip: 11.5, cost: 1.04, material: 'dirt' }, 18: { name: 'clay', speed: 1, grip: 12, cost: 1.02, material: 'dirt' },
};
export const DRY = -999;
/** What blooms where: colour of the petals, and how thick it stands in the fourth channel (255 = in bloom, 128 = only leaves, 0 = nothing). Rows run south to north west of `turn`, east of it from west to east. */
export interface Tulips { x: number; z: number; w: number; d: number; data: Uint8Array; turn: number }
/** Square terrain of n x n samples centred on the origin. Used by physics, AI and rendering alike. */
export class Heightfield {
  readonly cell: number; /** Loose snow or soft soil on top: what leaves marks. */ snow: Snow | null = null; /** Green ground instead of snow. */ summer = false; /** Still water instead of the sea: a lake that goes on to the horizon. */ lake = false; /** Its houses are mirrored in the water. */ mirrors = false; /** Desert: other pictures of the ground than the usual ones (render/Desert.ts), in the same order. */ sands: string[] | null = null; /** Fresh snow blown over ice and roads. */ storm = false; /** Jungle floor, coral sand and a turquoise sea instead of Finnish ground. */ tropic = false; /** A warm open sea one can swim in, also where the ground is not that of the jungle. */ swim = false; /** With swim: the grey water of a northern harbour. */ harbour = false; /** With swim: the bottle green sea of the far north. */ cold = false; /** Floor of a German or Finnish wood: needles, beech leaves, moss, mud. */ woods = false; /** Together with woods: the bottom of a lake that has been let out (surface 18). */ silt = false; /** Together with woods: walls of layered slate, as in the Carpathians. */ slate = false; /** Together with woods: the mountains north of Beiping instead, grass and loess, cliffs, broken bricks. */ hills = false; /** Together with hills: the marble mountains, white gravel instead of broken bricks. */ marble = false; /** Together with hills: Provence in August, burnt grass and red ochre instead of green grass and broken bricks. */ ochre = false; /** Together with both: desert. Sand, gravel and sandstone; green only where there is water. */ sandy = false; /** Together with woods and hills: the yard of a steel works. Cinders, ballast and slag on dry steppe earth. */ works = false; /** Holland behind its dikes: spring grass, bulb fields, brick paving, dunes. */ polder = false; /** Norman hedge country, together with summer: hard road, grassy banks, rows of beans. */ hedged = false; /** Fields of flowers, two samples a metre. */ tulips: Tulips | null = null; /** Height of the water surface at every sample, DRY where there is none. */ water: Float32Array | null = null;
  /** Towns: height of the paved level at every sample (the ground itself drops away under a quay), and sixteen squares a metre: 1 = pavement, 2 = the paved edge of a quay. */ top: Float32Array | null = null; fine: Uint8Array | null = null; /** How much rain water stands here, 0..1: over 0.55 the stones are under water. */ pool: ((x: number, z: number) => number) | null = null;
  constructor(readonly n: number, readonly size: number, readonly h: Float32Array, readonly surf: Uint8Array = new Uint8Array(n * n)) { this.cell = size / (n - 1); if (h.length !== n * n) throw new Error('heightfield size mismatch'); }
  static build(n: number, size: number, fn: (x: number, z: number) => number, surf?: (x: number, z: number, y: number) => SurfaceId) {
    const h = new Float32Array(n * n), s = new Uint8Array(n * n), c = size / (n - 1);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i * c - size / 2, z = j * c - size / 2, y = fn(x, z); h[j * n + i] = y; if (surf) s[j * n + i] = surf(x, z, y); }
    return new Heightfield(n, size, h, s);
  }
  height(x: number, z: number) { const p = this.fine ? this.paved(x, z) : 0; return p ? this.base(x, z, this.top!) + (p === 1 ? 0.11 : 0.02) : this.base(x, z); }
  /** What was laid on the ground here, see fine. */
  paved(x: number, z: number) { const m = this.size * 4, i = Math.floor((x + this.size / 2) * 4), j = Math.floor((z + this.size / 2) * 4); return !this.fine || i < 0 || j < 0 || i >= m || j >= m ? 0 : this.fine[j * m + i]; }
  /** The bare ground, without pavements. */
  private base(x: number, z: number, h = this.h) {
    const m = this.n - 1, u = clamp((x + this.size / 2) / this.cell, 0, m - 1e-4), v = clamp((z + this.size / 2) / this.cell, 0, m - 1e-4), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * this.n + i;
    return (h[k] * (1 - a) + h[k + 1] * a) * (1 - b) + (h[k + this.n] * (1 - a) + h[k + this.n + 1] * a) * b;
  }
  normal(x: number, z: number, out: V3 = { x: 0, y: 1, z: 0 }) { return this.top && this.paved(x, z) ? this.lean(x, z, out) : this.lean(x, z, out, this.h); }
  /** Slope of the paved level, or of the bare ground. */
  lean(x: number, z: number, out: V3, h = this.top ?? this.h) { const e = this.cell, dx = this.base(x - e, z, h) - this.base(x + e, z, h), dz = this.base(x, z - e, h) - this.base(x, z + e, h), l = Math.hypot(dx, 2 * e, dz); out.x = dx / l; out.y = (2 * e) / l; out.z = dz / l; return out; }
  /** Is there a field of tall rye anywhere? */ get crops() { return (this.rye ??= this.summer && this.surf.includes(Surface.Field)); } private rye?: boolean;
  /** How many metres of standing rye a line of sight goes through, counted near both ends. */
  veil(a: V3, b: V3, tall = 1.2) {
    const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.floor(d); let m = 0; for (let i = 0; i <= n; i++) { if (i > 16 && i < n - 16) i = n - 16; const k = d ? i / d : 0, x = a.x + (b.x - a.x) * k, z = a.z + (b.z - a.z) * k; if (this.surface(x, z) === Surface.Field && a.y + (b.y - a.y) * k < this.height(x, z) + tall) m++; } return m;
  }
  surface(x: number, z: number): SurfaceId { if (this.fine && this.paved(x, z) === 2) return 12 as SurfaceId; /* slabs, whatever lies under them */ const m = this.n - 1, i = clamp(Math.round((x + this.size / 2) / this.cell), 0, m), j = clamp(Math.round((z + this.size / 2) / this.cell), 0, m); return this.surf[j * this.n + i] as SurfaceId; }
  /** How deep the water is here, metres. */
  depth(x: number, z: number) { const l = this.level(x, z); return l <= DRY ? 0 : Math.max(0, l - this.height(x, z)); }
  /** Height of the water surface here, DRY if there is no water near. */
  level(x: number, z: number) { const w = this.water; if (!w) return DRY; const m = this.n - 1, i = clamp(Math.floor((x + this.size / 2) / this.cell), 0, m - 1), k = clamp(Math.floor((z + this.size / 2) / this.cell), 0, m - 1) * this.n + i; return Math.max(w[k], w[k + 1], w[k + this.n], w[k + this.n + 1]); }
  inside(x: number, z: number, margin = 0) { const h = this.size / 2 - margin; return x > -h && x < h && z > -h && z < h; }
}
