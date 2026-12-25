import { afterAll, beforeAll, expect, test } from 'vitest';
import { world, DT } from './world';
import { greenModels } from './models';
import { NavGrid } from '../src/nav/NavGrid';
import { CoverMap } from '../src/nav/Cover';
import { Perception, type Contact } from '../src/ai/Perception';
import { Ballistics } from '../src/physics/Ballistics';
import { Destruction, type Piece } from '../src/physics/Destruction';
import { Explosions, Throwables } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { War } from '../src/battle/War';
import type { Bot } from '../src/battle/Bot';
import { NATIONS, setEra, THROWS, WEAPONS } from '../src/weapons/defs';
import { only } from './minds';
/** In the town there is no man against tanks; the submachine gunner carries charges for the walls. */
beforeAll(() => setEra(1944, true)); afterAll(() => setEra(1940));
test('the town has no tank hunter, and there the submachine gunner has two charges', () => {
  for (const n of ['fi', 'su'] as const) { const c = NATIONS[n].classes; expect(c.map((k) => k.id)).toEqual(['rifle', 'smg', 'mg', 'sniper']); const e = c[1]; expect(e.guns.length).toBe(2); expect(THROWS[e.throws[0][0]].def.kind).not.toBe('satchel'); expect(WEAPONS[e.guns[0]].kind).toBe('smg'); expect(e.throws.some(([id, k]) => THROWS[id].def.kind === 'satchel' && k === 2)).toBe(true); for (const k of c) for (const [id] of k.throws) expect(THROWS[id].def.kind).not.toBe('mine'); for (const k of c) for (const g of k.guns) expect(WEAPONS[g].kind).not.toBe('tube'); }
  setEra(1944); expect(NATIONS.fi.classes[4].id).toBe('at'); expect(NATIONS.fi.classes[1].throws.some(([id]) => THROWS[id].def.kind === 'satchel')).toBe(false); setEra(1940); expect(NATIONS.su.classes[4].id).toBe('at'); setEra(1944, true);
});
/** The baker's house on a flat field, two sides around it. */
async function town(seed: number) {
  const ph = await world(() => 0, 6, 384), hf = ph.terrain!, boxes = new Hitboxes(), broken = new Destruction(ph, boxes), s = broken.add(greenModels.get('kahvila')!.def, { x: 0, y: 0, z: 0 }), nav = new NavGrid(hf, 0.75); ph.refresh(); nav.build(ph, 8); const cover = new CoverMap(ph, nav); cover.build(); const sense = new Perception(ph), shots = new Ballistics(ph, boxes), blasts = new Explosions(ph, boxes), throws = new Throwables(ph, blasts);
  const war = new War({ ph, nav, cover, sense, boxes, shots, throws, hulls: [], broken }, { size: 6, flags: [{ id: 'a', name: 'North', x: 0, z: -40, r: 14 }] as never, camps: { su: { x: 0, z: 100 }, fi: { x: 0, z: -100 } }, roads: [], seed }); const lobs: string[] = []; war.events.on('lob', ({ id }) => lobs.push(id)); blasts.events.on('blast', (b) => broken.blast(b)); blasts.events.on('hurt', (e) => war.hurt(e.target, e.damage, { by: e.blast.owner, arm: 'x', at: null, push: { x: 0, y: 1, z: 0 }, from: e.blast.at }));
  const step = () => { war.step(DT); nav.fixed(DT); sense.fixed(DT); ph.fixed(DT); throws.fixed(DT); broken.fixed(DT); }; return { ph, s, war, lobs, step };
}
test.each([['fi', 0], ['su', 1]] as const)('%s: a submachine gunner with charges blows a hole in the wall of a house where somebody hides, and gets away from it', async (_n, team) => {
  let holes = 0, alive = 0; for (const seed of [2, 5, 8]) { const { s, war, lobs, step } = await town(seed), man = war.bots.find((b) => b.team === team && b.opens)!, foe = war.bots.find((b) => b.team !== team)!; expect(man).toBeTruthy(); only(war, [man, foe]);
    const at = (b: Bot, x: number, y: number, z: number) => { b.down = 0; b.hp = 100; b.a.out(); b.a.halt(); b.a.body.teleport({ x, y, z }); }; foe.brain!.think = () => {}; foe.brain!.act = () => {}; at(foe, 1.7, 0.42, -1.4); at(man, -0.4, 0.05, -11.2); step();
    const c = { id: foe.id, last: { ...foe.pos }, vel: { x: 0, y: 0, z: 0 }, visible: false, age: 2, awareness: 1 } as unknown as Contact, brain = man.brain as unknown as { breach(now: number, c: Contact): boolean; nextThrow: number }; brain.nextThrow = 0; war.time = Math.max(war.time, 1); const wall = () => s.pieces.filter((p: Piece) => p.def.kind === 'wall' && p.box.max.z < -3.6 && p.box.min.y < 2 && (p.state === 'gone' || p.state === 'falling')).length; expect(wall()).toBe(0);
    expect(brain.breach(war.time, { ...c, visible: true } as Contact)).toBe(false); expect(brain.breach(war.time, c), `seed ${seed}`).toBe(true); const left = man.throws.find((t) => THROWS[t.id].def.kind === 'satchel')!.n; for (let i = 0; i < 9 * 60; i++) step(); expect(lobs.length).toBe(1); expect(man.throws.find((t) => THROWS[t.id].def.kind === 'satchel')!.n).toBe(left - 1); if (wall() > 0) holes++; if (!man.down) alive++; }
  expect(holes).toBeGreaterThanOrEqual(2); expect(alive).toBeGreaterThanOrEqual(2);
}, 60000);
