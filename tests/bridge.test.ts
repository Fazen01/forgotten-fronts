import { beforeAll, describe, expect, test } from 'vitest';
import { mapWorld } from './mapworld';
import { DT, world } from './world';
import { Tank, T26, VICKERS, type TankDef } from '../src/physics/Tank';
import type { Piece, Structure } from '../src/physics/Destruction';
import { clamp, smoothstep, wrapAngle, yawOf } from '../src/core/math';
import type { SurfaceId } from '../src/physics/Heightfield';
/** Tanks at the bridge: it carries them, a glancing touch leaves the railing up, and whoever drops into the river gets out again. */
let w: Awaited<ReturnType<typeof mapWorld>>, bridge: Structure; const TANKS = [T26, VICKERS], whole = (p: Piece) => p.state === 'ok' || p.state === 'hurt', lean = (t: Tank) => { const q = t.body.rotation(); return 1 - 2 * (q.x * q.x + q.z * q.z); };
beforeAll(async () => { w = await mapWorld(false); bridge = w.placed.find((p) => p.n === 'bridge')!.s; }, 60000);
const step = (t: Tank) => { w.d.ram(t); w.ph.fixed(DT); w.d.fixed(DT); }, at = (def: TankDef, x: number, z: number, yaw: number) => new Tank(w.ph, def, { x, y: w.hf.height(x, z) + 0.05, z }, yaw), gone = (id: string) => bridge.pieces.filter((p) => p.def.id.startsWith(id) && !whole(p)).map((p) => p.def.id);
describe('the bridge carries tanks', () => {
  test.each(TANKS.flatMap((d) => [[d, 0, 0], [d, 0.8, 0.05], [d, -0.9, -0.03], [d, 0.4, 0.12], [d, -0.3, -0.14]] as [TankDef, number, number][]))('%o, %d m off the middle, turned %d', (def, x, off) => {
    for (const south of [true, false]) { const t = at(def, x, south ? 16 : -6, (south ? 0 : Math.PI) + off); t.throttle = 1; let i = 0; for (; i < 60 * 9; i++) { const p = t.body.translation(); if (south ? p.z < -4 : p.z > 14) break; /* a driver who keeps an eye on the road */ if (Math.abs(p.x) > 1.1) t.steer = clamp(-wrapAngle((south ? 0 : Math.PI) - t.yaw) * 2, -1, 1); else t.steer = 0; step(t); } const p = t.body.translation(); expect(south ? p.z < -4 : p.z > 14, `stopped at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`).toBe(true); expect(p.y).toBeGreaterThan(3); t.dispose(); } expect(gone('deck')).toEqual([]); expect(gone('rail')).toEqual([]);
  });
});
/** Points along the four tracks out of the river. */
const OUT: Record<string, [number, number][]> = { 'north west': [[-13, 4], [-12.6, -3], [-11, -7.5], [-5, -12]], 'south west': [[-13, 5], [-13.2, 12], [-13.8, 17.5], [-13, 22]], 'north east': [[13.8, 4], [13.3, -3], [12.5, -9], [8, -15]], 'south east': [[14, 5], [14.8, 12], [14.4, 17], [11, 21.5]] };
test.each(Object.keys(OUT))('a tank on the ice under the bridge gets out to the %s', (n) => {
  for (const def of TANKS) for (const x of n.endsWith('west') ? [0, 5] : [0, -5]) { const path = OUT[n], t = at(def, x, 5, n.endsWith('west') ? Math.PI / 2 : -Math.PI / 2); let k = 0, i = 0, stall = 0, back = 0; for (; i < 60 * 40 && k < path.length; i++) { const p = t.body.translation(), [a, b] = path[k]; if (Math.hypot(a - p.x, b - p.z) < 1.8) { k++; continue; } const e = wrapAngle(yawOf(a - p.x, b - p.z) - t.yaw); stall = Math.abs(t.speed) < 0.3 && i > 60 ? stall + 1 : 0; if (stall > 70 && back <= 0) back = 110; back--; t.steer = clamp(-e * 2.4, -1, 1); t.throttle = back > 0 ? -1 : Math.abs(e) > 0.35 ? 0 : p.y < 1 ? 0.5 : 0.8; step(t); } const p = t.body.translation(); expect(k, `${def.name} from ${x} stopped at ${p.x.toFixed(1)}, ${p.z.toFixed(1)}`).toBe(path.length); t.dispose(); }
}, 40000);
test('a tank on its side or roof rolls back onto its tracks when it is driven', () => { for (const def of TANKS) for (const a of [1.6, -1.6, 3.1]) { const t = at(def, -30, -44, 0.4); t.body.setTranslation({ x: -30, y: w.hf.height(-30, -44) + 1.3, z: -44 }, true); t.body.setRotation({ x: 0, y: 0, z: Math.sin(a / 2), w: Math.cos(a / 2) }, true); for (let i = 0; i < 90; i++) step(t); t.throttle = 1; for (let i = 0; i < 60 * 8 && lean(t) < 0.9; i++) step(t); expect(lean(t), `${def.name} rolled ${a}`).toBeGreaterThan(0.9); t.dispose(); } });
test.each([[3.2, 1.2, 0], [3.2, 1.2, 2], [2.6, 1, 0], [2.6, 1, 2], [1.7, 1, 0]] as [number, number, SurfaceId][])('a tank that stops in a shell hole of %d m gets out again (depth %d, surface %d)', async (R, deep, s) => {
  const ph = await world((x, z) => { const k = Math.hypot(x, z) / R; return -deep * smoothstep(1.02, 0.1, k) + deep * 0.28 * smoothstep(1.65, 1.1, k) * smoothstep(0.75, 1.05, k); }, s, 64), far = (t: Tank) => { const p = t.body.translation(); return Math.hypot(p.x, p.z); };
  for (const def of TANKS) for (const yaw of [0, 0.4, 0.8]) for (const side of [0, 1.3]) for (const on of [1, -1]) { const t = new Tank(ph, def, { x: Math.sin(yaw) * 9 + side, y: 0, z: Math.cos(yaw) * 9 }, yaw); t.throttle = 1; let i = 0; for (; i < 600 && far(t) > 1.1 + side * 0.5; i++) ph.fixed(DT); t.throttle = 0; t.brake = true; for (let k = 0; k < 90; k++) ph.fixed(DT); t.brake = false; t.throttle = on; for (i = 0; i < 600 && far(t) < 7; i++) ph.fixed(DT); expect(far(t), `${def.name} turned ${yaw}, ${side} m to the side, ${on > 0 ? 'forward' : 'back'}`).toBeGreaterThan(6.9); t.dispose(); }
});
test('the chopping block in the woodshed breaks under a tank', () => {
  const p = w.placed.find((q) => q.n === 'woodshed')!, b = p.s.pieces.find((q) => q.def.id === 'block')!, yaw = p.yaw, t = at(T26, b.at.x + Math.sin(yaw) * 7, b.at.z + Math.cos(yaw) * 7, yaw); t.throttle = 1; for (let i = 0; i < 60 * 5 && whole(b); i++) step(t); const q = t.body.translation(); expect(whole(b), `tank at ${q.x.toFixed(1)}, ${q.z.toFixed(1)}, block at ${b.at.x.toFixed(1)}, ${b.at.z.toFixed(1)}`).toBe(false); t.dispose();
});
