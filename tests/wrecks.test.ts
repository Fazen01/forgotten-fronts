import { expect, test } from 'vitest';
import { models } from './models';
import { Destruction } from '../src/physics/Destruction';
import { Explosions, THROWABLE } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Layer } from '../src/physics/Physics';
import { honkajarvi } from '../src/maps/honkajarvi';
import { DT, world } from './world';
const WRECKS = ['truck_burnt', 'truck_shot', 'truck_tipped', 'truck_repair', 'truck_snowed'];
async function put(name: string) { const ph = await world(), boxes = new Hitboxes(), d = new Destruction(ph, boxes), s = d.add(models.get(name)!.def, { x: 0, y: 0, z: 0 }), ex = new Explosions(ph, boxes); ex.events.on('blast', (b) => d.blast(b)); ph.refresh(); return { ph, s, ex, run: (t: number) => { for (let i = 0; i < t * 60; i++) { ph.fixed(DT); d.fixed(DT); } } }; }
test('no whole truck stands on Honkajärvi: what looks whole can be driven, and here that is only the tanks', () => {
  const t = honkajarvi().things.items.filter((i) => i.n.startsWith('truck')); expect(t.length).toBe(7); for (const i of t) expect(WRECKS).toContain(i.n); expect(new Set(t.map((i) => i.n)).size).toBe(5); expect(models.has('truck'), 'the whole truck is kept for later maps').toBe(true);
});
test.each(WRECKS)('%s: a crouching soldier is covered behind it from both sides', async (name) => {
  const { ph } = await put(name); let hit = 0, n = 0; for (const sx of [-1, 1]) for (let z = name === 'truck_burnt' ? 0.1 : -1.6; z <= 2; z += 0.3) for (const y of [0.8, 0.95]) { n++; if (ph.cast({ x: sx * 5, y, z }, { x: -sx, y: 0, z: 0 }, 6, Layer.World)) hit++; } expect(hit / n).toBeGreaterThan(0.9);
});
test('the wreckage is there at once, also on a map with hundreds of other things', async () => {
  const ph = await world(), boxes = new Hitboxes(), d = new Destruction(ph, boxes), all = Array.from({ length: 800 }, (_, i) => d.add(models.get(i === 700 ? 'truck' : 'cans')!.def, { x: (i % 30) * 12, y: 0, z: Math.floor(i / 30) * 12 })), t = all[700], w = t.pieces.find((p) => p.def.id === 'wreck')!; ph.refresh(); d.blast({ at: { x: t.pieces[0].at.x, y: 0.7, z: t.pieces[0].at.z }, radius: 8, damage: 900, owner: 1, breach: THROWABLE.satchel.breach }); let k = 0; while (w.state === 'hidden' && k < 900) { ph.fixed(DT); d.fixed(DT); k++; } expect(k / 60).toBeLessThan(0.5);
});
test('the bed of the burnt truck is burnt away, so bullets go over it as it looks', async () => { const { ph } = await put('truck_burnt'); expect(ph.cast({ x: 5, y: 1.1, z: -1.4 }, { x: -1, y: 0, z: 0 }, 10, Layer.World)).toBeNull(); expect(ph.cast({ x: 5, y: 0.6, z: -1.4 }, { x: -1, y: 0, z: 0 }, 10, Layer.World)).not.toBeNull(); });
test.each(WRECKS)('%s: a satchel charge leaves only the burnt frame', async (name) => {
  const r = await put(name), of = (id: string) => r.s.pieces.find((p) => p.def.id === id)!; expect(of('wreck').state).toBe('hidden'); r.ex.explode({ at: { x: 1.6, y: 0.6, z: 0.4 }, radius: 8, damage: 900, owner: 1, breach: THROWABLE.satchel.breach, kind: 'satchel' }); r.run(6); expect(['ok', 'hurt']).not.toContain(of('body').state); expect(of('wreck').state).not.toBe('hidden');
});
