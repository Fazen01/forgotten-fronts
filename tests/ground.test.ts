import { beforeAll, describe, expect, test } from 'vitest';
import { warWorld } from './warworld';
import { away } from './minds';
import { Lore } from '../src/battle/Lore';
import type { V3 } from '../src/core/math';
/** What the realistic soldiers know about the ground, checked against the real thing. */
describe('the lie of the land', () => {
  let w: Awaited<ReturnType<typeof warWorld>>, lore: Lore, spots: V3[];
  beforeAll(async () => {
    w = await warWorld(4, 3, false, { wits: ['real', 'real'] }, 'kholm'); lore = w.war.lore!; while (lore.learn(100)); spots = []; for (let x = -130; x < 131; x += 13) for (let z = -90; z < 91; z += 9) { const k = w.nav.nearest({ x, y: w.hf.height(x, z), z }, 2, 1); if (k >= 0) { const p = w.nav.point(k); if (!lore.ground.under(p)) spots.push(p); } }
  }, 90000);
  const eye = (p: V3, h: number) => ({ x: p.x, y: p.y + h, z: p.z });
  test('it is learned in a moment', () => { expect(lore.learning).toBe(false); expect(lore.ground.made).toBe(lore.ground.n ** 2); expect(spots.length).toBeGreaterThan(150); });
  test('what somebody sees from a place is right most of the time', () => {
    let right = 0, n = 0; for (let i = 0; i < spots.length; i += 7) { const v = lore.ground.view(spots[i], undefined, undefined, true); for (let j = 3; j < spots.length; j += 5) { const d = away(spots[i], spots[j]); if (d < 6 || d > 60) continue; n++; if (lore.ground.seen(v, lore.ground.index(spots[j].x, spots[j].z)) > 0 === w.sense.open(eye(spots[i], 1.6), eye(spots[j], 1.25))) right++; } } expect(n).toBeGreaterThan(300); expect(right / n).toBeGreaterThan(0.83);
  });
  test('open ground counts as open, and a place between walls does not', () => {
    const seen = (p: V3) => { let n = 0; for (let k = 0; k < 16; k++) { const a = (k / 16) * 6.283, q = { x: p.x + Math.cos(a) * 30, y: p.y + 1, z: p.z + Math.sin(a) * 30 }; if (w.sense.open(eye(p, 1.25), q)) n++; } return n / 16; }, by = [...spots].sort((a, b) => lore.ground.open[lore.ground.index(a.x, a.z)] - lore.ground.open[lore.ground.index(b.x, b.z)]), mean = (l: V3[]) => l.reduce((s, p) => s + seen(p), 0) / l.length, t = Math.floor(by.length / 4); expect(mean(by.slice(-t))).toBeGreaterThan(mean(by.slice(0, t)) * 1.6);
  });
  test('ways of the realistic soldiers lead through less open ground, and not all of them through the same', async () => {
    const { war, nav } = w, g = lore.ground, a = war.plan.camps.de ?? Object.values(war.plan.camps)[0]!, o = war.battle.points[2], b = war.bots.filter((q) => q.team === 0), from = nav.point(nav.nearest({ x: a.x, y: w.hf.height(a.x, a.z), z: a.z }, 8, 1)), to = nav.point(nav.nearest({ x: o.x, y: w.hf.height(o.x, o.z), z: o.z }, 8, 1));
    const ask = (lay?: ReturnType<Lore['lay']>) => new Promise<V3[]>((r) => { nav.request(from, to, (p) => r(p ?? []), { danger: 0.5, surface: 0.6, lay }); for (let i = 0; i < 400; i++) nav.fixed(1 / 60); }), open = (p: V3[]) => { let s = 0, l = 0; for (let i = 1; i < p.length; i++) { const d = away(p[i], p[i - 1]), n = Math.ceil(d); for (let k = 0; k < n; k++) { s += g.open[g.index(p[i - 1].x + ((p[i].x - p[i - 1].x) * k) / n, p[i - 1].z + ((p[i].z - p[i - 1].z) * k) / n)] * (d / n); l += d / n; } } return { mean: s / l / 255, l }; };
    const plain = open(await ask()), ways: V3[][] = []; for (const q of b.slice(0, 4)) { const p = await ask(lore.lay(q, { shy: 1.7, dread: 2.6, own: 0.9 }, [])); expect(p.length).toBeGreaterThan(2); ways.push(p); lore.walked(0, p); } const real = ways.map(open); for (const r of real) { expect(r.mean).toBeLessThan(plain.mean); expect(r.l).toBeLessThan(plain.l * 2); } const far = (p: V3[], q: V3[]) => p.filter((x) => q.every((y) => away(x, y) > 6)).length / p.length; expect(Math.max(far(ways[1], ways[0]), far(ways[2], ways[0]), far(ways[3], ways[0]))).toBeGreaterThan(0.2); lore.forget();
  });
  test('where people have just fallen nobody likes to walk, and after a while it is forgotten', () => {
    const p = spots[40], q = lore.ground.index(p.x, p.z), cost = () => { const l = lore.lay(w.war.bots[0], { shy: 1, dread: 2, own: 0 }, []); l.begin(); return l.cost(w.nav.index(p.x, p.z) % w.nav.n, Math.floor(w.nav.index(p.x, p.z) / w.nav.n), p.y); }, before = cost(), b = w.war.bots[0]; for (let k = 0; k < 3; k++) { b.a.body.teleport(p); w.war.events.emit('died', { who: b, by: null, blow: { by: 0, arm: 'test', at: null, push: { x: 0, y: 0, z: 0 } } as never }); } expect(cost()).toBeGreaterThan(before + 4); expect(q).toBeGreaterThan(0); for (let i = 0; i < 60 * 180; i++) lore.step(1 / 60); expect(cost()).toBeLessThan(before + 1.2); lore.forget();
  });
  test('when a wall is gone the ground is looked at again', () => { const g = lore.ground, m = g.made, p = spots[30]; g.patch({ x0: p.x - 2, x1: p.x + 2, z0: p.z - 2, z1: p.z + 2 }); for (let i = 0; i < 60; i++) g.fixed(); expect(g.made).toBeGreaterThan(m); });
  test('numbering the map anew in small bits gives the same as in one go, also when something breaks in between', () => {
    const b = lore.blocks, p = spots[30], r = { x0: p.x - 2, x1: p.x + 2, y0: p.y - 1, y1: p.y + 3, z0: p.z - 2, z1: p.z + 2 } as Parameters<typeof b.patch>[0], all = () => spots.map((q) => b.cut(w.nav.nearest(q, 2)) ? 1 : 0).join(''); b.patch(r); expect(b.dirty).toBe(true); expect(b.relabel()).toBe(true); const before = all(), z = b.zones;
    b.patch(r); for (let i = 0; i < 5; i++) expect(b.relabel(40)).toBe(false); expect(all()).toBe(before); b.patch(r); let n = 1; while (!b.relabel(40)) n++; expect(n).toBeGreaterThan(20); expect(b.dirty).toBe(false); expect(b.zones).toBe(z); expect(all()).toBe(before);
  });
  test('nobody plans a way outside the border of the map', async () => {
    const v = await warWorld(4, 3, false, { wits: ['real', 'real'] }, 'greatwall'), { war, nav, hf } = v, l = war.lore!; while (l.learn(100)); const g = l.ground; let out = 0; for (let i = 0; i < g.n * g.n; i++) out += g.beyond[i]; expect(out).toBeGreaterThan(1000); expect(out).toBeLessThan(g.n * g.n * 0.8); for (const p of war.battle.points) expect(g.beyond[g.index(p.x, p.z)]).toBe(0);
    let ways = 0; for (const b of war.bots) for (const o of war.battle.points) { const at = (x: number, z: number, y = hf.height(x, z)) => nav.point(nav.nearest({ x, y, z }, 6)), r = nav.find(at(b.pos.x, b.pos.z, b.pos.y), at(o.x, o.z, o.y ?? undefined), { danger: 0.5, surface: 0.6, lay: l.lay(b, { shy: 2, dread: 2, own: 0.9 }, []) }); if (!r) continue; ways++; for (const p of r) expect(g.beyond[g.index(p.x, p.z)]).toBe(0); } expect(ways).toBeGreaterThan(20);
  }, 90000);
  test('places nobody can walk to are known, and all the others can be reached without looking everywhere', async () => {
    const v = await warWorld(4, 3, false, { wits: ['real', 'real'] }, 'suzhou'), { war, nav, cover } = v, l = war.lore!; while (l.learn(100)); const home = war.bots[0].pos, lay = () => l.lay(war.bots[0], { shy: 2, dread: 2, own: 0.9 }, []); let cut = 0, ways = 0, wide = 0;
    for (let i = 0; i < cover.spots.length; i += 97) { const c = cover.spots[i].pos, k = nav.nearest(c, 2); if (k < 0) continue; if (l.cut(c)) { cut++; continue; } const r = nav.find(home, nav.point(k), { danger: 0.5, surface: 0.6, lay: lay() }); if (r) ways++; if (nav.expanded > 9000) wide++; } expect(cut).toBeGreaterThan(3); expect(ways).toBeGreaterThan(40); expect(wide).toBeLessThan(ways * 0.06);
  }, 90000);
  test('looking for places round a flag does not disturb a search that is under way', () => {
    const { war, nav, hf } = w, l = lore, o = war.battle.points[0], home = war.bots[0].pos, to = nav.point(nav.nearest({ x: o.x, y: o.y ?? hf.height(o.x, o.z), z: o.z }, 12)); nav.work(2000);
    const squares = (disturb: boolean) => { let way: V3[] | null = null, done = false; nav.request(home, to, (r) => { way = r; done = true; }, { danger: 0.5, surface: 0.6, lay: l.lay(war.bots[0], { shy: 2, dread: 2, own: 0.9 }, []) }); for (let i = 0; i < 4000 && !done; i++) { if (disturb && i === 2) l.blocks.around(nav.nearest(to, 2), 40); nav.work(0); } expect(way).not.toBeNull(); return nav.expanded; }, a = squares(false); expect(squares(true)).toBeLessThan(a * 1.3);
  });
});
