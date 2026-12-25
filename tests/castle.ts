import type { Physics } from '../src/physics/Physics';
import { SOLID } from '../src/physics/Physics';
import type { Structure } from '../src/physics/Destruction';
import type { DenDef } from '../src/battle/Dens';
/** Places on the castle wall that one of its stairs leads up to: at the gaps between the battlements, with room behind for others to pass. x runs along the wall, z = 0 is its inner face. */
export function wallDen(ph: Physics, s: Structure, max = 5): DenDef {
  const H = 5.6, at = (x: number, y: number, z: number) => s.toWorld({ x, y, z }), o = at(0, 0, 0), dir = (deg: number) => { const a = (deg * Math.PI) / 180, q = at(Math.cos(a), 0, Math.sin(a)); return { x: q.x - o.x, y: 0, z: q.z - o.z }; }, open = (x: number, y: number, deg: number) => !ph.cast(at(x, H + y, 1.12), dir(deg), 25, SOLID), stand = (x: number, z: number) => { const h = ph.cast(at(x, H + 1, z), { x: 0, y: -1, z: 0 }, 1.5, SOLID); return !!h && Math.abs(h.dist - 1) < 0.08 && !ph.overlapsCapsule(at(x, H + 1.04, z), 0.6, 0.3, SOLID); };
  const spots: { x: number; w: number; low: boolean; v: number }[] = []; for (const way of [-1, 1]) for (let x = 5.3; Math.abs(x) < 17 && stand(x, 0.45); x += way * 0.05) { if (!stand(x, 1.12) || !open(x, 1.64, 90)) continue; let w = 1; while (w < 4 && open(x, 1.64, 90 - w * 15) && open(x, 1.64, 90 + w * 15)) w++; if (w > 1) spots.push({ x, w: w * 2 - 1, low: open(x, 1.03, 90), v: w + (open(x, 1.03, 90) ? 1 : 0) - Math.abs(x - 1) * 0.02 }); }
  const pick: typeof spots = []; for (const q of spots.sort((a, b) => b.v - a.v)) if (pick.length < max && !pick.some((p) => Math.abs(p.x - q.x) < 3.6)) pick.push(q); const r = (v: number) => Math.round(v * 100) / 100, soil = ph.terrain!.height(at(-2.2, 0, -0.85).x, at(-2.2, 0, -0.85).z) - s.at.y;
  const nodes: DenDef['nodes'] = [[-2.2, r(soil), -0.85, -1, 0], [5.1, H, -0.85, 0, 0], [5.3, H, 0.45, 1, 0]], nests: DenDef['nests'] = []; for (const side of [-1, 1]) { let from = 2; for (const q of pick.filter((p) => (p.x - 5.3) * side > 0).sort((a, b) => (a.x - b.x) * side)) { nodes.push([r(q.x), H, 0.45, from, 0]); from = nodes.length - 1; nodes.push([r(q.x), H, 1.12, from, 0]); nests.push({ n: nodes.length - 1, a: 90, w: q.w, low: q.low }); } }
  return { nodes, nests };
}
