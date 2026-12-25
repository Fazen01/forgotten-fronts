import type { War } from '../src/battle/War';
import type { Bot } from '../src/battle/Bot';
import type { warWorld } from './warworld';
import { yawOf } from '../src/core/math';
type World = Awaited<ReturnType<typeof warWorld>>;
/** Everybody but these leaves the field, and nobody makes new plans. */
export function only(war: War, keep: Bot[]) { (war as unknown as { think: number }).think = 1e9; for (const b of war.bots) { if (keep.includes(b)) { if (b.down) { b.down = 0.01; } continue; } b.out = true; b.hit.active = false; b.a.body.setSolid(false); war.sense.remove(b.id); } }
/** A dummy: stands where he is put and does nothing. */
export function still(b: Bot) { const k = b.brain!; k.think = () => {}; k.act = () => {}; b.a.halt(); }
export function put(w: World, b: Bot, x: number, z: number, look?: { x: number; z: number }) { b.a.out(); b.a.halt(); b.a.body.teleport({ x, y: w.hf.height(x, z) + 0.05, z }); b.brain!.fresh(); if (look) b.a.yaw = yawOf(look.x - x, look.z - z); }
/** Open ground: a sees b, and c, further along the same line, sees b as well. */
export function field(w: World, len: number): { a: { x: number; z: number }; b: { x: number; z: number }; c: { x: number; z: number } } {
  const p = (x: number, z: number, h = 1.2) => ({ x, y: w.hf.height(x, z) + h, z }), ok = (q: { x: number; z: number }) => { const k = w.nav.nearest({ x: q.x, y: 0, z: q.z }, 0.8, 1); return k >= 0; };
  for (let x = -120; x < 121; x += 8) for (let z = -150; z < 151; z += 8) for (let k = 0; k < 8; k++) { const s = Math.sin((k * Math.PI) / 4), c = Math.cos((k * Math.PI) / 4), a = { x, z }, b = { x: x + s * len, z: z + c * len }, d = { x: x - s * 14, z: z - c * 14 }; if (Math.abs(b.x) > 150 || Math.abs(b.z) > 160 || ![a, b, d].every(ok)) continue; const y = [a, b, d, { x: x + s * 2, z: z + c * 2 }].map((q) => w.hf.height(q.x, q.z)); if (Math.max(...y) - Math.min(...y) > 0.8 || Math.abs(y[3] - y[0]) > 0.15) continue; if ([0.5, 1.4].every((h) => [a, d].every((q) => w.ph.clear(p(q.x, q.z, h), p(b.x, b.z, h)) && w.leaves.between(p(q.x, q.z, h), p(b.x, b.z, h)) < 0.05))) return { a, b, c: d }; }
  throw new Error('no open ground');
}
export const away = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
