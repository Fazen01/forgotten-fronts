import { expect, test } from 'vitest';
import { AMMO, Ballistics } from '../src/physics/Ballistics';
import { Destruction } from '../src/physics/Destruction';
import { Hitboxes } from '../src/physics/Hitboxes';
import { GroundSkin } from '../src/physics/Skin';
import { FogSea } from '../src/battle/FogSea';
import { LEAN, Player } from '../src/player/Player';
import type { Input } from '../src/core/Input';
import { solids } from '../src/maps/rampart';
import { wall } from '../src/testrange/greatwall';
import { labels } from '../src/ui/menu';
import SHEETS from '../src/ui/sheets.json';
import { greenModels } from './models';
import { DT, world } from './world';
/** What one sees is what stops a bullet: past a corner when leaning, through the gaps of a fence, over a broken wall. */
const F = { x: 0, y: 0, z: -1 };
test('leaning out: the shot leaves from where you look, and your head can be hit there', async () => {
  const ph = await world(), hb = new Hitboxes(), b = new Ballistics(ph, hb); ph.addBox({ x: -2, y: 1.5, z: -1 }, { x: 2, y: 1.5, z: 0.15 }, { material: 'concrete' }); ph.refresh(); // its corner is at x = 0
  const held = new Set<string>(), input = { down: (a: string) => held.has(a), pressed: () => false, axis: (n: string, q: string) => (held.has(q) ? 1 : 0) - (held.has(n) ? 1 : 0) } as unknown as Input, p = new Player(ph, { x: -0.2, y: 0, z: 0 }), foe = hb.add({ team: 1, pos: { x: 0.12, y: 0, z: -12 }, bound: 1.4, parts: [], active: true }); Hitboxes.pose(foe, foe.pos, 0, 'stand'); let hits = 0, stone = 0; b.events.on('body', () => hits++); b.events.on('impact', () => stone++);
  const shoot = () => { for (let i = 0; i < 40; i++) { p.step(DT, input, false); ph.fixed(DT); } hits = stone = 0; const e = p.eye(); expect(p.yaw).toBe(0); b.fire({ from: e, dir: { x: 0.12 - e.x, y: 1.2 - e.y, z: -12 - e.z }, ammo: AMMO.mosin, owner: -1 }); for (let i = 0; i < 20; i++) b.fixed(DT); return e; };
  const still = shoot(); expect([hits, stone]).toEqual([0, 1]); held.add('leanRight'); const out = shoot(); expect(out.x - still.x).toBeGreaterThan(LEAN * 0.9); expect(hits).toBe(1);
  const me = hb.add({ team: 0, pos: { x: 0, y: 0, z: 0 }, bound: 1.4, parts: [], active: true }), head = (l: number) => { Hitboxes.pose(me, me.pos, 0, 'stand', l * LEAN); return me.parts.find((q) => q.name === 'head')!.b.x; }; expect(head(1) - head(0)).toBeCloseTo(LEAN, 2); expect(head(0) - head(-1)).toBeCloseTo(LEAN, 2);
});
test('bullets and looks go through the gaps of a fence, but not through its boards or a house wall', async () => {
  const ph = await world(), hb = new Hitboxes(), d = new Destruction(ph, hb), b = new Ballistics(ph, hb); let struck = 0; b.events.on('impact', (e) => { if (e.hit.info?.tag !== 'terrain') struck++; });
  const share = (n: string, x: number) => { d.add(greenModels.get(n)!.def, { x, y: 0, z: 0 }, 0); ph.refresh(); const s = d.structures[d.structures.length - 1].pieces[0].box; let through = 0, seen = 0, all = 0; for (let y = 0.25; y < Math.min(1.5, s.max.y); y += 0.13) for (let u = 0.1; u < 0.9; u += 0.037) { const at = { x: x + s.min.x + (s.max.x - s.min.x) * u, y, z: 4 }; all++; struck = 0; b.fire({ from: at, dir: F, ammo: AMMO.smg9, owner: 0 }); b.fixed(DT); b.fixed(DT); if (!struck) through++; if (ph.view(at, { ...at, z: -4 })) seen++; for (const q of b.bullets) q.alive = false; } return [through / all, seen / all]; };
  for (const [k, n] of ['fence', 'stacheldraht', 'picket'].entries()) { const [shot, look] = share(n, k * 12 - 30); console.log(n, shot.toFixed(2), look.toFixed(2)); expect(shot, n).toBeGreaterThan(0.25); expect(shot, n + ' is still there').toBeLessThan(0.99); }
  const [shot, look] = share('qiang_a', 30); expect([shot, look]).toEqual([0, 0]);
});
test('a skin of loose triangles is found from every side and only where it is', () => {
  const s = new GroundSkin(2), g = [-1, 0, 0, 1, 0, 0, 1, 2, 0, -1, 2, 0]; s.add(g, [0, 1, 2, 0, 2, 3]); for (const [z, dz] of [[9, -1], [-9, 1]]) { expect(s.first({ x: 0.5, y: 1, z }, { x: 0, y: 0, z: dz }, 30)!.t).toBeCloseTo(9, 3); expect(s.first({ x: 0.5, y: 1, z }, { x: 0, y: 0, z: dz }, 8)).toBeNull(); expect(s.first({ x: 1.2, y: 1, z }, { x: 0, y: 0, z: dz }, 30)).toBeNull(); } const k = Math.SQRT1_2, hit = s.first({ x: -5, y: 1, z: 5 }, { x: k, y: 0, z: -k }, 30)!; expect(hit.t).toBeCloseTo(5 / k, 3); expect(hit.n.z).toBeCloseTo(1, 3);
});
test('both halves of the Great Wall have the same battlements', () => { const T = solids().filter((s) => s.tooth), side = (n: number) => T.filter((s) => Math.sign(s.p[2]) === n).length; expect(T.length).toBeGreaterThan(100); expect(side(1)).toBe(side(-1)); });
test('the morning mist is there at first, dissolves once and never comes back', () => {
  const f = new FogSea(wall.sea!), low = { x: 0, y: -2, z: 0 }, far = { x: 90, y: -2, z: 0 }; f.step(DT); expect(f.word).toBe('Morning mist'); const first = f.depth(low, far); expect(first).toBeGreaterThan(1.5); let last = first; const words = new Set<string>();
  for (let t = 0; t < 1500; t += 0.5) { f.step(0.5); words.add(f.word); const d = f.depth(low, far); if (f.time > f.def.stays) expect(d).toBeLessThanOrEqual(last * 1.12 + 1e-6); last = d; if (f.time > f.def.stays + f.def.turn) { expect(d).toBe(0); expect(f.word).toBe(''); } } expect([...words]).toEqual(['Morning mist', 'The mist is lifting', '']);
});
test('names on the little map do not cover each other', () => {
  for (const [id, s] of Object.entries(SHEETS as unknown as Record<string, { box: number[]; posts: [string, number, number, number][] }>)) { const [x0, z0, x1, z1] = s.box, M = s.posts.map(([n, x, z]): [string, number, number] => [n, ((x - x0) / (x1 - x0)) * 560, ((z - z0) / (z1 - z0)) * 376]), L = labels(M), B = M.map(([n, x, y], i) => { const w = n.length * 6.6, a = L[i].left ? x - 15 - w : x + 15; return [a, y - 7 + L[i].down, a + w, y + 7 + L[i].down]; }); for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) expect(B[i][0] < B[j][2] && B[j][0] < B[i][2] && B[i][1] < B[j][3] && B[j][1] < B[i][3], `${id}: ${M[i][0]} and ${M[j][0]}`).toBe(false); }
});
