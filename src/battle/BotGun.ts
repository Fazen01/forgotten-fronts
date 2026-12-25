import type { Rng } from '../core/Rng';
import { gunClip } from '../weapons/clips';
import type { WeaponDef } from '../weapons/defs';
/** Metres at which it is worth shooting with it, and how well a bot shoots with it compared to a rifle. */
const USE: Record<WeaponDef['kind'], { reach: number; err: number }> = { rifle: { reach: 135, err: 1 }, smg: { reach: 62, err: 1.7 }, lmg: { reach: 150, err: 1.15 }, at: { reach: 190, err: 1 }, pistol: { reach: 30, err: 1.9 }, tube: { reach: 46, err: 0.85 } };
/** A bot's weapon: the same magazine, rate of fire and reloading time as yours, but bursts and pauses come from the bot. */
export class BotGun {
  rounds: number; /** Magazines he can still take out; only the tubes against tanks run out. */ spare = Infinity; cool = 0; load = 0; private left = 0; private rest = 0; /** Shots in this burst. */ run = 0; readonly reach: number; readonly err: number; private cycle: number; private change: number;
  constructor(readonly def: WeaponDef) { const u = USE[def.kind]; this.rounds = def.mag; if (def.kind === 'tube') this.spare = def.reserve; this.reach = def.scope ? 215 : u.reach; this.err = def.scope ? 0.42 : def.mode === 'semi' && def.kind === 'rifle' ? 1.1 : u.err; this.cycle = def.mode === 'bolt' ? gunClip(def, 'cycle').dur : 0; this.change = def.load === 'single' ? gunClip(def, 'open').dur + gunClip(def, 'one').dur * def.mag + gunClip(def, 'close').dur : gunClip(def, 'loadEmpty').dur; }
  get loading() { return this.load > 0; }
  reload() { if (this.load <= 0 && this.rounds < this.def.mag && this.spare > 0) { this.load = this.change; this.left = 0; return true; } return false; }
  /** Nothing left to fire, now or later. */ get dry() { return !this.rounds && this.spare <= 0 && this.load <= 0; }
  fresh() { this.rounds = this.def.mag; if (this.def.kind === 'tube') this.spare = this.def.reserve; this.cool = this.load = this.left = this.rest = this.run = 0; }
  step(dt: number) { this.cool = Math.max(-dt, this.cool - dt); this.rest -= dt; if (this.load > 0 && (this.load -= dt) <= 0) { this.load = 0; this.rounds = this.def.mag; this.spare--; } }
  /** The finger is on the trigger. True = a shot leaves now. d = metres to the target. */
  pull(d: number, r: Rng) {
    if (this.load > 0 || this.cool > 0 || this.rest > 0) return false; if (!this.rounds) { this.reload(); return false; } const m = this.def.mode, far = Math.min(1, d / 120);
    if (m === 'auto') { if (!this.left) { this.left = this.def.kind === 'lmg' ? r.int(4, 9) : r.int(4, Math.round(12 - 8 * Math.min(1, d / 45))); this.run = 0; } this.left--; this.cool += 60 / this.def.rpm; if (!this.left) this.rest = r.range(0.3, 0.75) + far * 0.5; }
    else if (m === 'bolt') { this.cool = this.cycle + 0.2; this.rest = this.cool + r.range(0.1, 0.55) + far * r.range(0.3, 1.1) + (this.def.scope ? 0.9 : 0); this.run = 0; }
    else { this.cool = 60 / this.def.rpm; this.rest = this.cool + r.range(0.12, 0.45) + far * 0.6 + (this.def.kind === 'at' ? 0.5 : 0); this.run = Math.min(3, this.run); }
    this.rounds--; this.run++; return true;
  }
}
