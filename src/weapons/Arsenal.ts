import { NATIONS, THROWS, WEAPONS, type ClassDef, type Nation } from './defs';
import { Thrower, Weapon, type Ev, type Situation } from './Weapon';
export type Item = { kind: 'gun'; id: string; w: Weapon } | { kind: 'throw'; id: string; w: Thrower };
export interface Hands extends Situation { slot: number | null; wheel: number; grenade: boolean }
/** Everything one soldier carries, and which of it is in the hands. */
export class Arsenal {
  readonly items: Item[]; readonly cls: ClassDef; i = 0; private to: number | null = null; private back = -1; private quick = false; private drop = 0; /** Something is being put away right now. */ get changing() { return this.to !== null; }
  constructor(readonly nation: Nation, cls: string) { this.cls = NATIONS[nation].classes.find((c) => c.id === cls) ?? NATIONS[nation].classes[0]; this.items = [...this.cls.guns.map((id, k): Item => ({ kind: 'gun', id, w: new Weapon(WEAPONS[id], 11 + k) })), ...this.cls.throws.map(([id, n]): Item => ({ kind: 'throw', id, w: new Thrower(THROWS[id], n) }))]; this.items[0].w.play('draw'); }
  get cur() { return this.items[this.i]; }
  get gun() { const c = this.cur; return c.kind === 'gun' ? c.w : null; }
  /** Fills the pouches again. False if nothing was missing. */
  refill() { let any = false; this.items.forEach((c, k) => { if (c.kind === 'gun') { if (c.w.reserve < c.w.def.reserve) { c.w.reserve = c.w.def.reserve; any = true; } } else { const n = this.cls.throws[k - this.cls.guns.length][1]; if (c.w.count < n) { c.w.count = n; any = true; } } }); return any; }
  /** Guns with room for at least one more magazine. */
  private get hungry() { return this.items.flatMap((c) => (c.kind === 'gun' && c.w.def.load !== 'tube' && c.w.reserve + c.w.def.mag <= c.w.def.reserve ? [c.w] : [])); }
  /** Could a fallen soldier's ammunition be of use? */
  get wants() { return this.hungry.length > 0; }
  /** What one finds on a fallen soldier: about a quarter of what one carries, in whole magazines or clips. */
  scavenge() { return this.hungry.map((w) => { const { mag, reserve, name } = w.def, one = Math.min(mag, reserve), n = Math.min(reserve - w.reserve, Math.ceil((reserve * 0.25) / one) * one); w.reserve += n; return { name, n }; }); }
  /** Room for one more of this in the pouches? */
  lacks(id: string) { const k = this.items.findIndex((c) => c.id === id), c = this.items[k]; return c?.kind === 'throw' && c.w.count < this.cls.throws[k - this.cls.guns.length][1] ? c.w : null; }
  private usable(k: number) { const c = this.items[k]; return !!c && (c.kind === 'gun' ? c.w.def.load !== 'tube' || !c.w.dry : c.w.count > 0); }
  select(k: number) { if (k === this.i || this.to !== null || !this.usable(k)) return false; const c = this.cur; if (c.kind === 'throw' && (c.w.primed || /prime|throw|lob|lay/.test(c.w.act?.name ?? ''))) return false; this.to = k; c.w.play('holster'); return true; }
  step(dt: number, h: Hands): Ev[] {
    const ev: Ev[] = [], c = this.cur;
    if (this.to !== null) { const a = c.w.act; if (c.kind === 'gun') { ev.push(...c.w.step(dt, { ...h, trigger: false, aim: false, reload: false, melee: false })); } else ev.push(...c.w.step(dt, { trigger: false, lob: false, blocked: true }).ev); if (!c.w.act || c.w.act !== a || a?.name !== 'holster') { c.w.act = null; this.i = this.to; this.to = null; this.cur.w.play('draw'); ev.push({ type: 'swap' }); } return ev; }
    if (h.slot !== null && this.items[h.slot]) this.select(h.slot); else if (h.wheel) { for (let k = 1; k <= this.items.length; k++) { const n = (this.i + h.wheel * k + this.items.length * 8) % this.items.length; if (this.usable(n)) { this.select(n); break; } } } else if (h.grenade && c.kind === 'gun') { const g = this.items.findIndex((q, k) => q.kind === 'throw' && !q.w.item.lay && this.usable(k)), was = this.i; if (g >= 0 && this.select(g)) { this.back = was; this.quick = true; } }
    if (this.to !== null) return ev;
    if (c.kind === 'gun') { ev.push(...c.w.step(dt, h)); if (c.w.def.load === 'tube' && c.w.dry && !c.w.act && (this.drop += dt) > 0.7) this.select(this.items.findIndex((q) => q.kind === 'gun' && !q.w.dry)); return ev; } this.drop = 0;
    const r = c.w.step(dt, { trigger: h.trigger || (this.quick && !c.w.primed), lob: h.aim, blocked: h.blocked && !c.w.primed }); ev.push(...r.ev); if (r.done) { const b = this.back >= 0 ? this.back : 0; this.back = -1; if (this.quick || c.w.count <= 0) { this.quick = false; this.i = b; this.cur.w.play('draw'); ev.push({ type: 'swap' }); } else c.w.play('draw'); } return ev;
  }
}
