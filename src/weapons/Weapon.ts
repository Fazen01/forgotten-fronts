import { approach, clamp01, damp, DEG } from '../core/math';
import { Rng } from '../core/Rng';
import { gunClip, mineClip, throwClip, type Clip, type ClipName } from './clips';
import type { ThrowItem, WeaponDef } from './defs';
export type Stance = 'stand' | 'crouch' | 'prone';
/** Everything around the shooter that matters for handling. */
export interface Situation { trigger: boolean; aim: boolean; reload: boolean; melee?: boolean; /** Running, climbing or falling: cannot shoot. */ blocked: boolean; speed: number; stance: Stance; grounded: boolean; /** The gun lies on something solid. */ rested: boolean; /** Holding the breath to steady the sights. */ steady?: boolean }
export type Ev = { type: 'fire'; spread: number } | { type: 'sound'; name: string } | { type: 'eject' } | { type: 'dropclip' } | { type: 'empty' } | { type: 'needrest' } | { type: 'hit' } | { type: 'throw'; item: ThrowItem; fuse: number; lob: boolean } | { type: 'swap' } | { type: 'boom'; item: ThrowItem };
export interface Act { name: string; clip: Clip; t: number }
/** Runs a movement and reports what happened during this step. */
function advance(a: Act, dt: number, on: (k: Clip['ev'][number]) => void) { const t0 = a.t; a.t += dt; for (const e of a.clip.ev) if (e[0] >= t0 && e[0] < a.t) on(e); return a.t >= a.clip.dur; }
/** Kick of a shot: part of it settles back by itself, part of it stays and has to be pulled down with the mouse. */
export class Recoil {
  pitch = 0; yaw = 0; roll = 0; private vp = 0; private vy = 0; private vr = 0; private climb = { yaw: 0, pitch: 0 };
  hit(up: number, side: number, climb: number) { const k = 1 - climb; this.vp += up * k * 34; this.vy += side * k * 30; this.vr += side * 26; this.climb.pitch += up * climb; this.climb.yaw += side * climb; }
  /** Moves the springs and gives the lasting part for this frame, radians. */
  frame(dt: number) { for (let n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n, i = 0; i < n; i++) { this.vp += (-this.pitch * 190 - this.vp * 22) * h; this.vy += (-this.yaw * 170 - this.vy * 20) * h; this.vr += (-this.roll * 260 - this.vr * 17) * h; this.pitch += this.vp * h; this.yaw += this.vy * h; this.roll += this.vr * h; } const f = 1 - Math.exp(-24 * dt), o = { yaw: this.climb.yaw * f, pitch: this.climb.pitch * f }; this.climb.yaw -= o.yaw; this.climb.pitch -= o.pitch; return o; }
}
/** One gun: ammunition, rate of fire, working the action, reloading step by step, aiming and recoil. */
export class Weapon {
  rounds: number; reserve: number; cool = 0; aim = 0; heat = 0; act: Act | null = null; /** An empty case still sits in the chamber. */ spent = false; readonly recoil = new Recoil(); shots = 0; /** Shots in this burst. */ private burst = 0; private held = false; private wantFire = false; private stop = false; private sinceShot = 9; private rng: Rng; private time = 0; private noRest = 0; breath = 1;
  constructor(readonly def: WeaponDef, seed = 11) { this.rounds = def.mag; this.reserve = def.reserve; this.rng = new Rng(seed); }
  get reloading() { return !!this.act && /^(load|loadEmpty|open|one|close)$/.test(this.act.name); }
  get busy() { return !!this.act && this.act.name !== 'cycle'; }
  play(n: ClipName) { this.act = { name: n, clip: gunClip(this.def, n), t: 0 }; }
  /** Error of the next shot in radians. */
  spread(o: Pick<Situation, 'speed' | 'stance' | 'grounded' | 'rested'>) { const s = (o.stance === 'prone' ? 0.5 : o.stance === 'crouch' ? 0.75 : 1) * (o.rested ? 0.45 : 1), a = this.aim; return (this.def.hip * (1 - a) * s + this.def.ads * (a > 0.5 ? s : 1) + this.heat * (o.rested ? 0.18 : 0.4) + (o.speed / 5.9) * (1.7 - a * 0.7) + (o.grounded ? 0 : 3)) * DEG * 0.5; }
  /** Slow wander of the sights, radians. */
  sway(o: Pick<Situation, 'stance' | 'rested' | 'steady' | 'speed'>) { const t = this.time, heavy = this.def.kind === 'lmg' ? 1.35 : this.def.kind === 'pistol' ? 1.25 : 1, k = (o.rested ? 0.12 : o.stance === 'prone' ? 0.3 : o.stance === 'crouch' ? 0.62 : 1) * heavy * (o.steady && this.breath > 0 ? 0.16 : 1) * (1 + o.speed * 0.35) * 0.3 * DEG * this.aim; return { yaw: k * (Math.sin(t * 0.83) * 0.6 + Math.sin(t * 1.9 + 1.3) * 0.28 + Math.sin(t * 4.3) * 0.06), pitch: k * (Math.sin(t * 1.24 + 0.6) * 0.75 + Math.sin(t * 2.7) * 0.2 + Math.cos(t * 5.1) * 0.05) }; }
  step(dt: number, i: Situation): Ev[] {
    const out: Ev[] = [], d = this.def; this.time += dt; this.sinceShot += dt; this.noRest -= dt; this.heat = damp(this.heat, 0, 4.2, dt); if (this.cool > 0) this.cool -= dt; this.breath = clamp01(this.breath + (i.steady && this.aim > 0.5 ? -dt / 6 : dt / 4));
    const fresh = i.trigger && !this.held; this.held = i.trigger; const ready = !d.heavy || i.rested; if (fresh && this.reloading) this.stop = true;
    this.aim = approach(this.aim, i.aim && !i.blocked && ready && !(this.busy && this.act!.name !== 'draw') ? 1 : 0, dt / d.aimTime);
    if (this.act) { const a = this.act, end = advance(a, dt, (e) => { if (e[1] === 'sound') out.push({ type: 'sound', name: e[2]! }); else if (e[1] === 'eject') { if (this.spent) out.push({ type: 'eject' }); this.spent = false; } else if (e[1] === 'ammo') this.fill(a.name); else if (e[1] === 'spill') { for (let k = this.rounds; k < d.mag; k++) out.push({ type: 'eject' }); } else if (e[1] === 'dropclip') out.push({ type: 'dropclip' }); else if (e[1] === 'hit') out.push({ type: 'hit' }); }); if (end) { this.act = null; this.next(a.name); } }
    if (i.blocked) { this.wantFire = false; return out; } const act = this.act;
    if (i.melee && (!act || act.name === 'cycle') && !i.rested) { this.play('melee'); return out; }
    if (!act) {
      if (i.reload && this.rounds < d.mag && this.reserve > 0) { this.startReload(); return out; }
      if (d.mode === 'bolt' && this.spent && this.rounds > 0 && this.sinceShot > 0.1) { this.play('cycle'); this.wantFire = false; return out; }
      if (d.mag === 1 && !this.rounds && this.reserve > 0 && this.sinceShot > (d.load === 'tube' ? 0.75 : 0.28)) { this.startReload(); return out; }
      if (fresh) this.wantFire = true; else if (!i.trigger && d.mode === 'auto') this.wantFire = false; const pull = d.mode === 'auto' ? i.trigger : this.wantFire; if (!pull || this.cool > 0) return out;
      if (!ready) { this.wantFire = false; if (this.noRest <= 0) { this.noRest = 1; out.push({ type: 'needrest' }); } return out; }
      if (!this.rounds) { if (fresh || this.wantFire) { this.wantFire = false; out.push({ type: 'empty' }); if (this.reserve > 0) this.startReload(); } return out; }
      this.shoot(i, out);
    } else if (act.name === 'cycle' && fresh && act.t > act.clip.dur - 0.35) this.wantFire = true; // a click just before the bolt is home still counts
    return out;
  }
  private shoot(i: Situation, out: Ev[]) {
    const d = this.def; this.wantFire = false; this.rounds--; this.shots++; this.burst = this.sinceShot > 0.3 ? 1 : this.burst + 1; this.cool = Math.max(-1 / 60, this.cool) + 60 / d.rpm; this.sinceShot = 0; out.push({ type: 'fire', spread: this.spread(i) }); if (d.mode === 'bolt' || d.load === 'breech') this.spent = true; else if (d.load !== 'tube' && d.load !== 'break') out.push({ type: 'eject' }); if (d.load === 'block' && d.mode !== 'bolt' && !this.rounds) out.push({ type: 'dropclip' }, { type: 'sound', name: 'ping' });
    const k = d.kick * DEG * (i.stance === 'prone' ? 0.72 : i.stance === 'crouch' ? 0.88 : 1) * (i.rested ? (d.kind === 'at' ? 0.8 : 0.42) : 1) * (1.12 - 0.12 * this.aim) * (d.kind === 'smg' ? 1 + 0.3 * Math.min(1, this.heat / 0.7) : d.kind === 'lmg' && !i.rested && i.stance !== 'prone' ? 1 + (i.stance === 'crouch' ? 0.5 : 1) * Math.min(1, Math.max(0, this.burst - 5) / 10) : 1) /* long bursts climb more and more, short ones stay on the target; a machine gun held up by nothing but the arms gets away from you after five shots */, a = d.mode === 'auto'; this.heat = Math.min(2.4, this.heat + d.kick * (a ? 0.55 : 0.3)); this.recoil.hit(k * this.rng.range(0.85, 1.15), this.rng.gauss(d.side * DEG * 0.6) * (i.rested ? 0.45 : 1) + (a ? 0.12 * k : 0.05 * k), d.climb);
  }
  /** Nothing left for it at all. */ get dry() { return !this.rounds && this.reserve <= 0; }
  startReload() { if (this.busy || this.rounds >= this.def.mag || this.reserve <= 0) return false; const l = this.def.load; this.stop = false; if (l === 'single' || (l === 'clip' && (this.def.mag - this.rounds < 5 || this.reserve < 5))) this.play('open'); else this.play(this.rounds || (l === 'clip' && this.def.mag > 5 && this.reserve < 10) ? 'load' : 'loadEmpty'); return true; }
  private fill(name: string) { if (name === 'one') { this.rounds++; this.reserve--; return; } const n = Math.min(this.def.mag - this.rounds, this.reserve, this.def.load === 'clip' ? 5 : 999); this.rounds += n; this.reserve -= n; }
  private next(name: string) { if (name === 'open' || name === 'one') this.play(!this.stop && this.rounds < this.def.mag && this.reserve > 0 ? 'one' : 'close'); }
}
/** Grenades, bottles and charges: draw, prepare, hold, throw. */
export class Thrower {
  act: Act | null = null; primed = false; burning = 0; count: number; private queued = false; private lob = false; private readonly big: boolean;
  constructor(readonly item: ThrowItem, count: number) { this.count = count; this.big = item.def.kind === 'satchel'; }
  play(n: 'draw' | 'prime' | 'held' | 'throw' | 'lob' | 'lay' | 'holster') { this.act = { name: n, clip: this.item.lay || n === 'lay' ? mineClip(n === 'draw' || n === 'holster' ? n : 'lay') : throwClip(n, this.item.ready, this.big), t: 0 }; }
  /** done: thrown, and the hand is free again. */
  step(dt: number, i: { trigger: boolean; lob: boolean; blocked: boolean }): { ev: Ev[]; done: boolean } {
    const ev: Ev[] = []; let done = false; if (i.lob) this.lob = true; if (this.burning > 0 && (this.burning -= dt) <= 0) { this.burning = 0; this.primed = false; this.act = null; this.count--; ev.push({ type: 'boom', item: this.item }); return { ev, done: true }; }
    if (this.act && this.act.name !== 'held') { const a = this.act, end = advance(a, dt, (e) => { if (e[1] === 'sound') ev.push({ type: 'sound', name: e[2] === 'light' ? this.item.light : e[2]! }); else if (e[1] === 'let') { this.count--; ev.push({ type: 'throw', item: this.item, fuse: this.burning > 0 ? this.burning : this.item.def.fuse, lob: a.name === 'lob' }); this.burning = 0; this.primed = false; } }); if (!end) return { ev, done }; this.act = null; if (a.name === 'prime') { this.primed = true; if (this.item.cook) this.burning = this.item.def.fuse; this.play('held'); } else if (a.name === 'throw' || a.name === 'lob' || a.name === 'lay') { this.lob = false; done = true; } return { ev, done }; }
    if (this.primed) { if (!i.trigger || i.lob) { this.queued = false; this.play(this.lob ? 'lob' : 'throw'); } } else if ((i.trigger || this.queued) && this.count > 0 && !i.blocked) { this.lob = false; this.play(this.item.lay ? 'lay' : 'prime'); } return { ev, done };
  }
}
