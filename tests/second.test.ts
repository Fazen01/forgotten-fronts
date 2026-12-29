import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import { Near } from './twocores';
import { Second } from '../src/second/Second';
import type { V3 } from '../src/core/math';
import type { PathOpts, Way } from '../src/nav/NavGrid';
import type { Twin } from '../src/second/Twin';
import type { Perception, Sensed } from '../src/ai/Perception';
import type { Physics } from '../src/physics/Physics';
import type { NavGrid } from '../src/nav/NavGrid';
import type { Ground } from '../src/nav/Ground';
import type { Fears } from '../src/battle/Fears';
/** The other core has to answer the same questions in the same way. */
const inside = (t: Twin) => t as unknown as { ph: Physics; grid: NavGrid; sense: Perception; ground: Ground | null; fears: Fears | null };
type World = Awaited<ReturnType<typeof warWorld>>;
const both = async (w: World, late = 1) => { const p = new Near(late), s = new Second(p, { ph: w.ph, nav: w.nav, sense: w.sense, lore: () => w.war.lore, hulls: w.hulls, broken: w.d, sea: w.fog, storm: w.gale }); expect(s.why).toBe(''); await p.idle(); expect(s.why).toBe(''); expect(s.state).toBe('works'); return { p, s, t: inside(p.twin) }; };
const rnd = (s: number) => () => (s = (s * 16807) % 2147483647) / 2147483647;
/** Places where somebody can stand, all over the map. */
const places = (nav: NavGrid, n: number, r: () => number): V3[] => { const o: V3[] = []; for (let i = 0; i < 1e5 && o.length < n; i++) { const c = Math.floor(r() * nav.size); if (nav.cost[c] && nav.clear[c] > 2) o.push(nav.point(c)); } return o; };
const way = (nav: NavGrid, a: V3, b: V3, o: PathOpts) => { let r: Way[] | null | undefined; const { scout } = nav; nav.scout = null; nav.request(a, b, (p) => { r = p as Way[]; }, o); nav.scout = scout; for (let i = 0; i < 200 && r === undefined; i++) nav.work(50); return r; };
/** Eyes and bodies in all sorts of places. */
const seen = (w: World, t: Pick<ReturnType<typeof inside>, 'ph' | 'sense'>, n: number, seed: number) => { const r = rnd(seed), l = places(w.nav, 400, r); let same = 0, open = 0; for (let i = 0; i < n; i++) { const a = l[Math.floor(r() * l.length)], near = l.filter((q) => Math.hypot(q.x - a.x, q.z - a.z) < 90), b = near[Math.floor(r() * near.length)], u = (p: V3, id: number, team: number, h: number): Sensed => ({ id, team, pos: p, eye: { x: p.x, y: p.y + h, z: p.z }, vel: { x: 0, y: 0, z: 0 }, yaw: Math.atan2(-(b.x - a.x), -(b.z - a.z)), stance: 'stand', alive: true, loud: r() < 0.2 ? 1 : 0 }), A = u(a, 1, 0, 1.6), B = u(b, 2, 1, r() < 0.5 ? 1.6 : 0.5); if (a === b) { same++; continue; } const q = (s: Perception) => { const k = s.glance(A, B, false, false); return [k, s.got, s.got === 1 ? s.rate : 0].join(); }, x = q(w.sense), y = q(t.sense); if (x === y) same++; else if ((globalThis as any).DBG) (globalThis as any).DBG(A, B, x, y); if (w.sense.got) open++; } return { same, open }; };
for (const [map, wits] of [['ruiskoski', 'real'], ['greatwall', 'classic'], ['kholm', 'real']] as const) test(`${map}: the same ways and the same sight on both cores`, async () => {
  const w = await warWorld(8, 5, true, { wits: [wits, wits] }, map); while (w.war.lore?.learn(50)); const { t, s, p } = await both(w); for (let i = 0; i < 40; i++) { w.step(); p.turn(); } w.sense.fixed(1 / 60); await p.idle(); expect(s.why).toBe('');
  expect(t.ph.statics.length).toBe(w.ph.statics.filter((c) => (c.collisionGroups() >>> 16) & 11).length); expect(t.grid.size).toBe(w.nav.size);
  (globalThis as any).DBG = (A: any, B: any, x: string, y: string) => { const f = (ph: Physics, h: number) => { const a = A.eye, b = { x: B.pos.x, y: B.pos.y + h, z: B.pos.z }, l = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), k = ph.cast(a, { x: (b.x - a.x) / l, y: (b.y - a.y) / l, z: (b.z - a.z) / l }, l, 11), i = k?.info; return [ph.view(a, b), k?.dist, k?.collider.shape.type, i?.tag, (i?.skin as any)?.airy, (i?.skin as any)?.constructor.name, (i?.skin as any)?.piece?.def?.id ?? (i?.owner as any)?.def?.id, k?.collider.translation()].map((q) => JSON.stringify(q)).join(' '); }; console.log(x, '|', y, l1(A), l1(B), '\n', f(w.ph, (B.eye.y - B.pos.y) * 0.62), '\n', f(t.ph, (B.eye.y - B.pos.y) * 0.62), '\n', w.sense.leaves?.between(A.eye, B.eye), t.sense.leaves?.between(A.eye, B.eye)); }; const l1 = (u: any) => JSON.stringify(u.eye);
  const { same, open } = seen(w, t, 1500, 3); expect(same).toBe(1500); expect(open).toBeGreaterThan(100);
  const r = rnd(9), l = places(w.nav, 60, r); let found = 0; for (let i = 0; i < 24; i++) { const a = l[i * 2], b = l[i * 2 + 1], o: PathOpts = { danger: 0.5, surface: 0.6 }, x = way(w.nav, a, b, i % 3 ? o : { ...o, vehicle: i % 2 > 0 }), y = way(t.grid, a, b, i % 3 ? o : { ...o, vehicle: i % 2 > 0 }); expect(y).toEqual(x); if (x) found++; else if ((globalThis as any).DBG) console.log('no way', a, b); } expect(found).toBeGreaterThan(8);
  if (wits === 'real') { expect(s.works).toBe(true); expect([...t.fears!.maps[0]]).toEqual([...w.war.lore!.fears.maps[0]]); }
}, 180_000);
