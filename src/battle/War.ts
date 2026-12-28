import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import { clamp01, dist, type V3 } from '../core/math';
import { Agent } from '../ai/Agent';
import type { Perception } from '../ai/Perception';
import type { NavGrid } from '../nav/NavGrid';
import { dirBit, type CoverMap, type CoverSpot } from '../nav/Cover';
import { Ballistics, type Ammo } from '../physics/Ballistics';
import type { Throwables } from '../physics/Explosions';
import { Hitboxes, type HitTarget } from '../physics/Hitboxes';
import { Layer, SOLID, type Physics } from '../physics/Physics';
import { nameOf } from '../soldiers/names';
import { NATIONS, teamOf, THROWS, type ThrowId } from '../weapons/defs';
import { BURST, type Barrage } from './Barrage';
import type { Assault } from './Assault';
import { Bot, LINEUP, sheltered, type Fighter, type Hull } from './Bot';
import type { Crew } from './Crew';
import { Lore } from './Lore';
import { Haul } from './Haul';
import { Mind } from './Mind';
import { Dens, papery } from './Dens';
import { Pals } from './Pals';
import { Panzer } from './Panzer';
import { Room } from './Room';
import { Shouts, type Line } from './Shouts';
import { Soldier } from './Soldier';
import { Tanker } from './Tanker';
import { temperOf } from './Temper';
import type { Destruction, Piece } from '../physics/Destruction';
import { SEATS, type Truck } from '../physics/Truck';
import { RoadNet } from './roads';
import { Battle, homeOf, onFloor, RULES, reserves, SIDES, other, type Camps, type Point, type Presence, type Team } from './rules';
/** What the battle needs from the world; the game and the tests both have it. */
export interface Field { ph: Physics; nav: NavGrid; cover: CoverMap; sense: Perception; boxes: Hitboxes; shots: Ballistics; throws: Throwables; hulls: Hull[]; /** The houses, for windows to shoot from. */ broken?: Destruction }
/** Two kinds of soldiers. Classic: everyone a character of his own, quick and straight at the flag. Real: they go by the ground, from cover to cover, and want to live. */ export type Wits = 'classic' | 'real';
export interface Plan { size: number; flags: ConstructorParameters<typeof Battle>[0]; camps: Camps; roads: readonly (readonly { x: number; z: number }[])[]; seed?: number; /** First side, second side. */ wits?: [Wits, Wits]; /** Other numbers than usual. */ rules?: Partial<typeof RULES>; /** Good ways to attack a flag, stop by stop. want: how often, 1 = as often as just walking there. */ approaches?: readonly Approach[]; /** Where the ways wind through houses and over floors: how much longer than the straight line a good way may be (usually 1.6). */ bend?: number; /** How well each side blends in, 0 to 1. The first side of the winter maps wears snow smocks. */ camo?: readonly [number, number]; /** How steadily the soldiers of each side shoot, where one side has the better guns and the ground does not make up for it. Only for bots. */ steady?: readonly [number, number]; /** Metres that make a flag one point less worth going to. On a big map they go farther. */ reach?: number}
const SMOCKS = [0.55, 0.25] as const;
export interface Approach { to: string; way: readonly V3[]; want?: number }
/** How hard the enemy makes it for you. It only counts for shots at you, so the battle itself stays even. */
export interface Level { name: string; aim: number; react: number; hurt: number; /** How often they get it wrong when it is about you. */ slip: number; /** How often the first shots at you go past. */ warn: number; /** How many aim well at you at the same time. */ aims: number }
export const LEVELS: Record<'easy' | 'normal' | 'hard', Level> = { easy: { name: 'Easy', aim: 2.4, react: 1.9, hurt: 0.46, slip: 1.9, warn: 1, aims: 2 }, normal: { name: 'Normal', aim: 1.2, react: 1.2, hurt: 0.8, slip: 1, warn: 0.7, aims: 2 }, hard: { name: 'Hard', aim: 0.8, react: 0.8, hurt: 1.1, slip: 0.5, warn: 0.35, aims: 3 } };
export interface Blow { by: number; arm: string; head?: boolean; /** What was hit: head, torso, arms or legs. */ part?: string; at: V3 | null; push: V3; from?: V3 }
export interface WarEvents {
  fire: { bot: Bot; from: V3; dir: V3 }; load: { bot: Bot }; wield: { bot: Bot }; lob: { bot: Bot; id: ThrowId }; hurt: { who: Fighter; by: Fighter | null; damage: number; blow: Blow };
  died: { who: Fighter; by: Fighter | null; blow: Blow }; born: { bot: Bot }; points: { who: Fighter; n: number; why: string }; board: { bot: Bot; hull: Hull; /** It is the tank you left behind. */ yours: boolean }; again: Record<string, never>; /** Somebody calls something out. */ say: { bot: Bot; what: Line };
}
export interface Squad { team: Team; men: Bot[]; order: Point | null; via: V3 | null; /** A route the map lays down, stop by stop. */ trail?: readonly V3[] | null; since: number }
export interface Place { id: string; name: string; x: number; z: number; point: Point | null; /** Why nobody can come in there just now: the battle has only begun, or enemies are close. */ shut?: 'early' | 'foe' }
/** Seconds in which everybody starts from the camp, and how close an enemy may be to a flag where somebody comes in, metres. */ const EARLY = 60, CLOSE = 32;
const WAIT = [7, 12], TANK = 2000, gone = (t: Hull) => t.v.dead;
/** Everything that happens between two sides on one map: orders, soldiers, tanks, wounds, points. No graphics in here. */
export class War {
  /** Shells in the treetops, on maps that have them. */ barrage: Barrage | null = null; /** Big attacks, on maps that have them. */ assault: Assault | null = null; readonly battle: Battle; readonly events = new Events<WarEvents>(); readonly bots: Bot[] = []; readonly fighters: Fighter[] = []; you: Fighter | null = null; time = 0; level: Level = LEVELS.normal; readonly rng: Rng; readonly squads: Squad[] = []; /** Which soldiers each side has. */ readonly wits: [Wits, Wits]; readonly pals: Pals; /** What the realistic soldiers know about the ground; only there when a side has them. */ lore: Lore | null = null; readonly room = new Room(this); readonly shouts: Shouts; readonly dens: Dens | null; readonly net: RoadNet; readonly crews = new Map<Hull, Crew>(); readonly ph: Physics; readonly nav: NavGrid; readonly cover: CoverMap; readonly sense: Perception; readonly throws: Throwables; readonly hulls: Hull[]; private byHit = new Map<number, Fighter>(); private holds = new Map<string, { drop: number; time: number }>(); private boards = new Map<Hull, Bot>(); private think = 0; private agents: Agent[] = []; /** Bots stand still, for looking at things in peace. */ still = false;
  constructor(readonly f: Field, readonly plan: Plan) {
    this.ph = f.ph; this.nav = f.nav; this.cover = f.cover; this.sense = f.sense; this.throws = f.throws; this.hulls = f.hulls; this.battle = new Battle(plan.flags, { ...RULES, ...plan.rules, tickets: reserves(plan.rules?.tickets ?? RULES.tickets, plan.size) }); this.rng = new Rng(plan.seed ?? 11); this.net = new RoadNet(plan.roads); this.wits = [...(plan.wits ?? ['classic', 'classic'])]; this.pals = new Pals(this); this.dens = f.broken ? new Dens(f.broken.structures, f.ph) : null;
    for (let i = 0; i < plan.size * 2; i++) { const team = (i % 2) as Team, n = i >> 1, side = SIDES[team], job = LINEUP[n % LINEUP.length], all = NATIONS[side].classes, kit = all.find((c) => c.id === job) ?? all.find((c) => c.id === 'smg')!, p = this.campSpot(team), a = new Agent(f.ph, f.nav, p, i + 1), hit = f.boxes.add({ team: team + 1, pos: p, bound: 1.4, parts: [], active: true }), b = new Bot(a, nameOf(side, n), kit, hit, team); hit.ref = b; b.opens = kit.id !== job; b.squad = n >> 2; b.skill = this.rng.range(0.85, 1.2) * (plan.steady?.[team] ?? 1); b.temper = temperOf(side, n); b.brain = this.mindFor(b); a.yaw = team ? 0 : Math.PI; this.bots.push(b); this.join(b); let q = this.squads.find((s) => s.team === team && s.men[0].squad === b.squad); if (!q) this.squads.push((q = { team, men: [], order: null, via: null, since: 0 })); q.men.push(b); Hitboxes.pose(hit, p, a.yaw, 'stand'); }
    this.battle.events.on('taken', (e) => { for (const f of this.fighters) if (e.men.includes(f.id)) { f.flags++; this.award(f, 20, `${e.point.name} taken`); } }); this.battle.events.on('lost', (e) => { for (const f of this.fighters) if (e.men.includes(f.id)) this.award(f, 10, `${e.point.name} lowered`); });
    this.shouts = new Shouts(this); this.sense.events.on('heard', ({ who, sound }) => { if (sound.source < 0) return; const b = this.bots[who - 1]; if (b && !b.down) b.brain!.hear(sound.at, sound.source, false); }); this.sense.events.on('spotted', ({ who, enemy }) => { const b = this.bots[who - 1]; if (b) b.brain!.spotted(enemy); });
  }
  private mindFor(b: Bot) { return this.wits[b.team] === 'real' ? new Soldier(b, this, (this.lore ??= new Lore(this))) : new Mind(b, this); }
  /** Swap the soldiers of one side, or of both, for the other kind. Works in the middle of a battle. */
  useWits(w: Wits, team?: Team) { for (const t of [0, 1] as Team[]) { if ((team !== undefined && t !== team) || this.wits[t] === w) continue; this.wits[t] = w; this.pals.forget(); for (const s of this.squads) if (s.team === t) { s.order = s.via = null; } for (const b of this.bots) if (b.team === t) { b.brain!.fresh(); b.brain = this.mindFor(b); b.brain!.fresh(); } for (const [h, c] of this.crews) if (c.b.team === t && !h.v.def.room) this.crews.set(h, this.crewFor(h, c.b)); this.think = 0; } }
  private crewFor(h: Hull, b: Bot) { return this.wits[b.team] === 'real' ? new Panzer(h, b, this) : new Tanker(h, b, this); }
  /** With the butt of the rifle: one more pane out of the window. False = it is open. */
  smash(b: Bot, panes: readonly Piece[], dir: V3) { const d = this.f.broken; for (const p of panes) { if (d && p.state !== 'gone' && papery(p)) { d.tear(p, dir); this.sense.sound({ at: p.at, radius: 12, team: b.team, source: b.id }, () => this.rng.next()); return true; } const q = p.state === 'gone' ? undefined : p.panes?.find((k) => k.c && !k.open); if (!d || !q?.c) continue; const c = q.c, o = c.translation(); d.knock(p, c, { x: o.x, y: o.y, z: o.z }, dir); this.sense.sound({ at: o, radius: 22, team: b.team, source: b.id }, () => this.rng.next()); return true; } return false; }
  private join(f: Fighter) { this.fighters.push(f); this.byHit.set(f.hit.id, f); }
  /** You take the place of the last man on that side, and he comes back if you go over to the others. */
  enlist(you: Fighter) { if (!this.you) { this.you = you; this.join(you); } for (const t of [0, 1] as Team[]) { const l = this.bots.filter((b) => b.team === t), b = l[l.length - 1], out = t === you.team; if (b.out === out) continue; b.out = out; if (out) this.bench(b); else { b.down = 0.5; } } }
  private bench(b: Bot) { this.unseat(b); this.leaveHull(b); b.brain!.fresh(); b.hit.active = false; b.a.body.setSolid(false); b.down = 1; this.sense.remove(b.id); }
  award(f: Fighter, n: number, why: string) { f.points = Math.max(0, f.points + n); this.events.emit('points', { who: f, n, why }); }
  who(hit: number) { return this.byHit.get(hit) ?? null; }
  squadOf(b: Bot) { return this.squads.find((s) => s.team === b.team && s.men.includes(b))!; }
  orderOf(b: Bot) { return this.squadOf(b).order; } viaOf(b: Bot) { return this.squadOf(b).via; }
  /** The stops of the squad's route, if the map lays one down and it suits the place where he stands. */
  trailOf(b: Bot, on: boolean) { const s = this.squadOf(b); return s.trail && s.order && (on || this.suits(b.pos, s.order, s.trail)) ? s.trail : null; }
  /** Not much longer than the straight way, and not through the goal to its far side. */
  private suits(p: { x: number; z: number }, o: { x: number; z: number }, l: readonly V3[]) { const d = Math.hypot(o.x - p.x, o.z - p.z), a = l[0]; const k = this.plan.bend; if (d < (k ? 22 : 34) || ((a.x - p.x) * (o.x - p.x) + (a.z - p.z) * (o.z - p.z)) / d > d * 0.92) return false; let n = Math.hypot(a.x - p.x, a.z - p.z); for (let i = 1; i < l.length; i++) n += Math.hypot(l[i].x - l[i - 1].x, l[i].z - l[i - 1].z); const e = l[l.length - 1]; return n + Math.hypot(o.x - e.x, o.z - e.z) < d * (k ?? 1.6) + 10; }
  /** A place on the walls round a flag that is ours, looking to where the enemy comes from. */
  watch(b: Bot, o: Point, /** Only where he still counts for the flag. */ close = false): CoverSpot | null { const q = o.watch!, e = this.outlook(b, o), bit = dirBit(e.x - b.pos.x, e.z - b.pos.z), l = this.cover.near({ x: o.x, y: q.y, z: o.z }, q.r).filter((c) => !c.taken && c.pos.y > q.from && (!close || Math.hypot(c.pos.x - o.x, c.pos.z - o.z) < o.r - 0.6) && (c.low | 0) & bit && !this.near(b.team, c.pos, 3.5, b)); return l.length ? this.rng.pick(l) : null; }
  at(f: Fighter) { return this.battle.at(f.pos.x, f.pos.z, 1, f.pos.y); }
  hullId(h: Hull) { return TANK + this.hulls.indexOf(h); } hullOf(id: number): Hull | null { return id >= TANK ? (this.hulls[id - TANK] ?? null) : null; }
  holdover(a: Ammo, d: number) { const s = a.v < 100 ? 2 : 8, k = Math.max(1, Math.round(d / s)), key = a.name + k; let h = this.holds.get(key); if (!h) { const q = Ballistics.holdover(a, k * s); this.holds.set(key, (h = { drop: q.drop, time: q.time })); } return h; }
  near(team: Team, p: V3, r: number, not?: Fighter) { return this.fighters.some((f) => f !== not && !f.down && !f.out && f.team === team && Math.hypot(f.pos.x - p.x, f.pos.z - p.z) < r); }
  /** Would a shot from here pass close to one of our own? */
  friendIn(b: Fighter, o: V3, d: V3, far: number) { for (const f of this.fighters) { if (f === b || f.down || f.out || f.team !== b.team || (f.ride && f.ride === b.ride)) continue; const x = f.pos.x - o.x, y = f.pos.y + (sheltered(f) ? 0.4 : 0.95) - o.y, z = f.pos.z - o.z, k = x * d.x + y * d.y + z * d.z; if (k < 0.4 || k > far + 4) continue; const e = Math.hypot(x - d.x * k, (y - d.y * k) * 0.6, z - d.z * k); if (e < (f.ride ? 2 : 0.5) + k * 0.012) return true; } return false; }
  // ---- shooting and throwing
  shoot(b: Bot, from: V3, dir: V3) { const g = b.gun.def; b.loud = 1; this.f.shots.fire({ from, dir, ammo: g.ammo, owner: b.hit.id, body: b.a.body.body, spread: g.kind === 'smg' ? 0.006 : 0.0015, arm: g.name }); this.sense.sound({ at: from, radius: g.scope ? 120 : 150, team: b.team, source: b.id }, () => this.rng.next()); this.events.emit('fire', { bot: b, from, dir }); if (!b.gun.rounds) this.loading(b); }
  /** Take another weapon in the hands. */
  wield(b: Bot, g: Bot['gun']) { if (b.gun === g) return; b.gun = g; g.cool = Math.max(g.cool, 1.1); this.events.emit('wield', { bot: b }); }
  private loads = new WeakSet<Bot>();
  reload(b: Bot) { if (b.gun.reload()) this.loading(b); }
  /** Tell everyone once that he has started to reload. */
  loading(b: Bot) { if (!b.gun.loading) b.gun.reload(); if (this.loads.has(b)) return; this.loads.add(b); this.events.emit('load', { bot: b }); }
  /** Speed and direction for a throw that lands there; null if it is too far. */
  private arc(o: V3, at: V3, most: number): V3 | null { const x = at.x - o.x, z = at.z - o.z, d = Math.hypot(x, z), h = at.y - o.y; for (const deg of [36, 48, 60]) { const a = (deg * Math.PI) / 180, k = d * Math.tan(a) - h; if (k <= 0) continue; const v = Math.sqrt((9.81 * d * d) / (2 * Math.cos(a) ** 2 * k)); if (v > most * 1.12) continue; const u = (v * Math.cos(a)) / (d || 1); return { x: x * u, y: v * Math.sin(a), z: z * u }; } return null; }
  /** Where a charge has to lie to open the house wall between a man and the spot p: at the foot of that wall, or null if there is no such wall, or it is too near or too far to throw. */
  wallTo(b: Bot, p: V3, speed: number): V3 | null {
    const e = { x: b.pos.x, y: b.pos.y + 1.2, z: b.pos.z }, x = p.x - e.x, z = p.z - e.z, l = Math.hypot(x, z) || 1, h = this.ph.cast(e, { x: x / l, y: 0, z: z / l }, l, Layer.World); if (!h || h.dist < 5.6 || l - h.dist > 6 || !/brick|stone|log|wood/.test(h.material) || !this.ph.cast({ x: p.x, y: p.y + 1.7, z: p.z }, { x: 0, y: 1, z: 0 }, 8, Layer.World)) return null;
    const d = h.dist - 0.45, at = { x: e.x + (x / l) * d, y: 0, z: e.z + (z / l) * d }; at.y = (this.ph.terrain?.height(at.x, at.z) ?? b.pos.y) + 0.1; const o = { x: b.pos.x, y: b.pos.y + 1.7, z: b.pos.z }; return Math.abs(at.y - b.pos.y) < 2 && this.arc(o, at, speed) && this.ph.clear(o, { ...at, y: at.y + 0.8 }) ? at : null;
  }
  clearThrow(b: Bot, at: V3) { const o = { x: b.pos.x, y: b.pos.y + 1.7, z: b.pos.z }, v = this.arc(o, at, 17); if (!v) return false; const t = v.y / 9.81, top = { x: o.x + v.x * t, y: o.y + (v.y * t) / 2, z: o.z + v.z * t }; return this.ph.clear(o, { x: o.x + v.x * 0.35, y: o.y + v.y * 0.35 - 0.6, z: o.z + v.z * 0.35 }) && this.ph.clear(o, top) && this.ph.clear(top, { x: at.x, y: at.y + 1.6, z: at.z }); }
  lob(b: Bot, id: ThrowId, at: V3) { const it = THROWS[id], o = { x: b.pos.x, y: b.pos.y + 1.7, z: b.pos.z }, v = this.arc(o, at, it.speed) ?? { x: (at.x - o.x) * 0.5, y: 4, z: (at.z - o.z) * 0.5 }, k = 1 + this.rng.gauss(0.045), s = this.rng.gauss(0.05), l = Math.hypot(v.x, v.z) || 1, d = { x: v.x / l, z: v.z / l }; this.throws.throw(it.def, { x: o.x + d.x * 0.5, y: o.y, z: o.z + d.z * 0.5 }, { x: (v.x - v.z * s) * k, y: v.y * k, z: (v.z + v.x * s) * k }, b.hit.id, it.cook ? it.def.fuse * 0.72 : it.def.fuse); }
  // ---- wounds and points
  hurt(t: HitTarget, damage: number, blow: Blow) {
    const v = this.byHit.get(t.id), k = this.byHit.get(blow.by) ?? null; if (!v || v.down || v.out || sheltered(v) || damage <= 0) return; if (k && k !== v && k.team === v.team && !k.you) return; if (blow.arm === BURST && this.barrage && (damage = this.barrage.share(v, damage)) <= 0) return; if (v.you && k !== v) damage *= this.level.hurt; v.hp -= damage; v.hurtAt = this.time; if (v instanceof Bot && v.hp < 60) v.wound = { leg: blow.part ? blow.part === 'legs' : this.rng.chance(0.5), side: this.rng.chance(0.5) ? 1 : -1 }; if (v instanceof Bot && blow.from && !v.ride) v.brain!.startle(blow.from, 1); this.events.emit('hurt', { who: v, by: k, damage, blow }); if (v.hp <= 0) this.kill(v, k, blow);
  }
  kill(v: Fighter, k: Fighter | null, blow: Blow) {
    if (v.down || v.out) return; v.hp = 0; v.deaths++; v.down = this.rng.range(WAIT[0], WAIT[1]); v.hit.active = false; this.battle.died(v.team); const u = this.sense.units.get(v.id); if (u) u.alive = false; this.nav.addDanger(v.pos, 7, 2.5); if (k && k !== v) { if (k.team === v.team) { this.award(k, -20, `${v.name} was one of yours`); } else { k.kills++; this.award(k, blow.head ? 12 : 10, `${blow.head ? 'Head shot, ' : ''}${v.name}`); } }
    if (v instanceof Bot) { v.a.out(); this.unseat(v); this.leaveHull(v); v.brain!.fresh(); v.a.body.setSolid(false); } this.events.emit('died', { who: v, by: k, blow }); if (v.you && this.once) this.battle.forfeit(v.team);
  }
  // ---- tanks
  /** Someone of ours is on the way to this tank. */
  boarding(b: Bot) { const l = this.lifts.get(b); if (l && !gone(l.h)) return l.h; for (const [h, m] of this.boards) if (m === b && !h.crew && !h.you && !gone(h)) return h; return null; }
  /** Who is walking to which truck to ride along, and until when it waits for him. */
  private lifts = new Map<Bot, { h: Hull; due: number }>();
  /** He cannot get to it: let somebody else try. */
  decline(b: Bot, h: Hull) { this.lifts.delete(b); if (this.boards.get(h) === b) { this.boards.delete(h); h.not = b; } }
  coming(h: Hull) { let n = 0; for (const l of this.lifts.values()) if (l.h === h) n++; return n; }
  /** He no longer rides along. */
  private unseat(b: Bot) { this.lifts.delete(b); const h = b.ride; if (!h?.riders?.includes(b)) return; h.riders.splice(h.riders.indexOf(b), 1); b.ride = null; b.seat = 0; }
  /** Everyone who rides along jumps off, over the sides and the tail. */
  alight(h: Hull) { h.shut = this.time + 22; for (const [b, l] of this.lifts) if (l.h === h) this.lifts.delete(b); for (const b of [...(h.riders ?? [])]) this.jumpOff(b, h); }
  private jumpOff(b: Bot, h: Hull) { const s = SEATS[b.seat], t = h.v.tank; this.unseat(b); const side = Math.sign(s.x) || 1; let at: V3 | null = null; for (const [x, z] of [[side * 1.9, s.z], [side * 2.6, s.z + 0.6], [side * 0.5, 4.3], [-side * 1.9, s.z], [side * 1.4, 5.2]]) { const k = this.nav.nearest(t.world({ x, y: -0.9, z }), 1.6); if (k < 0) continue; const p = this.nav.point(k); if (t.gap({ x: p.x, y: p.y + 0.8, z: p.z }) < 0.35 || this.fighters.some((f) => f !== b && !f.down && !f.out && !f.ride && dist(f.pos, p) < 0.7)) continue; at = p; break; } const q = t.body.translation(); b.a.body.teleport(at ?? { x: q.x, y: q.y + 1.4, z: q.z }); b.a.body.setSolid(true); b.a.halt(); b.hit.active = true; b.brain!.fresh(); }
  private sitDown(b: Bot, h: Hull) { this.lifts.delete(b); b.a.out(); const l = (h.riders ??= []), i = SEATS.findIndex((_, k) => k > 0 && k <= h.v.def.room! && !l.some((r) => r.seat === k)); if (i < 0) return; b.brain!.fresh(); b.ride = h; b.seat = i; l.push(b); b.a.body.setSolid(false); this.carry(b, h, 0); }
  /** Keep him on his seat. */
  private carry(b: Bot, h: Hull, dt: number) { const t = h.v.tank as Truck, p = b.a.body, s = t.seat(b.seat), v = t.body.linvel(); Object.assign(p.prev, dt ? p.pos : s); Object.assign(p.pos, s); p.vel.x = v.x; p.vel.y = v.y; p.vel.z = v.z; b.a.yaw = t.yaw + SEATS[b.seat].yaw; b.a.pitch = 0; p.stance = 'crouch'; b.aiming = false; this.feel(b); }
  /** Trucks: somebody takes the wheel, others climb on, and at the front everyone gets off. */
  private truck(h: Hull, dt: number) {
    const team: Team = teamOf(h.v.def.side), t = h.v.tank as Truck, q = t.body.translation(), y = this.you, riders = (h.riders ??= []), drive = this.crews.get(h) as Haul | undefined; if (gone(h)) { h.idle = 0; h.yours = false; this.boards.delete(h); if (riders.length) this.alight(h); return; }
    const over = t.world({ x: 0, y: 1, z: 0 }).y - q.y < 0.45; h.rest = Math.abs(t.speed) < 0.6 ? (h.rest ?? 0) + dt : 0; if ((h.v.fire > 0 || over) && h.rest > 0.2) { if (riders.length) this.alight(h); if (h.crew) this.bail(h); }
    if (h.crew) { this.carry(h.crew, h, dt); if (drive?.done && (h.rest > 0.25 || Math.abs(t.speed) < 1)) { this.alight(h); this.bail(h); } } for (const b of riders) this.carry(b, h, dt); const driver: Fighter | null = h.crew ?? (h.you ? y : null), mine = driver?.team ?? team;
    if (driver) { h.idle = 0; h.yours = h.you; this.boards.delete(h);
      if (h.you && riders.length && h.rest > 1.3 && riders.some((b) => { const o = this.orderOf(b); return (!!o && Math.hypot(o.x - q.x, o.z - q.z) < 78) || [...this.sense.contacts(b.id).values()].some((c) => c.awareness >= 1 && c.visible && dist(c.last, q) < 110); })) this.alight(h);
      const open = h.v.fire <= 0 && (h.you ? h.rest > 0.8 : !!drive && !drive.going); if (open && !over && this.time > (h.shut ?? 0) && Math.round(this.time * 60) % 30 === 0) { const to = drive?.target, far = h.you ? 26 : 45; let room = h.v.def.room! - riders.length - this.coming(h); for (const b of this.bots.filter((b) => b.team === mine && !b.down && !b.out && !b.ride && !this.boarding(b) && b.brain!.mode === 'go' && dist(b.pos, q) < far).sort((a, b) => dist(a.pos, q) - dist(b.pos, q))) { if (room <= 0) break; const o = this.orderOf(b); if (!o || Math.hypot(o.x - q.x, o.z - q.z) < 95 || (to && o !== to && Math.hypot(o.x - to.x, o.z - to.z) > 85)) continue; this.lifts.set(b, { h, due: this.time + 5 + dist(b.pos, q) / 2.6 }); room--; } } else if (!open && (h.rest ?? 0) < 0.1) for (const [b, l] of this.lifts) if (l.h === h) this.lifts.delete(b);
      for (const [b, l] of this.lifts) { if (l.h !== h) continue; if (b.down || b.out || b.ride || this.time > l.due) { this.lifts.delete(b); continue; } const m = b.brain!; if (m.mode === 'go' || m.mode === 'hold') { m.mode = 'board'; m.goal = null; } if (t.gap({ x: b.pos.x, y: b.pos.y + 0.6, z: b.pos.z }) < 1.5) this.sitDown(b, h); } return;
    }
    if (riders.length) this.alight(h); const bad = h.v.fire > 0 || h.v.lame; if (bad) this.boards.delete(h); h.idle += dt; const home = Math.hypot(q.x - h.v.home.x, q.z - h.v.home.z) < 25; if (!home || over || bad) { const seen = this.fighters.some((f) => !f.down && !f.out && (f.you || h.idle < 60) && Math.hypot(f.pos.x - q.x, f.pos.z - q.z) < (f.you ? 60 : 20)); if (h.idle > 40 && !seen) { h.v.reset(); h.yours = false; } return; } // brought home again
    let m = this.boards.get(h); if (m && (m.down || m.out || m.ride || this.time > h.due!)) { if (this.time > h.due!) h.not = m; this.boards.delete(h); m = undefined; } if (!m && h.idle > (y?.team === team && !y.down && !y.out && !y.ride && Math.hypot(y.pos.x - q.x, y.pos.z - q.z) < 30 ? 7 : 0.6)) { m = this.bots.filter((b) => { const o = this.orderOf(b); return b !== h.not && b.team === team && !b.down && !b.out && !b.ride && !this.boarding(b) && dist(b.pos, q) < 40 && !!o && Math.hypot(o.x - q.x, o.z - q.z) > 130; }).sort((a, b) => dist(a.pos, q) - dist(b.pos, q))[0]; h.not = null; if (m) { this.boards.set(h, m); h.due = this.time + 8 + dist(m.pos, q) / 2.5; } }
    if (m && (m.brain!.mode === 'go' || m.brain!.mode === 'hold')) { m.brain!.mode = 'board'; m.brain!.goal = null; } if (m && t.gap({ x: m.pos.x, y: m.pos.y + 0.6, z: m.pos.z }) < 1.6) this.board(m, h);
  }
  private leaveHull(b: Bot) { const h = b.ride; if (!h) return; b.ride = null; h.crew = null; h.idle = 0; this.crews.delete(h); const t = h.v.tank; t.throttle = t.steer = 0; t.brake = true; t.engineOn = false; t.aimAt(null); }
  /** The driver climbs out beside the tank. */
  bail(h: Hull) { const b = h.crew; if (!b) return; this.leaveHull(b); const q = h.v.tank.body.translation(); for (const x of [2.4, -2.4]) { const k = this.nav.nearest(h.v.tank.world({ x, y: 0, z: 0 }), 4); if (k >= 0) { b.a.body.teleport(this.nav.point(k)); break; } if (x < 0) b.a.body.teleport({ x: q.x, y: q.y + 1.2, z: q.z }); } b.a.body.setSolid(true); b.hit.active = true; b.brain!.fresh(); }
  /** A tank or truck was destroyed: nobody inside or on it gets away. Who jumps off in time lives. */
  wrecked(h: Hull) { const k = this.byHit.get(h.by) ?? null, side: Team = h.crew ? h.crew.team : h.you ? this.you!.team : teamOf(h.v.def.side); if (k && k.team !== side) this.award(k, h.v.def.room ? 15 : 30, `${h.v.def.name} destroyed`); const b = h.crew, blow: Blow = { by: h.by, arm: h.arm || 'Fire', at: null, push: { x: 0, y: 2, z: 0 } }; for (const r of [...(h.riders ?? [])]) { this.jumpOff(r, h); this.kill(r, k, blow); } if (b) { this.leaveHull(b); this.kill(b, k, blow); } const y = this.you; if (y && !y.down && (h.you || y.ride === h)) { y.ride = null; this.kill(y, k, blow); } }
  private tanks(dt: number) {
    for (const h of this.hulls) {
      if (h.v.def.room) { this.truck(h, dt); continue; }
      const team: Team = teamOf(h.v.def.side), id = this.hullId(h), q = h.v.tank.body.translation(); if (h.crew && this.crews.get(h)?.done) { this.bail(h); h.stuck = true; } const inside: Fighter | null = h.crew ?? (h.you ? this.you : null);
      if (inside && !gone(h)) { const t = h.v.tank, e = t.world({ x: t.def.turret.x, y: t.def.turret.y + t.def.tall + 0.38, z: t.def.turret.z }), v = t.body.linvel(); this.sense.set({ id, team: inside.team, pos: { x: q.x, y: q.y - 0.75, z: q.z }, eye: e, vel: { x: v.x, y: 0, z: v.z }, yaw: this.crews.get(h)?.gaze ?? t.yaw + t.turretYaw, stance: 'stand', alive: true, big: true, camo: 0, loud: Math.max(0.35, inside.loud) }); h.idle = 0; this.boards.delete(h); h.not = null; h.yours = h.you; if (h.you) h.stuck = false; if (h.crew) { const p = h.crew.a.body; p.pos.x = p.prev.x = q.x; p.pos.y = p.prev.y = q.y; p.pos.z = p.prev.z = q.z; h.crew.a.yaw = t.yaw + t.turretYaw; } continue; }
      if (this.sense.units.has(id)) this.sense.remove(id); if (gone(h)) { h.idle = 0; h.yours = h.stuck = false; this.boards.delete(h); continue; } h.idle += dt; const home = Math.hypot(q.x - h.v.home.x, q.z - h.v.home.z) < 25; if (!home && h.idle > 70 && !this.fighters.some((f) => !f.down && !f.out && (f.you || h.idle < 140) && Math.hypot(f.pos.x - q.x, f.pos.z - q.z) < 40)) { h.v.reset(); h.yours = h.stuck = false; this.boards.delete(h); continue; } // left behind and nobody wants it: brought home again
      if (h.stuck && home && h.idle > 10 && !(this.you && !this.you.down && dist(this.you.pos, q) < 60)) { h.stuck = false; const s = h.v.home; if (!this.hulls.some((g) => g !== h && dist(g.v.tank.body.translation(), s) < 6)) h.v.reset(); } // could not get out of the camp: put back in its place for the next crew
      if (h.stuck || h.v.fire > 0 || h.v.tank.world({ x: 0, y: 1, z: 0 }).y - q.y < 0.5) { this.boards.delete(h); continue; } const y = this.you, wait = home ? 0.4 : h.yours && y && !y.down ? 12 : 3; // after a while someone nearby takes it over, wherever it stands
      let m = this.boards.get(h); if (m && (m.down || m.out || m.ride || this.time > h.due!)) { if (this.time > h.due!) h.not = m; this.boards.delete(h); m = undefined; } if (!m && h.idle > wait) { m = this.bots.filter((b) => b !== h.not && b.team === team && !b.down && !b.out && !b.ride && !this.boarding(b) && dist(b.pos, q) < (home ? 45 : 95)).sort((a, b) => this.far(a, q) - this.far(b, q))[0]; h.not = null; if (m) { this.boards.set(h, m); h.due = this.time + 8 + dist(m.pos, q) / 2.5; } }
      if (m && (m.brain!.mode === 'go' || m.brain!.mode === 'hold')) { m.brain!.mode = 'board'; m.brain!.goal = null; } // also again after he had to jump out of the way
      if (m && h.v.tank.gap(m.pos) < 1.9) { if (!home || h.idle > this.patience(h)) this.board(m, h); else h.due = this.time + 8; }
    }
  }
  /** Realistic snipers and machine gunners leave the tank to others, if there are any. */ private far(b: Bot, q: V3) { return dist(b.pos, q) + (this.wits[b.team] === 'real' && (b.cls === 'sniper' || b.cls === 'mg') ? 30 : 0); }
  private crewed = 0;
  /** How long a tank in the camp waits before it leaves. One of them is kept for you a while, with a man beside it who drives off if you do not want it or walk away; the others go at once, before the trucks take everybody to the front. */
  private patience(h: Hull) { const team: Team = teamOf(h.v.def.side), y = this.you; if (y?.team !== team || (!y.down && !y.out && dist(y.pos, h.v.tank.body.translation()) > 45)) return 0; return this.hulls.slice(0, this.hulls.indexOf(h)).some((g) => g.v.def.side === h.v.def.side && this.parked(g)) ? 0 : 20; }
  /** A sound tank that stands in its camp with nobody in it or on his way to it. */
  private parked(h: Hull) { const q = h.v.tank.body.translation(); return !h.v.def.room && !gone(h) && !h.crew && !h.you && !h.stuck && h.v.fire <= 0 && Math.hypot(q.x - h.v.home.x, q.z - h.v.home.z) < 25; }
  board(b: Bot, h: Hull) { this.crewed++; b.a.out(); this.boards.delete(h); b.brain!.fresh(); b.ride = h; h.crew = b; b.a.body.setSolid(false); if (h.v.def.room) { b.seat = 0; this.crews.set(h, new Haul(h, b, this)); this.carry(b, h, 0); } else { b.hit.active = false; this.sense.remove(b.id); this.crews.set(h, this.crewFor(h, b)); } this.events.emit('board', { bot: b, hull: h, yours: !!h.yours }); }
  tankGoal(team: Team, o: V3, now: Point | null, held: number, who = 0) { let best: Point | null = null, bs = -1e9; for (const p of this.battle.points) { const mine = p.owner === team, foe = p.men[other(team)] > 0, s = (mine ? (foe ? 1.5 : 0.2) : 1.4) - Math.hypot(p.x - o.x, p.z - o.z) / 210 + Math.sin(who * 7 + p.x * 3 + this.crewed) * 0.45 + (p === now ? (held < 100 ? 0.5 : 0) : 0); if (s > bs) { bs = s; best = p; } } return best; }
  // ---- orders
  /** New orders at once. */ rethink() { this.think = 0; }
  /** Every few seconds each side looks at the map and sends its squads where they are needed most. */
  private command(team: Team) {
    const foe = other(team), sq = this.squads.filter((s) => s.team === team), sent = new Map<Point, number>(), mid = (s: Squad) => { const l = s.men.filter((m) => !m.out && !m.ride && !m.down), c = this.plan.camps[SIDES[team]]!; return l.length ? { x: l.reduce((a, m) => a + m.pos.x, 0) / l.length, z: l.reduce((a, m) => a + m.pos.z, 0) / l.length } : c; };
    for (const s of sq) {
      const c = mid(s); let best: Point | null = null, bs = -1e9; for (const p of this.battle.points) { const mine = p.owner === team, as = this.assault?.now, big = as && (as.t < 0 ? as.team === team && as.from === p : as.at === p) ? as : null, charge = big?.team === team, risk = p.push === foe || p.men[foe] > 0 || (!!big && !charge), n = sent.get(p) ?? 0, d = Math.hypot(p.x - c.x, p.z - c.z), v = (charge ? 3.6 : mine ? (risk ? 2.2 : (p.pull ?? 0) * 2.5 /* out there one squad stays on guard */) : p.owner < 0 ? 1.75 : 1.5 + (p.push === team ? 0.5 : 0)) - d / (this.plan.reach ?? 185) + (p.pull ?? 0) + (p === s.order ? (mine && !risk ? 0.15 : 0.6) : 0) - n * (charge ? 0.35 : mine ? (big ? 1.6 : 1.5) : 0.6) + this.rng.range(0, 0.2); if (v > bs) { bs = v; best = p; } } sent.set(best!, (sent.get(best!) ?? 0) + 1); if (best === s.order) continue; s.order = best; s.since = this.time; s.via = s.trail = null; const o = best!, d = Math.hypot(c.x - o.x, c.z - o.z); if (this.plan.approaches) { const l = this.plan.approaches.filter((q) => q.to === o.id && this.suits(c, o, q.way)); let k = this.rng.next() * l.reduce((n, q) => n + (q.want ?? 1), 1) - 1; if (k > 0) for (const q of l) if ((k -= q.want ?? 1) <= 0) { s.trail = q.way; break; } }
      if (d > 75 && !s.trail) { const turn = this.rng.range(0.35, 1.15) * (this.rng.chance(0.5) ? 1 : -1), x = (c.x - o.x) / d, z = (c.z - o.z) / d, far = this.rng.range(38, 58), k = this.nav.nearest(this.nav.top(o.x + (x * Math.cos(turn) - z * Math.sin(turn)) * far, o.z + (z * Math.cos(turn) + x * Math.sin(turn)) * far), 10, 1); if (k >= 0) s.via = this.nav.point(k); } for (const m of s.men) if (!m.ride) m.brain!.ordered();
    }
  }
  /** A place to be at a flag: behind something that faces the enemy, inside the circle. */
  postAt(b: Bot, o: Point): { pos: V3; cover: CoverSpot | null } {
    const y = o.y ?? this.f.ph.terrain?.height(o.x, o.z) ?? 0, r = this.rng, e = this.outlook(b, o), bit = dirBit(e.x - o.x, e.z - o.z), l = this.cover.near({ x: o.x, y, z: o.z }, o.r - 2.5).filter((c) => !c.taken && onFloor(o, c.pos.y) && (c.low | 0) & bit); if (l.length && r.chance(0.85)) { let best = l[0], bs = -1e9; for (let i = 0; i < 6; i++) { const c = r.pick(l), s = r.range(0, 5) - (this.near(b.team, c.pos, 2.5, b) ? 20 : 0) - Math.abs(c.pos.y - y) * 1.5; if (s > bs) { bs = s; best = c; } } return { pos: best.pos, cover: best }; }
    for (let i = 0; i < 12; i++) { const a = r.range(0, 6.283), d = (o.r - 3) * Math.sqrt(r.next()), k = this.nav.nearest({ x: o.x + Math.cos(a) * d, y, z: o.z + Math.sin(a) * d }, 4); if (k >= 0 && onFloor(o, this.nav.point(k).y)) return { pos: this.nav.point(k), cover: null }; } return { pos: { x: o.x, y, z: o.z }, cover: null };
  }
  /** Where the enemy is most likely to come from, more or less. */
  outlook(b: Bot, o: Point): V3 { const foe = other(b.team), c = this.plan.camps[SIDES[foe]]!; let x = c.x, z = c.z, bd = Math.hypot(c.x - o.x, c.z - o.z); for (const p of this.battle.points) if (p !== o && p.owner === foe) { const d = Math.hypot(p.x - o.x, p.z - o.z); if (d < bd) { bd = d; x = p.x; z = p.z; } } const a = Math.atan2(z - b.pos.z, x - b.pos.x) + this.rng.gauss(0.6); return { x: b.pos.x + Math.cos(a) * 30, y: b.pos.y + 1.4, z: b.pos.z + Math.sin(a) * 30 }; }
  // ---- coming back
  /** The first minute: both sides come from their camps, whoever holds the flags. */ get early() { return this.battle.time < EARLY; }
  /** The camp and every flag that is ours, also those where nobody can come in just now, and why not. */
  ways(team: Team): Place[] { const c = this.plan.camps[SIDES[team]]!, out: Place[] = [{ id: 'camp', name: NATIONS[SIDES[team]].adjective + ' camp', x: c.x, z: c.z, point: null }]; for (const p of this.battle.points) if (p.owner === team) out.push({ id: p.id, name: p.name, x: p.x, z: p.z, point: p, shut: this.early ? 'early' : p.men[other(team)] || Math.abs(p.hold) <= 0.95 || this.fighters.some((f) => f.team !== team && !f.down && !f.out && Math.hypot(f.pos.x - p.x, f.pos.z - p.z) < CLOSE) ? 'foe' : undefined }); return out; }
  /** Where someone of this side can come in now: the camp, and every flag that is safely ours. */
  places(team: Team): Place[] { return this.ways(team).filter((p) => !p.shut); }
  private campSpot(team: Team): V3 { const c = this.plan.camps[SIDES[team]]!; for (let i = 0; i < 30; i++) { const a = this.rng.range(0, 6.283), d = this.rng.range(2, 15), k = this.nav.nearest(this.nav.top(c.x + Math.cos(a) * d, c.z + Math.sin(a) * d), 3, 1); if (k >= 0 && this.open(this.nav.point(k)) && !this.fighters.some((f) => !f.down && dist(f.pos, this.nav.point(k)) < 1.2)) return this.nav.point(k); } return this.nav.point(Math.max(0, this.nav.nearest(this.nav.top(c.x, c.z), 20))); }
  /** Under the open sky and with room around it, not on a roof or in a cupboard. */
  private open(p: V3) { const g = this.f.ph.terrain; return (!g || Math.abs(p.y - g.height(p.x, p.z)) < 0.12 || (this.nav.storeys && this.nav.at(p) >= this.nav.ground)) && this.ph.clear({ x: p.x, y: p.y + 0.3, z: p.z }, { x: p.x, y: p.y + 7, z: p.z }) && !this.hulls.some((h) => h.v.tank.gap(p) < 1.6); }
  /** A spot at this place that no enemy is looking at. */
  spotAt(team: Team, at: Place, tries = 14): V3 | null {
    if (!at.point) return this.campSpot(team); const c = this.plan.camps[SIDES[team]]!, l = Math.hypot(c.x - at.x, c.z - at.z) || 1, foes = this.fighters.filter((f) => f.team !== team && !f.down && !f.out && Math.hypot(f.pos.x - at.x, f.pos.z - at.z) < 110); if (foes.some((f) => Math.hypot(f.pos.x - at.x, f.pos.z - at.z) < CLOSE)) return null;
    for (let i = 0; i < tries; i++) { const t = this.rng.gauss(0.8), x = (c.x - at.x) / l, z = (c.z - at.z) / l, d = this.rng.range(8, 26), k = this.nav.nearest(this.nav.top(at.x + (x * Math.cos(t) - z * Math.sin(t)) * d, at.z + (z * Math.cos(t) + x * Math.sin(t)) * d), 3, 1); if (k < 0) continue; const p = this.nav.point(k); if (!this.open(p) || foes.some((f) => this.ph.clear({ x: f.pos.x, y: f.pos.y + 1.6, z: f.pos.z }, { x: p.x, y: p.y + 1.2, z: p.z }, SOLID))) continue; return p; } return null;
  }
  private rise(b: Bot) {
    const empty = this.hulls.find((h) => teamOf(h.v.def.side) === b.team && this.parked(h) && !this.boards.has(h) && h.idle > 3); if (empty) { this.put(b, this.campSpot(b.team)); this.boards.set(empty, b); empty.due = this.time + 12 + dist(b.pos, empty.v.tank.body.translation()) / 2.5; return; } // the next crew for a tank that everybody walked away from
    const o = this.orderOf(b), l = this.places(b.team).filter((p) => !p.point || this.rng.chance(0.8)); l.sort((p, q) => (o ? Math.hypot(p.x - o.x, p.z - o.z) - Math.hypot(q.x - o.x, q.z - o.z) : 0)); let at: V3 | null = null; for (const p of l) if ((at = this.spotAt(b.team, p))) break; this.put(b, at ?? this.campSpot(b.team)); }
  /** Last resort for someone who cannot get out of a place by himself: a few steps away on open ground, while you are not looking. */
  private free(b: Bot) {
    const y = this.you, seen = (p: V3) => !!y && !y.down && !y.out && Math.hypot(p.x - y.pos.x, p.z - y.pos.z) < 120 && [0.3, 1.6].some((h) => this.ph.clear({ x: y.pos.x, y: y.pos.y + 1.6, z: y.pos.z }, { x: p.x, y: p.y + h, z: p.z })); if (seen(b.pos)) return;
    for (let i = 0; i < 16; i++) { const a = this.rng.range(0, 6.283), d = 2 + i * 0.5, k = this.nav.nearest({ x: b.pos.x + Math.cos(a) * d, y: b.pos.y, z: b.pos.z + Math.sin(a) * d }, 3, 1); if (k < 0) continue; const p = this.nav.point(k); if (!this.open(p) || seen(p)) continue; b.a.out(); b.a.body.teleport(p); b.a.held = b.a.lost = 0; b.a.halt(); b.brain!.fresh(); this.freed++; return; }
  }
  /** How many had to be helped, for the tests. */ freed = 0;
  private put(b: Bot, p: V3) { this.sense.remove(b.id); /* nobody remembers him from his last life */ b.down = 0; b.hp = 100; b.hurtAt = -99; b.loud = 0; b.supply(); b.hit.active = true; const a = b.a; a.out(); a.body.setSolid(true); a.body.teleport(p); a.body.stamina = 1; const o = this.orderOf(b); a.yaw = o ? Math.atan2(-(o.x - p.x), -(o.z - p.z)) : b.team ? 0 : Math.PI; a.pitch = 0; b.brain!.fresh(); this.events.emit('born', { bot: b }); }
  /** A new round on the same ground. */
  /** The way this battle is played: with one life the player never comes back, and the battle ends when he falls. */ once = false;
  restart() { this.assault?.restart(); const b = this.battle as unknown as { tickets: [number, number]; time: number; over: unknown }; b.tickets[0] = b.tickets[1] = this.battle.rules.tickets; b.time = 0; b.over = null; this.plan.flags.forEach((f, i) => { const p = this.battle.points[i]; p.owner = homeOf(f.side); p.hold = p.owner < 0 ? 0 : p.owner ? 1 : -1; p.men = [0, 0]; p.contested = false; p.push = -1; }); for (const h of this.hulls) { if (h.crew) this.leaveHull(h.crew); h.v.reset(); h.idle = 0; h.by = 0; h.yours = h.stuck = false; h.not = null; h.riders = []; h.shut = h.rest = 0; } this.boards.clear(); this.lifts.clear(); for (const b of this.bots) { b.ride = null; b.seat = 0; } for (const s of this.squads) s.order = s.via = null; this.pals.forget(); this.lore?.forget(); for (const f of this.fighters) f.kills = f.deaths = f.flags = f.points = 0; for (const m of this.bots) if (!m.out) this.put(m, this.campSpot(m.team)); this.think = 0; this.events.emit('again', {}); }
  // ---- one step
  step(dt: number) {
    if (this.still) return; this.time += dt; const here: Presence[] = []; for (const f of this.fighters) if (!f.down && !f.out) here.push({ id: f.id, team: f.team, x: f.pos.x, z: f.pos.z, y: f.pos.y }); this.battle.step(dt, here); this.barrage?.fixed(dt); this.assault?.fixed(dt); this.lore?.step(dt); this.net.forget(dt); if ((this.think -= dt) <= 0) { this.think = 4; this.command(0); this.command(1); for (const s of this.squads) for (const m of s.men) if (!m.down && !m.out) this.sense.share(m.id, s.men.filter((q) => q !== m && !q.down && !q.out).map((q) => q.id), 30); }
    this.tanks(dt); this.agents.length = 0; for (const b of this.bots) if (!b.down && !b.out && !b.ride) this.agents.push(b.a); const tick = Math.round(this.time * 60); for (const b of this.bots) { if (b.out) continue; if (b.down) { if (this.battle.over) continue; if ((b.down -= dt) <= 0) this.rise(b); continue; } if (!b.gun.loading) this.loads.delete(b); if (this.time - b.hurtAt > 9 && b.hp < 100) b.hp = Math.min(100, b.hp + dt * 5); b.a.lame = b.lame * (b.wound?.leg ? 1 : 0.5); if (b.ride) { b.loud = Math.max(0, b.loud - dt); continue; } if ((tick + b.id * 5) % 13 === 0) b.brain!.think(); b.brain!.act(dt); b.a.step(dt, this.agents); if (b.a.lost > 18 && (tick + b.id) % 60 === 0) this.free(b); this.feel(b); }
    for (const h of this.hulls) { const f = h.crew ?? (h.you ? this.you : null); if (!f || gone(h) || Math.abs(h.v.tank.speed) < 1.2) continue; for (const q of this.fighters) if (!q.down && !q.out && !q.ride && (q.team !== f.team || f.you) && h.v.tank.runsOver(q.pos)) { const w = h.v.tank.body.linvel(); this.hurt(q.hit, 999, { by: f.hit.id, arm: `Run over by a ${h.v.def.name}`, at: null, push: { x: w.x * 0.7, y: 0.4, z: w.z * 0.7 } }); } }
    this.room.tick(); this.shouts.tick(); const y = this.you; if (y && !y.down) { if (this.time - y.hurtAt > 7 && y.hp < 100) y.hp = Math.min(100, y.hp + dt * 9); y.loud = Math.max(0, y.loud - dt * 1.6); }
  }
  /** Where he is and what can be hit, for the bullets and for everyone's eyes. */
  /** How well each side blends in. */ get camo(): readonly [number, number] { return this.plan.camo ?? SMOCKS; }
  private feel(b: Bot) { const p = b.a.body, m = b.man, o = p.pos; if (m?.posed && Math.abs(o.x - m.at.x) + Math.abs(o.y - m.at.y) + Math.abs(o.z - m.at.z) < 1.5) { b.hit.pos = { ...o }; b.hit.parts = m.hitParts(o.x - m.at.x, o.y - m.at.y, o.z - m.at.z); } else Hitboxes.pose(b.hit, o, b.a.yaw, p.stance); this.sense.set({ id: b.id, team: b.team, pos: o, eye: p.eyePos(), vel: p.vel, yaw: b.a.yaw, stance: p.stance, alive: true, camo: this.camo[b.team], loud: clamp01(b.loud) }); }
}
