// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { warWorld } from '../../tests/warworld';
import { AREAS, type Area, type AreaName } from '../../src/testrange/areas';
/** A battle without pictures, written down for war.py: SEED=1 MIN=8 SIZE=12 (SWAP=1: the sides change places) MAP=viipuri OUT=file npx vitest run --root . --dir tools/map tools/map/war.test.ts */
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** The same map with the two armies in each other's place: tells whether the ground or the weapons are unfair. */
const swap = (area: Area) => { const [a, b] = area.sides ?? ['fi', 'su'], c = area.camps!; return { camps: { [a]: c[b], [b]: c[a] }, flags: area.war!.flags.map((f) => ({ ...f, side: f.side === a ? b : f.side === b ? a : f.side })) }; };
test('battle', { timeout: 900000 }, async () => {
  const mins = +(env.MIN ?? 8), { war, step, hf } = await warWorld(+(env.SIZE ?? 12), +(env.SEED ?? 1), true, env.SWAP ? swap(AREAS[(env.MAP ?? 'viipuri') as AreaName]) : {}, (env.MAP ?? 'viipuri') as 'viipuri'), t0 = performance.now(), dead: number[][] = [], from: number[][] = [], track: number[][] = [], own: number[][] = [], tick: number[][] = [], stuck = new Map<string, number>(), taken: [number, string, string][] = [], high = [0, 0], arms: Record<string, number> = {}, kills = [0, 0]; let men = 0, inside = 0, near = 0;
  war.events.on('died', (e) => { const p = e.who.pos, q = { by: e.by, arm: e.blow.arm }; dead.push([+p.x.toFixed(1), +p.z.toFixed(1), e.who.team]); if (q.by?.pos) { from.push([+q.by.pos.x.toFixed(1), +q.by.pos.z.toFixed(1), q.by.team]); if (q.by.team !== e.who.team) kills[q.by.team]++; } arms[q.arm ?? '?'] = (arms[q.arm ?? '?'] ?? 0) + 1; }); war.battle.events.on('taken', (e) => taken.push([+(war.time / 60).toFixed(1), e.point.name, String(e.team)]));
  let i = 0; for (; i < mins * 3600 && !war.battle.over; i++) { step(); if (i % 60) continue; const s = i / 60; if (s % 10 === 0) { own.push(war.battle.points.map((p) => p.owner)); tick.push([...war.battle.tickets]); } for (const b of war.bots) if (!b.down) { men++; if (s % 2 === 0) track.push([+b.pos.x.toFixed(1), +b.pos.z.toFixed(1), b.team]); if (b.a.den) inside++; if (b.pos.y > hf.height(b.pos.x, b.pos.z) + 2) high[b.team]++; if (b.a.lost > 8) { near++; const k = `${Math.round(b.pos.x / 2) * 2}, ${Math.round(b.pos.z / 2) * 2} (${(b.pos.y - hf.height(b.pos.x, b.pos.z)).toFixed(0)} up)`; stuck.set(k, (stuck.get(k) ?? 0) + 1); } } }
  writeFileSync(env.OUT!, JSON.stringify({ seed: env.SEED, mins: i / 3600, ms: performance.now() - t0, names: war.battle.points.map((p) => p.name), dead, from, track, own, tick, taken, kills, arms, inside: inside / men, high, lost: near / men, stuck: [...stuck].sort((a, b) => b[1] - a[1]).slice(0, 25) }));
});
