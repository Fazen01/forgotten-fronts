import { clamp01, type V3 } from '../core/math';
import { Rng } from '../core/Rng';
import { AMMO, type Ammo } from '../physics/Ballistics';
import type { Physics } from '../physics/Physics';
import { STUG, T26, T3485, VICKERS, Tank, type TankDef } from '../physics/Tank';
import { SISU, Truck, ZIS5 } from '../physics/Truck';
import type { Nation } from '../weapons/defs';
import { TRUCKS42, VEHICLES42 } from './desert';
export type Shell = 'ap' | 'he'; export type Choice = Shell | 'mg'; export type TankKind = 't26' | 'vickers' | 't34' | 'stug' | 'zis5' | 'sisu' | 'crusader' | 'valentine' | 'sherman' | 'panzer3' | 'panzer4' | 'cmp' | 'blitz';
export interface VehicleDef { id: TankKind; name: string; side: Nation; tank: TankDef; ap: Ammo; he: Ammo; mg: Ammo; /** Seconds to load. */ load: number; shells: Record<Shell, number>; belt: number; spare: number; sound: string; /** Sound of the engine. */ motor?: string; kick: number; /** Enlargement of the gun sight. */ sight: number; calibre: string; /** Takes this many times as much as the small tanks of 1940. */ tough?: number; /** A truck: no gun, but room for this many besides the driver. */ room?: number }
const CART = { ap: AMMO.gun45, he: AMMO.gun45he, mg: AMMO.coax, load: 9, shells: { ap: 1, he: 0 }, belt: 0, spare: 0, motor: 'truck', sound: 'gun45', kick: 0, sight: 1, calibre: '', room: 9 };
export const VEHICLES: Record<TankKind, VehicleDef> = {
  t26: { id: 't26', name: 'T-26', side: 'su', tank: T26, ap: AMMO.gun45, he: AMMO.gun45he, mg: AMMO.coax, load: 3.7, shells: { ap: 38, he: 28 }, belt: 63, spare: 1260, sound: 'gun45', kick: 5200, sight: 2.5, calibre: '45 mm' },
  vickers: { id: 'vickers', name: 'Vickers 6-ton', side: 'fi', tank: VICKERS, ap: AMMO.gun37, he: AMMO.gun37he, mg: AMMO.mg_fi, load: 3, shells: { ap: 36, he: 20 }, belt: 75, spare: 1200, sound: 'gun37', kick: 3600, sight: 2.5, calibre: '37 mm' },
  t34: { id: 't34', name: 'T-34-85', side: 'su', tank: T3485, ap: AMMO.gun85, he: AMMO.gun85he, mg: AMMO.coax, load: 6, shells: { ap: 24, he: 31 }, belt: 63, spare: 1890, motor: 'diesel', sound: 'gun85', kick: 12000, sight: 4, calibre: '85 mm', tough: 1.5 },
  stug: { id: 'stug', name: 'Sturmi', side: 'fi', tank: STUG, ap: AMMO.gun75, he: AMMO.gun75he, mg: AMMO.coax, load: 4.8, shells: { ap: 30, he: 24 }, belt: 63, spare: 1260, motor: 'petrol', sound: 'gun75', kick: 8500, sight: 5, calibre: '75 mm', tough: 2.4 },
  zis5: { id: 'zis5', name: 'ZIS-5 truck', side: 'su', tank: ZIS5, ...CART }, sisu: { id: 'sisu', name: 'Sisu truck', side: 'fi', tank: SISU, ...CART }, ...VEHICLES42, ...TRUCKS42,
};
export type VEv = { type: 'shot'; ammo: Ammo; mg: boolean } | { type: 'sound'; name: string } | { type: 'empty' } | { type: 'say'; text: string } | { type: 'dead'; blown: boolean };
export interface Orders { fire: boolean; pick: Choice | null; reload: boolean }
/** Millimetres of armour an ordinary rifle bullet gets through. */
const BULLET = 7, MEND = 11;
/** A tank with crew, ammunition and everything that can break on it. */
export class Vehicle {
  readonly tank: Tank; hp = 100; pick: Choice = 'ap'; /** Shell in the gun; null while loading. */ loaded: Shell | null = 'ap'; loading = 0; private next: Shell = 'ap'; store: Record<Shell, number>; mg: { rounds: number; spare: number; cool: number; reload: number }; /** Seconds the driver or gunner is out of action. */ stun = { drive: 0, gun: 0 }; fire = 0; dead = false; blown = false; deadFor = 0; mend = 0; private rng: Rng; private out: VEv[] = []; private burnt = 0;
  constructor(ph: Physics, readonly def: VehicleDef, readonly home: { x: number; y: number; z: number; yaw: number }, seed = 1) { this.tank = new (def.tank.car ? Truck : Tank)(ph, def.tank, home, home.yaw); this.tank.engineOn = false; this.tank.brake = true; this.rng = new Rng(seed * 97); this.store = { ap: def.shells.ap - 1, he: def.shells.he }; this.mg = { rounds: def.belt, spare: def.spare, cool: 0, reload: 0 }; }
  /** Back at the start, as good as new. */
  reset() { const d = this.def; Object.assign(this, { hp: 100, pick: 'ap', loaded: 'ap', loading: 0, next: 'ap', store: { ap: d.shells.ap - 1, he: d.shells.he }, mg: { rounds: d.belt, spare: d.spare, cool: 0, reload: 0 }, stun: { drive: 0, gun: 0 }, fire: 0, dead: false, blown: false, deadFor: 0, mend: 0, out: [], burnt: 0 }); const t = this.tank; t.broken = { l: false, r: false }; t.vigour = 1; t.engineOn = false; t.turretOn(true); t.put(this.home, this.home.yaw); }
  get lame() { return this.tank.broken.l || this.tank.broken.r || this.tank.vigour < 0.35; }
  get ammo() { return this.pick === 'mg' ? this.def.mg : this.def[this.loaded ?? this.next]; }
  /** One step. Orders are null when nobody sits inside. */
  step(dt: number, o: Orders | null): VEv[] {
    if (this.dead) { this.deadFor += dt; return this.flush(); } const t = this.tank, g = this.mg; this.stun.drive = Math.max(0, this.stun.drive - dt); this.stun.gun = Math.max(0, this.stun.gun - dt);
    if (this.fire > 0) { this.fire -= dt; this.burnt += dt; if (this.burnt > 1) { this.burnt -= 1; this.harm(5); } if (this.dead) return this.flush(); }
    if (this.lame && o && Math.abs(t.speed) < 0.6) { if ((this.mend += dt) >= MEND) { this.mend = 0; const tr = t.broken.l || t.broken.r; t.broken = { l: false, r: false }; t.vigour = Math.max(t.vigour, 0.6); this.out.push({ type: 'sound', name: 'hatch' }, { type: 'say', text: tr ? 'The track is back on' : 'The engine runs again' }); } } else if (!this.lame) this.mend = 0;
    if (t instanceof Truck) { if (t.crash > 5) { this.harm((t.crash - 4.5) * 6); t.crash = 0; } return this.flush(); } if (!o) return this.flush();
    if (o.pick && o.pick !== this.pick) { this.pick = o.pick; if (o.pick !== 'mg') this.want(o.pick); }
    g.cool = Math.max(-dt, g.cool - dt); if (g.reload > 0) { if ((g.reload -= dt) <= 0) { g.reload = 0; const n = Math.min(this.def.belt - g.rounds, g.spare); g.rounds += n; g.spare -= n; } } else if ((o.reload && this.pick === 'mg' && g.rounds < this.def.belt && g.spare) || (!g.rounds && g.spare)) { g.reload = 3.6; this.out.push({ type: 'sound', name: 'pan_out' }); }
    if (this.loading > 0 && !this.stun.gun) { const was = this.loading, L = this.def.load; this.loading -= dt; for (const [at, name] of [[0.9, 'breech_open'], [0.42, 'shell_in'], [0.16, 'breech_close']] as const) if (was > L * at && this.loading <= L * at) this.out.push({ type: 'sound', name }); if (this.loading <= 0) { this.loading = 0; this.loaded = this.next; this.store[this.next]--; } }
    if (!this.loaded && this.loading <= 0) this.want(this.store[this.next] > 0 ? this.next : this.next === 'ap' ? 'he' : 'ap');
    if (o.fire && !this.stun.gun) { if (this.pick === 'mg') { if (g.rounds > 0 && g.cool < 1e-6 && !g.reload) { g.rounds--; g.cool += 0.1; this.out.push({ type: 'shot', ammo: this.def.mg, mg: true }); } } else if (!this.held) { if (this.loaded) { const a = this.def[this.loaded]; this.next = this.pick; this.loaded = null; this.out.push({ type: 'shot', ammo: a, mg: false }); this.want(this.pick); } else this.out.push({ type: 'empty' }); } } this.held = o.fire; return this.flush();
  }
  private held = false;
  private flush() { const o = this.out; this.out = []; return o; }
  /** Load this kind next; a shell already in the gun is taken out again. */
  private want(s: Shell) { if (this.loaded === s || (this.loading > 0 && this.next === s)) return; if (this.store[s] <= 0) { if (!this.loaded && !this.loading) { const q = s === 'ap' ? 'he' : 'ap'; if (this.store[q] > 0) { this.next = this.pick = q; this.loading = this.def.load; } } return; } if (this.loaded) { this.store[this.loaded]++; this.loaded = null; } this.next = s; this.loading = this.def.load; }
  /** A truck was hit: only the engine and the tank mind a rifle bullet. */
  pierced(tag: string, energy: number, a: Ammo) { if (this.dead) return; const k = Math.min(9, energy / 3500), engine = tag === 'engine'; if (engine) { this.tank.vigour = Math.max(0, this.tank.vigour - 0.022 * k); if (this.tank.vigour < 0.35 && this.tank.vigour + 0.022 * k >= 0.35) this.out.push({ type: 'say', text: 'The engine has stopped' }); if (this.rng.chance(0.012 * k)) this.ignite(9); } this.harm((engine ? 1.5 : tag === 'box' ? 1.1 : 0.45) * k * (a.mass > 0.5 ? 5 : 1)); }
  /** A bullet or shell strikes the armour. */
  strike(h: { point: V3; normal: V3; tag?: string }, dir: V3, a: Ammo, speed: number): 'glance' | 'held' | 'through' {
    const r = this.tank.armorHit(h, dir, a.armorPen ?? BULLET, speed / a.v), l = this.tank.local(h.point), shell = !!a.armorPen; if (!shell) return r.ricochet ? 'glance' : 'held';
    const { gauge, shoe } = this.tank.def, low = l.y < (shoe ? 0.08 : -0.02) && Math.abs(l.x) > gauge - (shoe ?? 0.1), side = l.x < 0 ? 'l' : 'r'; if (low && this.rng.chance(a.mass > 0.5 ? 0.75 : 0.25)) this.snap(side);
    if (!r.penetrates) { if (a.mass > 0.5) this.harm(3); return r.ricochet ? 'glance' : 'held'; } const f = ({ front: 0.9, side: 1.1, rear: 1.4, top: 1.5 } as Record<string, number>)[r.face] ?? 1, big = a.mass > 0.5; this.harm(52 * Math.sqrt(a.mass) * f * (low ? 0.6 : 1) * this.rng.range(0.85, 1.2)); if (this.dead) return 'through';
    if (r.face === 'turret') { if (this.rng.chance(0.4)) { this.stun.gun = big ? 6 : 3.5; this.out.push({ type: 'say', text: 'The gunner is hit' }); } else if (big && this.rng.chance(0.12)) this.harm(200, true); }
    else if (l.z > 0.45) { this.tank.vigour = Math.max(0, this.tank.vigour - (big ? 0.45 : 0.2)); this.out.push({ type: 'say', text: this.tank.vigour < 0.35 ? 'The engine has stopped' : 'The engine is hit' }); if (this.rng.chance(big ? 0.4 : 0.15)) this.ignite(9); }
    else if (l.z < -0.9 && this.rng.chance(0.45)) { this.stun.drive = big ? 5 : 3; this.out.push({ type: 'say', text: 'The driver is hit' }); } else if (big && this.rng.chance(0.14)) this.harm(200, true); return 'through';
  }
  /** Explosion nearby. Big charges right against the hull are what kills tanks. */
  blast(b: { at: V3; radius: number; damage: number; kind?: string; breach?: number }) {
    if (this.dead) return; const g = this.tank.gap(b.at), l = this.tank.local(b.at); if (b.kind === 'fire') { if (g < 0.7) { this.ignite(l.z > 0.1 || l.y > 0.4 ? 14 : 7); } return; }
    if (b.kind === 'mine' && this.tank.overlaps(b.at)) return this.harm(1000); /* right underneath */
    if (this.def.room) { const q = clamp01(1 - g / (b.radius * 0.6)); if (q) { this.harm(b.damage * 0.62 * q); if (q > 0.6 && this.rng.chance(0.25)) this.ignite(8); } return; } const f = clamp01(1 - g / (b.radius * 0.36)); if (!f) return; const k = b.breach ?? b.damage * 0.25; this.harm(Math.min(150, k * 0.096) * f); if (this.dead) return; if (k > 80 && g < 0.9 && Math.abs(l.x) > 0.5 && l.y < 0.3 && this.rng.chance(k > 900 ? 1 : k > 250 ? 0.6 : 0.35)) this.snap(l.x < 0 ? 'l' : 'r');
  }
  private snap(s: 'l' | 'r') { if (this.tank.broken[s] || this.dead) return; this.tank.broken[s] = true; this.mend = 0; this.out.push({ type: 'sound', name: 'hit_metal' }, { type: 'say', text: `The ${s === 'l' ? 'left' : 'right'} track is broken. Stand still to mend it` }); }
  ignite(t: number) { if (this.dead) return; if (this.fire <= 0) this.out.push({ type: 'say', text: this.def.room ? 'The truck is on fire. F to get out' : 'The tank is on fire. F to get out' }); this.fire = Math.max(this.fire, t); }
  /** Take damage. rack = the ammunition inside goes off. */
  harm(d: number, rack = false) { if (this.dead) return; this.hp -= d / (this.def.tough ?? 1); if (this.hp > 0) return; this.hp = 0; this.dead = true; this.blown = !this.def.room && !this.def.tank.limit && (rack || (this.store.ap + this.store.he > 12 && this.rng.chance(0.4))); this.fire = 0; const t = this.tank; t.engineOn = false; t.brake = true; t.throttle = t.steer = 0; t.aimAt(null); if (this.blown) t.turretOn(false); this.out.push({ type: 'dead', blown: this.blown }); }
}
