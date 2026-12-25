import { mapWorld } from './mapworld';
import { NavGrid } from '../src/nav/NavGrid';
import { closeHouses } from '../src/nav/closed';
import { CoverMap } from '../src/nav/Cover';
import { Perception } from '../src/ai/Perception';
import { Leaves } from '../src/ai/Leaves';
import { Ballistics } from '../src/physics/Ballistics';
import { Explosions, Throwables } from '../src/physics/Explosions';
import { VEHICLES, Vehicle } from '../src/vehicles/Vehicle';
import { War, type Plan } from '../src/battle/War';
import type { Hull } from '../src/battle/Bot';
import { FLAGS, honkajarvi } from '../src/maps/honkajarvi';
import * as R from '../src/maps/ruiskoski';
import { ruiska } from '../src/testrange/ruiska';
import { greenWorld } from './greenmap';
import { cityWorld } from './townworld';
import { city } from '../src/testrange/viipuri';
import { setEra } from '../src/weapons/defs';
import type { Heightfield } from '../src/physics/Heightfield';
import { Hitboxes } from '../src/physics/Hitboxes';
export const CAMPS = { fi: { x: -6, z: -172 }, su: { x: 14, z: 182 } };
/** The real map and a real battle on it, without pictures and sounds. */
export async function warWorld(size = 12, seed = 11, tanks = true, extra: Partial<Plan> = {}, map: 'honkajarvi' | 'ruiskoski' | 'viipuri' = 'honkajarvi') {
  const town = map === 'viipuri', green = map !== 'honkajarvi'; if (town) { setEra(1944, true); tanks = false; } const { ph, hf, d, m } = await (town ? cityWorld().then((w) => ({ ...w, m: { trees: w.trees, things: { stones: [] as { n: string; x: number; z: number; s: number }[] } } })) : green ? greenWorld() : mapWorld()), boxes = (d as unknown as { boxes: Hitboxes }).boxes, nav = new NavGrid(hf as Heightfield, 0.75); closeHouses(nav, d.structures); nav.build(ph, 40); const cover = new CoverMap(ph, nav); cover.build(); const sense = new Perception(ph), leaves = (sense.leaves = new Leaves([...m.trees.map((t) => ({ n: t.kind as string, x: t.x, y: t.y, z: t.z, s: t.scale })), ...m.things.stones.map((s) => ({ n: s.n, x: s.x, y: hf.height(s.x, s.z), z: s.z, s: s.s }))], green)), shots = new Ballistics(ph, boxes), blasts = new Explosions(ph, boxes), throws = new Throwables(ph, blasts), hulls: Hull[] = [];
  if (tanks) for (const [k, x, z, yaw] of green ? ruiska.tanks : ([['t26', 22, 175.5, -0.55], ['vickers', -10.2, -167.2, -2.6]] as const)) hulls.push({ v: new Vehicle(ph, VEHICLES[k], { x, y: hf.height(x, z), z, yaw }, hulls.length + 1), crew: null, you: false, by: 0, arm: '', idle: 0 }); ph.refresh();
  const r = honkajarvi().roads, plan: Plan = town ? { size, flags: city.war!.flags, camps: city.camps!, roads: city.war!.roads(), rules: city.war!.rules, seed, ...extra } : green ? { size, flags: R.FLAGS, camps: ruiska.camps!, roads: ruiska.war!.roads(), rules: ruiska.war!.rules, seed, ...extra } : { size, flags: FLAGS, camps: CAMPS, roads: [[...r.south, ...r.north], r.east, r.west, r.mill, r.farm, r.church, r.line, r.iceW, r.iceE], seed, ...extra }, war = new War({ ph, nav, cover, sense, boxes, shots, throws, hulls, broken: d }, plan);
  shots.events.on('body', (e) => { const l = Math.hypot(e.bullet.v.x, e.bullet.v.y, e.bullet.v.z) || 1; war.hurt(e.target, e.damage, { by: e.bullet.shooter, arm: e.bullet.arm, head: e.part.name === 'head', at: e.point, push: { x: e.bullet.v.x / l, y: 0, z: e.bullet.v.z / l }, from: e.bullet.from }); });
  shots.events.on('near', (e) => { const f = war.who(e.target.id), s = war.who(e.bullet.shooter); if (f && !f.you && f.team !== s?.team) (f as typeof war.bots[number]).brain!.startle(e.bullet.from, 0.35); });
  shots.events.on('impact', (e) => { const h = hulls.find((q) => q.v.tank === e.hit.info?.owner), b = e.bullet, l = Math.hypot(b.v.x, b.v.y, b.v.z) || 1; if (h) { h.by = b.ammo.armorPen ? b.shooter : h.by; h.arm = b.arm; h.v.strike({ point: e.hit.point, normal: e.hit.normal, tag: e.hit.info?.tag }, { x: b.v.x / l, y: b.v.y / l, z: b.v.z / l }, b.ammo, e.speed); } else d.bullet(e.hit.info?.owner as never, e.hit.collider.parent(), e.energy, { x: b.v.x / l, y: b.v.y / l, z: b.v.z / l }, e.hit.point, e.hit.collider); if (b.ammo.burst && b.alive) { b.alive = false; blasts.explode({ at: e.hit.point, ...b.ammo.burst, owner: b.shooter, arm: b.arm, kind: 'shell' }); } });
  blasts.events.on('blast', (b) => { d.blast(b); nav.addDanger(b.at, 10, 4); sense.sound({ at: b.at, radius: 200, team: -1, source: -1 }); for (const h of hulls) { const was = h.v.hp; h.v.blast(b); if (h.v.hp < was) { h.by = b.owner; h.arm = b.arm ?? ''; } } }); blasts.events.on('hurt', (e) => war.hurt(e.target, e.damage, { by: e.blast.owner, arm: e.blast.arm ?? e.blast.kind ?? 'Explosion', at: null, push: { x: 0, y: 1, z: 0 }, from: e.blast.at })); d.events.on('changed', (r) => nav.patch(r)); nav.onPatched = (r) => { cover.patch(r); for (const b of war.bots) if (!b.down) b.a.reroute(r); };
  const step = () => { for (const h of hulls) { const c = war.crews.get(h); for (const e of h.v.step(1 / 60, c ? c.orders(1 / 60) : null)) { if (e.type === 'shot' && h.crew) { const t = h.v.tank; h.crew.loud = 1; shots.fire({ from: e.mg ? t.mgAt().from : t.muzzle(), dir: e.mg ? t.mgAt().dir : t.gunDir(), ammo: e.ammo, owner: h.crew.hit.id, body: t.body, spread: e.mg ? 0.0024 : 0.0008, arm: h.v.def.name }); if (!e.mg) t.recoil(h.v.def.kick); } else if (e.type === 'dead') war.wrecked(h, e.blown); } if (h.v.dead && h.v.deadFor > 75) h.v.reset(); } war.step(1 / 60); nav.fixed(1 / 60); cover.fixed(); sense.fixed(1 / 60); ph.fixed(1 / 60); shots.fixed(1 / 60); throws.fixed(1 / 60); d.fixed(1 / 60); };
  return { war, step, ph, nav, cover, sense, shots, blasts, throws, hulls, hf, d, m, leaves };
}
