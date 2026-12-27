import type { V3 } from '../core/math';
/** A body part as a capsule from a to b. mult scales bullet damage. */
export interface HitPart { name: 'head' | 'torso' | 'legs' | 'arms'; a: V3; b: V3; r: number; mult: number }
export interface HitTarget { id: number; team: number; pos: V3; /** Bounding radius round pos + 0.9 m. */ bound: number; parts: HitPart[]; active: boolean; ref?: unknown }
const sub = (a: V3, b: V3) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }), dot = (a: V3, b: V3) => a.x * b.x + a.y * b.y + a.z * b.z;
/** Where a ray enters a capsule (distance along dir), or -1. */
export function rayCapsule(o: V3, d: V3, max: number, a: V3, b: V3, r: number): number {
  const ba = sub(b, a), oa = sub(o, a), baba = dot(ba, ba), bard = dot(ba, d), baoa = dot(ba, oa), rdoa = dot(d, oa), oaoa = dot(oa, oa), A = baba - bard * bard;
  let B = baba * rdoa - baoa * bard, C = baba * oaoa - baoa * baoa - r * r * baba, h = B * B - A * C, best = -1;
  if (A > 1e-9 && h >= 0) { const t = (-B - Math.sqrt(h)) / A, y = baoa + t * bard; if (y > 0 && y < baba) best = t; }
  if (best < 0) for (const p of [a, b]) { const oc = sub(o, p); B = dot(d, oc); C = dot(oc, oc) - r * r; h = B * B - C; if (h > 0) { const t = -B - Math.sqrt(h); if (t >= 0 && (best < 0 || t < best)) best = t; } }
  return best >= 0 && best <= max ? best : -1;
}
/** Characters' body parts, tested directly by bullets. Much cheaper than a physics collider per limb. */
export class Hitboxes {
  readonly targets = new Map<number, HitTarget>(); private next = 1;
  add(t: Omit<HitTarget, 'id'>) { const x = { ...t, id: this.next++ }; this.targets.set(x.id, x); return x; }
  remove(id: number) { this.targets.delete(id); }
  /** Rough standing/crouched/prone parts, for whoever has no body on the screen to take exact ones from. */
  static pose(t: HitTarget, p: V3, yaw: number, stance: 'stand' | 'crouch' | 'prone', /** Head this far to the right, metres. */ lean = 0) {
    t.pos = { ...p }; const s = Math.sin(yaw), c = Math.cos(yaw), at = (f: number, y: number, side = 0): V3 => ({ x: p.x - s * f + c * side, y: p.y + y, z: p.z - c * f - s * side });
    if (stance === 'prone') t.parts = [{ name: 'head', a: at(0.62, 0.3), b: at(0.7, 0.32), r: 0.13, mult: 4 }, { name: 'torso', a: at(0.35, 0.2), b: at(-0.2, 0.18), r: 0.2, mult: 1 }, { name: 'legs', a: at(-0.4, 0.14), b: at(-1, 0.12), r: 0.15, mult: 0.6 }];
    else { const k = stance === 'crouch' ? 0.64 : 1, f = stance === 'crouch' ? 0.12 : 0; t.parts = [{ name: 'head', a: at(f, 1.6 * k, lean), b: at(f, 1.68 * k, lean), r: 0.13, mult: 4 }, { name: 'torso', a: at(f, 1.36 * k, lean * 0.75), b: at(0, 0.98 * k, lean * 0.25), r: 0.21, mult: 1 }, { name: 'legs', a: at(0, 0.8 * k), b: at(0, 0.16), r: 0.17, mult: 0.6 }]; }
  }
  cast(o: V3, d: V3, max: number, skip?: number): { target: HitTarget; part: HitPart; dist: number } | null {
    let best: { target: HitTarget; part: HitPart; dist: number } | null = null;
    for (const t of this.targets.values()) {
      if (!t.active || t.id === skip) continue; const x = t.pos.x - o.x, y = t.pos.y + 0.9 - o.y, z = t.pos.z - o.z, k = Math.max(0, Math.min(max, x * d.x + y * d.y + z * d.z)), ex = x - d.x * k, ey = y - d.y * k, ez = z - d.z * k; if (ex * ex + ey * ey + ez * ez > t.bound * t.bound) continue;
      let near = -1, part: HitPart | null = null; const far = best ? best.dist : max; for (const p of t.parts) { const h = rayCapsule(o, d, max, p.a, p.b, p.r); if (h >= 0) { if (near < 0 || h < near) near = h; if (!part || p.mult > part.mult) part = p; } }
      if (part && near < far) best = { target: t, part, dist: near }; // straight through an arm into the chest counts as the chest
    }
    return best;
  }
}
