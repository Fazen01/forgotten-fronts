import { beforeEach, expect, test } from 'vitest';
import { warWorld } from './warworld';
import { Near } from './twocores';
import { Second } from '../src/second/Second';
import { setEra } from '../src/weapons/defs';
/** Whole battles with the ways and the sight of the bots on the other core, on four quite different maps: a village in the snow, a town, a river in summer, a gorge. Flags change hands, men fall on both sides, nobody hangs somewhere, waits for a way or falls through the world, and the other core keeps up to the end. */
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
beforeEach(() => setEra(1940));
for (const [map, wits, mins] of [['honkajarvi', 'real', 4], ['viipuri', 'classic', 3.5], ['ruiskoski', 'classic', 4], ['provence', 'real', 3.5]] as const) test(`a battle on two cores: ${map}`, async () => {
  const w = await warWorld(14, Number(env.SEED ?? 6), true, { wits: [wits, wits] }, map), { war, step, hf, nav } = w, port = new Near(1 + (map === 'provence' ? 2 : 0)) /* here the answers come later still */; while (war.lore?.learn(50));
  const s = new Second(port, { ph: w.ph, nav, sense: w.sense, lore: () => war.lore, hulls: w.hulls, broken: w.d, sea: w.fog, storm: w.gale }), fell = [0, 0], lost = new Map<number, number>(), wait = new Map<number, number>(), stuck: string[] = [], waits: string[] = []; let took = 0, i = 0; await port.idle(); expect(s.works).toBe(true);
  war.events.on('died', (e) => fell[e.who.team]++); war.battle.events.on('taken', () => took++); const most = Number(env.MIN ?? mins) * 3600; for (; i < most || (i < 7 * 3600 && (took < 1 || !fell[0] || !fell[1])); i++) {
    step(); port.turn(); if (map === 'ruiskoski' && i === 4800) war.useWits('real'); /* somebody switches to the other kind of soldiers in the middle of it */ if (i % 30) continue;
    for (const b of war.bots) { if (b.down) { lost.delete(b.id); wait.delete(b.id); continue; } if (b.pos.y < hf.height(b.pos.x, b.pos.z) - 1.5) expect.fail(`${b.name} fell through the ground at ${b.pos.x}, ${b.pos.z}`); lost.set(b.id, b.a.lost > 10 ? (lost.get(b.id) ?? 0) + 1 : 0); if (lost.get(b.id) === 60) stuck.push(`${b.name} at ${b.pos.x.toFixed(1)}, ${b.pos.y.toFixed(1)}, ${b.pos.z.toFixed(1)}`); wait.set(b.id, b.a.waiting ? (wait.get(b.id) ?? 0) + 1 : 0); if (wait.get(b.id) === 6) waits.push(`${b.name} at ${i}`); }
  }
  /* after all that the other core still has the same map, stone for stone and danger for danger */ for (let k = 0; k < 3; k++) { w.sense.fixed(1 / 60); await port.idle(); } const { grid, fears } = port.twin as unknown as { grid: typeof nav; fears: { maps: Float32Array[] } | null }, off = (a: ArrayLike<number>, b: ArrayLike<number>) => { let n = 0; for (let k = 0; k < b.length; k++) if (Math.abs(a[k] - b[k]) > 1e-3) n++; return n; }; for (const k of ['cost', 'floor', 'clear', 'links', 'shift', 'danger'] as const) expect(off(grid[k], nav[k]), k).toBe(0); if (war.lore) for (const k of [0, 1]) expect(off(fears!.maps[k], war.lore.fears.maps[k]), `fears ${k}`).toBe(0);
  console.log(JSON.stringify({ map, min: +(i / 3600).toFixed(1), tickets: war.battle.tickets.map(Math.round), fell, took, stuck, waits, ...s.tally, late: undefined, there: Math.round(port.spent), mb: +(port.bytes / 1e6).toFixed(0) }));
  expect(s.why).toBe(''); expect(s.works).toBe(true); expect(s.tally.late).toBe(0); expect(s.tally.ways).toBeGreaterThan(150); expect(s.tally.looks).toBeGreaterThan(20000); expect(s.tally.waited / s.tally.ways).toBeLessThan(6); expect(stuck).toEqual([]); expect(waits).toEqual([]); expect(took).toBeGreaterThan(0); expect(fell[0]).toBeGreaterThan(0); expect(fell[1]).toBeGreaterThan(0); if (map === 'ruiskoski') expect(war.lore!.fears.echo).toBe(s);
}, 400_000);
