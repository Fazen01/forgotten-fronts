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
import { guadal } from '../src/testrange/guadalcanal';
import { islandWorld } from './islandmap';
import { stormTown } from '../src/testrange/kholm';
import { stormWorld } from './stormmap';
import { gorge } from '../src/testrange/huertgen';
import { HEADS, gorgeWorld } from './gorgemap';
import { wall } from '../src/testrange/greatwall';
import { FogSea } from '../src/battle/FogSea';
import { Ghibli, conduct } from '../src/battle/Ghibli';
import { sunDirection } from '../src/render/Atmosphere';
import { wallWorld } from './wallworld';
import { sands } from '../src/testrange/wadi';
import { wadiWorld } from './wadiworld';
import { NEW, newWorld, type NewMap } from './newworld';
import { Mines } from '../src/physics/Mines';
import { THROWS } from '../src/weapons/defs';
import type { Area } from '../src/testrange/areas';
import { Snow } from '../src/physics/Snow';
import { Assault } from '../src/battle/Assault';
import { Barrage } from '../src/battle/Barrage';
import { Storm } from '../src/render/Storm';
import type { Heightfield } from '../src/physics/Heightfield';
import { Hitboxes } from '../src/physics/Hitboxes';
export const CAMPS = { fi: { x: -6, z: -172 }, su: { x: 14, z: 182 } };
/** The real map and a real battle on it, without pictures and sounds. */
export async function warWorld(size = 12, seed = 11, tanks = true, extra: Partial<Plan> = {}, map: 'honkajarvi' | 'ruiskoski' | 'viipuri' | 'guadalcanal' | 'kholm' | 'huertgen' | 'greatwall' | 'wadi' | NewMap = 'honkajarvi') {
  const own: Area | null = map in NEW ? NEW[map as NewMap].area : null; if (own) { setEra(own.year!, false, own.sides); if (!own.tanks.length) tanks = false; }
  const town = map === 'viipuri', storm = map === 'kholm', hollow = map === 'huertgen', pass = map === 'greatwall', sand = map === 'wadi', green = map !== 'honkajarvi' && !storm; if (hollow) { setEra(1944, false, gorge.sides); tanks = false; } if (pass) { setEra(1942, false, wall.sides); tanks = false; } if (sand) { setEra(1942, false, sands.sides); tanks = false; } if (storm) { setEra(1942, false, stormTown.sides); tanks = false; } const isle = map === 'guadalcanal'; if (town) { setEra(1944, true); tanks = false; } if (isle) { setEra(1942, false, guadal.sides); tanks = false; } const { ph, hf, d, m } = await (own ? newWorld(map as NewMap).then((w) => ({ ...w, m: { trees: w.wild, things: w.m } })) : town ? cityWorld().then((w) => ({ ...w, m: { trees: w.trees, things: { stones: [] as { n: string; x: number; z: number; s: number }[] } } })) : sand ? wadiWorld().then((w) => ({ ...w, m: { trees: w.wild, things: w.m.things } })) : pass ? wallWorld().then((w) => ({ ...w, m: { trees: w.wild, things: { stones: [] as { n: string; x: number; z: number; s: number }[] } } })) : hollow ? gorgeWorld().then((w) => ({ ...w, m: { trees: w.wild, things: { stones: [] as { n: string; x: number; z: number; s: number }[] } } })) : isle ? islandWorld().then((w) => ({ ...w, m: { trees: w.wild, things: { stones: [] as { n: string; x: number; z: number; s: number }[] } } })) : storm ? stormWorld() : green ? greenWorld() : mapWorld()), boxes = (d as unknown as { boxes: Hitboxes }).boxes, nav = new NavGrid(hf as Heightfield, 0.75, own ? own.decks : pass ? wall.decks : sand ? sands.decks : undefined, own ? own.buried : sand ? sands.buried : undefined); if (own?.minefield) nav.bar(own.minefield()); (hf as Heightfield).snow ??= new Snow(hf as Heightfield); closeHouses(nav, d.structures); nav.build(ph, 40); const cover = new CoverMap(ph, nav); cover.build(); const sense = new Perception(ph), leaves = (sense.leaves = new Leaves([...m.trees.map((t) => ({ n: t.kind as string, x: t.x, y: t.y, z: t.z, s: t.scale })), ...m.things.stones.map((s) => ({ n: s.n, x: s.x, y: hf.height(s.x, s.z), z: s.z, s: s.s }))], own ? (own.flora as 'oasis') : pass ? 'hills' : hollow ? 'woods' : green)), shots = new Ballistics(ph, boxes), blasts = new Explosions(ph, boxes), throws = new Throwables(ph, blasts), hulls: Hull[] = [];
  if (tanks) for (const [k, x, z, yaw] of own ? own.tanks : green ? ruiska.tanks : ([['t26', 22, 175.5, -0.55], ['vickers', -10.2, -167.2, -2.6]] as const)) hulls.push({ v: new Vehicle(ph, VEHICLES[k], { x, y: hf.height(x, z), z, yaw }, hulls.length + 1), crew: null, you: false, by: 0, arm: '', idle: 0 }); ph.refresh();
  const r = honkajarvi().roads, plan: Plan = own ? { size, flags: own.war!.flags, camps: own.camps!, roads: own.war!.roads(), rules: own.war!.rules, approaches: own.war!.approaches?.(), seed, ...extra } : town ? { size, flags: city.war!.flags, camps: city.camps!, roads: city.war!.roads(), rules: city.war!.rules, seed, ...extra } : sand ? { size, flags: sands.war!.flags, camps: sands.camps!, roads: sands.war!.roads(), rules: sands.war!.rules, approaches: sands.war!.approaches?.(), seed, ...extra } : pass ? { size, flags: wall.war!.flags, camps: wall.camps!, roads: wall.war!.roads(), rules: wall.war!.rules, approaches: wall.war!.approaches?.(), seed, ...extra } : hollow ? { size, flags: gorge.war!.flags, camps: gorge.camps!, roads: gorge.war!.roads(), rules: gorge.war!.rules, seed, ...extra } : isle ? { size, flags: guadal.war!.flags, camps: guadal.camps!, roads: guadal.war!.roads(), rules: guadal.war!.rules, seed, ...extra } : storm ? { size, flags: stormTown.war!.flags, camps: stormTown.camps!, roads: stormTown.war!.roads(), rules: stormTown.war!.rules, seed, ...extra } : green ? { size, flags: R.FLAGS, camps: ruiska.camps!, roads: ruiska.war!.roads(), rules: ruiska.war!.rules, seed, ...extra } : { size, flags: FLAGS, camps: CAMPS, roads: [[...r.south, ...r.north], r.east, r.west, r.mill, r.farm, r.church, r.line, r.iceW, r.iceE], seed, ...extra }, war = new War({ ph, nav, cover, sense, boxes, shots, throws, hulls, broken: d }, plan);
  shots.events.on('body', (e) => { const l = Math.hypot(e.bullet.v.x, e.bullet.v.y, e.bullet.v.z) || 1; war.hurt(e.target, e.damage, { by: e.bullet.shooter, arm: e.bullet.arm, head: e.part.name === 'head', at: e.point, push: { x: e.bullet.v.x / l, y: 0, z: e.bullet.v.z / l }, from: e.bullet.from }); });
  shots.events.on('near', (e) => { const f = war.who(e.target.id), s = war.who(e.bullet.shooter); if (f && !f.you && f.team !== s?.team) (f as typeof war.bots[number]).brain!.startle(e.bullet.from, 0.35); });
  shots.events.on('impact', (e) => { const h = hulls.find((q) => q.v.tank === e.hit.info?.owner), b = e.bullet, l = Math.hypot(b.v.x, b.v.y, b.v.z) || 1; if (h) { h.by = b.ammo.armorPen ? b.shooter : h.by; h.arm = b.arm; h.v.strike({ point: e.hit.point, normal: e.hit.normal, tag: e.hit.info?.tag }, { x: b.v.x / l, y: b.v.y / l, z: b.v.z / l }, b.ammo, e.speed); } else d.bullet(e.hit.info?.owner as never, e.hit.collider.parent(), e.energy, { x: b.v.x / l, y: b.v.y / l, z: b.v.z / l }, e.hit.point, e.hit.collider); if (b.ammo.burst && b.alive) { b.alive = false; blasts.explode({ at: e.hit.point, ...b.ammo.burst, owner: b.shooter, arm: b.arm, kind: 'shell' }); } });
  blasts.events.on('blast', (b) => { d.blast(b); nav.addDanger(b.at, 10, 4); sense.sound({ at: b.at, radius: 200, team: -1, source: -1 }); for (const h of hulls) { const was = h.v.hp; h.v.blast(b); if (h.v.hp < was) { h.by = b.owner; h.arm = b.arm ?? ''; } } }); blasts.events.on('hurt', (e) => war.hurt(e.target, e.damage, { by: e.blast.owner, arm: e.blast.arm ?? e.blast.kind ?? 'Explosion', at: null, push: { x: 0, y: 1, z: 0 }, from: e.blast.at })); d.events.on('changed', (r) => nav.patch(r)); nav.onPatched = (r) => { cover.patch(r); for (const b of war.bots) if (!b.down) b.a.reroute(r); };
  const tall = hollow ? (m.trees as { x: number; y: number; z: number; kind: string; scale: number }[]).map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })).filter((t) => t.r > 0.08 && t.h > 9) : []; if ((hollow || pass || sand) && gorge.war!.assaults) war.assault = new Assault(war, (sand ? sands : pass ? wall : gorge).war!.assaults!); if (hollow && gorge.war!.shells) { war.barrage = new Barrage(war, blasts, gorge.war!.shells, (x, z, r) => tall.filter((t) => Math.hypot(t.x - x, t.z - z) < r)); war.barrage.events.on('burst', ({ tree }) => tall.splice(tall.indexOf(tree), 1)); }
  if (own?.war!.assaults) war.assault = new Assault(war, own.war!.assaults);
  const mines = own?.minefield ? new Mines(ph, blasts) : null; if (mines) { mines.rollers = () => hulls.map((h) => ({ v: h.v, team: h.crew ? h.crew.team : null })); own!.minefield!().forEach(([x, z, id], i) => { const it = THROWS[id]; mines.lay({ id, def: it.def, at: { x, y: hf.height(x, z), z }, up: { x: 0, y: 1, z: 0 }, yaw: 0, owner: -1000 - i, team: null, base: 0.04 }); }); }
  const gale = storm ? new Storm(stormTown.storm!) : null, fog = pass ? new FogSea(wall.sea!) : null; if (fog) sense.murk = (a, b) => fog.depth(a, b); const sun = sunDirection(sands.air!), flat = Math.hypot(sun.x, sun.z), dust = sand ? new Ghibli(sands.dust!, [-sun.x / flat, -sun.z / flat], sun.y / flat) : null; if (dust) sense.murk = (a, b) => dust.depth(a, b); const step = () => { fog?.step(1 / 60); mines?.fixed(1 / 60); if (dust) { dust.step(1 / 60); conduct(dust, war); } if (gale) { gale.step(1 / 60); sense.visibility = gale.sight; } for (const h of hulls) { const c = war.crews.get(h); for (const e of h.v.step(1 / 60, c ? c.orders(1 / 60) : null)) { if (e.type === 'shot' && h.crew) { const t = h.v.tank; h.crew.loud = 1; shots.fire({ from: e.mg ? t.mgAt().from : t.muzzle(), dir: e.mg ? t.mgAt().dir : t.gunDir(), ammo: e.ammo, owner: h.crew.hit.id, body: t.body, spread: e.mg ? 0.0024 : 0.0008, arm: h.v.def.name }); if (!e.mg) t.recoil(h.v.def.kick); } else if (e.type === 'dead') war.wrecked(h); } if (h.v.dead && h.v.deadFor > 75) h.v.reset(); } war.step(1 / 60); nav.fixed(1 / 60); cover.fixed(); sense.fixed(1 / 60); ph.fixed(1 / 60); shots.fixed(1 / 60); throws.fixed(1 / 60); d.fixed(1 / 60); };
  return { mines, dust, war, step, ph, nav, cover, sense, shots, blasts, throws, hulls, hf, d, m, leaves };
}
