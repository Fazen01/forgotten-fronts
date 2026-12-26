import { dist, wrapAngle, yawOf, type V3 } from '../core/math';
import { STANCE, type Stance } from '../physics/Character';
import type { Contact } from '../ai/Perception';
import { THROWS } from '../weapons/defs';
import type { Bot } from './Bot';
import type { War } from './War';
import type { Point } from './rules';
export type Mode = 'go' | 'fight' | 'hide' | 'hold' | 'flee' | 'stalk' | 'board';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
/** How long he settles his aim, and how wide a rifle in good hands shoots, in radians. */
const SETTLE = 0.85, WIDE = 0.0088;
/** The mind of one soldier: where to go, when to stop and fight, when to keep his head down. It only knows what he has seen or heard. */
export class Brain {
  mode: Mode = 'go'; /** Walking first to a place beside the flag (0) or to the flag itself (1). */ leg = 1; goal: V3 | null = null; target = -1; /** Seconds he has had the target in his sights. */ sight = 0; c: Contact | null = null; protected until = 0; protected dash = 0; protected ready = 0; protected duck = 0; protected poseAt = 0; protected pinned: Stance = 'stand'; protected nextThrow = 6; protected look = 0; protected pin = false; protected lost = 0; protected wind: { at: V3; id: Bot['throws'][number]; t: number } | null = null; protected ex = 0; protected ey = 0; protected moved = 0; protected stood: V3 = { x: 0, y: 0, z: 0 }; protected stall = 0; protected eyeing: V3 | null = null; protected outOfSight = 0;
  constructor(protected b: Bot, protected w: War) {}
  /** For the soldiers who listen: somebody told him, or he heard it. */ hear(_at: V3, _id: number, _told: boolean) {} spotted(_id: number) {}
  fresh() { this.mode = 'go'; this.goal = null; this.target = -1; this.c = null; this.sight = this.dash = this.duck = this.until = this.stall = 0; this.wind = null; this.leave(); this.leg = this.hop = 0; this.b.aiming = false; this.b.scare = 0; const a = this.b.a; a.halt(); a.lookAt(null); a.stance = 'stand'; a.sprint = false; a.pace = 1; this.nextThrow = this.w.time + this.w.rng.range(4, 12); }
  /** New orders from the squad. */
  ordered() { this.leg = this.hop = 0; this.goal = null; if (this.mode === 'hold') this.mode = 'go'; }
  /** Which stop of the squad's route he walks to. */ protected hop = 0;
  /** On the way round: over a spot beside the flag, or stop by stop along a route the map lays down. */
  protected detour(o: Point) {
    const { b, w } = this, a = b.a, r = w.rng, p = b.pos, l = w.trailOf(b, this.hop > 0); if (!l) { if (this.hop) { this.leg = 1; this.hop = 0; this.goal = null; return; } const via = w.viaOf(b); if (!via || flat(p, o) < 48 || flat(p, via) < 9) { this.leg = 1; this.goal = null; } else if (!this.goal || a.failed) { const k = w.nav.nearest({ x: via.x + r.range(-6, 6), y: via.y, z: via.z + r.range(-6, 6) }, 8); if (k < 0) this.leg = 1; else this.go(w.nav.point(k), true); } return; }
    let to = l[this.hop]; const on = () => { this.goal = null; to = l[++this.hop]; }; if (to && flat(p, to) < 5 && Math.abs(p.y - to.y) < 3.5) on(); if (!this.goal || a.failed) while (to && l[this.hop + 1] && flat(p, l[this.hop + 1]) < flat(to, l[this.hop + 1])) on(); // whoever fought his way past a stop does not go back to it
    if (!to || flat(p, o) < 24 || (this.goal && a.failed)) { this.leg = 1; this.goal = null; return; } if (!this.goal) { const k = w.nav.nearest({ x: to.x + r.range(-1.6, 1.6), y: to.y, z: to.z + r.range(-1.6, 1.6) }, 6); if (k < 0) this.leg = 1; else this.go(w.nav.point(k), true); }
  }
  protected leave() { const c = this.b.cover; if (c && c.taken === this.b.id) c.taken = 0; this.b.cover = null; }
  protected go(p: V3, sprint = false) { const a = this.b.a; a.sprint = sprint; if (this.goal && dist(this.goal, p) < 0.6 && (!a.arrived || flat(a.body.pos, p) < 1.2)) return; this.goal = { ...p }; a.moveTo(p, { danger: 0.7 + this.b.skill, surface: 0.5 + (this.b.id % 5) * 0.2 }); }
  protected stop() { this.goal = null; this.b.a.halt(); }
  /** You want his place, or he stands in your view: he gives it up and finds himself another one. */
  makeRoom() { if (this.wind || this.mode === 'flee' || this.mode === 'board') return; this.leave(); this.goal = null; if (this.mode !== 'go') this.mode = 'go'; this.leg = 1; }
  /** A bullet went past, or something blew up near him. */
  startle(from: V3, k: number) { const { b, w } = this; b.scare = Math.min(2.6, b.scare + k / b.skill); b.from = { ...from }; if (this.mode === 'hold' || (this.mode === 'go' && !this.c)) { this.eyeing = { x: from.x, y: from.y + 1.2, z: from.z }; this.look = w.time + 1.6; } }
  protected get duty() { const o = this.w.orderOf(this.b); return !!o && flat(this.b.pos, o) < o.r && (o.owner !== this.b.team || o.contested); }
  /** Several times a second. */
  think() {
    const { b, w } = this, a = b.a, p = b.pos, now = w.time, r = w.rng; if (this.wind) return; const run = this.peril(p); if (run) { this.leave(); this.mode = 'flee'; this.until = now + 1.7; a.stance = 'stand'; a.pace = 1; a.lookAt(null); this.go(run, true); return; } if (this.mode === 'flee') { if (now < this.until && !a.arrived) return; this.mode = 'go'; this.goal = null; }
    if (this.mode === 'board') { if (this.aboard(p)) return; this.mode = 'go'; this.goal = null; }
    this.choose(now); const c = this.c, tank = c ? w.hullOf(c.id) : null, d = c ? dist(c.last, p) : 1e9; if (b.tube) w.wield(b, tank && d < 85 && !b.tube.dry ? b.tube : b.main); const gun = b.gun, seen = !!c?.visible, reach = tank ? (gun.def.kind === 'tube' ? gun.reach : gun.def.ammo.armorPen ? 200 : 0) : gun.reach, near = seen && d < reach;
    // stuck behind something for a while: forget about it and think again
    if (flat(p, this.stood) > 0.5) { this.stood = { ...p }; this.stall = 0; } else if (!a.arrived || a.waiting) { if ((this.stall += 0.22) > 5) { this.stall = 0; this.leave(); this.goal = null; a.halt(); this.leg = 1; this.mode = 'go'; } }
    if (tank && b.cls === 'at' && this.stalk(tank.v.tank.body.translation(), d, now)) return; if (this.mode === 'stalk') { this.mode = 'go'; this.goal = null; }
    if (tank && !reach && seen && d < 75 && this.mode !== 'hide' && !this.duty) { b.from = { ...c!.last }; b.scare = Math.max(b.scare, 1); }
    if (b.scare > 0.85 && this.mode !== 'hide' && now > this.dash) return this.hide(now);
    if (this.mode === 'hide') { if (b.cover && a.arrived) { a.stance = 'crouch'; if (this.eyeing || c) a.lookAt(c ? c.last : this.eyeing); } else if (b.cover && now > this.until + 3) this.leave(); if (now < this.until || b.scare > 0.7) return; this.mode = near ? 'fight' : 'go'; this.goal = null; this.until = now + r.range(4, 8); if (!near) this.leave(); }
    if (this.tryThrow(now, d)) return;
    if (near && now > this.dash && this.mode !== 'fight') this.engage(now, d); if (this.mode === 'fight') { if (this.battle(now, d, near)) return; }
    if (!c && gun.rounds < gun.def.mag * 0.5 && !gun.loading) w.reload(b);
    this.advance(now, near, d);
  }
  /** On the way to a tank or a truck. False = that is off. */
  protected aboard(p: V3) { const { b, w } = this, a = b.a; const h = w.boarding(b); if (h) { const q = h.v.tank.body.translation(); a.stance = 'stand'; const c = h.v.def.room ? h.v.tank.world({ x: h.v.tank.local(p).x > 0 ? 1.9 : -1.9, y: 0, z: h.crew || h.you ? 1.8 : -0.4 }) : { x: q.x + (p.x > q.x ? 2.3 : -2.3), y: q.y, z: q.z }; const k = w.nav.nearest(c, 8); a.lookAt(null); if (k >= 0) { this.go(w.nav.point(k), true); return true; } w.decline(b, h); } return false; }
  /** Grenades at his feet, and tanks that are about to drive over him. */
  protected peril(p: V3): V3 | null {
    const { w, b } = this, away = (q: V3, r: number) => { let x = p.x - q.x, z = p.z - q.z; const l = Math.hypot(x, z); if (l < 0.3) { x = Math.cos(b.id * 2.4); z = Math.sin(b.id * 2.4); } else { x /= l; z /= l; } for (const t of [0, 0.7, -0.7, 1.4, -1.4]) { const c = Math.cos(t), s = Math.sin(t), k = w.nav.nearest({ x: p.x + (x * c - z * s) * r, y: p.y, z: p.z + (z * c + x * s) * r }, 3); if (k >= 0) return w.nav.point(k); } return null; };
    const sh = w.barrage?.over(p); if (sh && w.barrage!.heard(sh, b.id) && !w.barrage!.roofed(p)) return w.barrage!.roof(p, sh) ?? away(sh, Math.max(4, sh.r + 4 - Math.hypot(p.x - sh.x, p.z - sh.z)));
    for (const g of w.throws.live) { if (g.def.kind === 'fire') continue; const q = g.body.translation(), d = Math.hypot(q.x - p.x, q.z - p.z); if (d < g.def.radius * 0.75 && Math.abs(q.y - p.y) < 2.5 && (g.owner === b.hit.id || (g.nr * 7 + b.id * 13) % 10 < 7)) { const v = g.body.linvel(); if (Math.hypot(v.x, v.y, v.z) < 6) { w.shouts.say(b, 'nade'); return away(q, 9); } } } // seen once it lies there, and three in ten never notice (your own you know about)
    for (const h of w.hulls) { if (h.v.dead) continue; const t = h.v.tank, v = t.speed; if (Math.abs(v) < 0.8) continue; const l = t.local({ x: p.x, y: p.y + 0.8, z: p.z }), ahead = -l.z * Math.sign(v); if (ahead > -1 && ahead < 4 + Math.abs(v) * 1.3 && Math.abs(l.x) < 2.1) { const side = l.x < 0 ? -1 : 1, q = t.world({ x: side * 4.4, y: 0, z: l.z - Math.sign(v) * 1.5 }), k = w.nav.nearest(q, 4); if (k >= 0) return w.nav.point(k); } } return null;
  }
  /** The enemy that matters most right now. */
  protected choose(now: number) {
    const { b, w } = this, p = b.pos; let best: Contact | null = null, bs = -1e9; for (const c of w.sense.contacts(b.id).values()) { if (c.awareness < 1 || c.age > 7) continue; const u = w.sense.units.get(c.id); if (!u?.alive) continue; const d = dist(c.last, p), h = w.hullOf(c.id), s = (c.visible ? 55 : 0) - d * (b.gun.reach < 100 ? 0.9 : 0.4) - c.age * 9 + (c.id === this.target ? 14 : 0) + (h ? (b.cls === 'at' ? 60 : -45) : 0) + (flat(c.last, b.from) < 4 && b.scare > 0 ? 18 : 0); if (s > bs) { bs = s; best = c; } }
    if ((best?.id ?? -1) !== this.target) { this.target = best?.id ?? -1; this.sight = 0; if (best) { const you = best.id === w.you?.id; this.ready = now + w.rng.range(0.22, 0.55) * (you ? w.level.react : 1) / b.skill; } } this.c = best; if (best && !best.visible && !this.lost) this.lost = now; else if (best?.visible) this.lost = 0;
  }
  protected hide(now: number) { const { b, w } = this, a = b.a, r = w.rng; this.mode = 'hide'; this.until = now + r.range(1, 2.4); if (b.cover && !b.cover.gone && a.arrived) { a.stance = 'crouch'; return; } this.leave(); const k = w.cover.find(b.pos, b.from, this.duty ? 7 : 11, b.id, w.orderOf(b) ? { ...b.pos, x: w.orderOf(b)!.x, z: w.orderOf(b)!.z } : undefined); if (k && Math.abs(k.pos.y - b.pos.y) < 1.6) { this.take(k, true); return; } const far = flat(b.pos, b.from) > 30; this.stop(); a.stance = far ? 'prone' : 'crouch'; }
  protected take(k: NonNullable<Bot['cover']>, hurry: boolean) { const { b } = this; this.leave(); b.cover = k; k.taken = b.id; b.a.stance = 'stand'; b.a.pace = 1; this.go(k.pos, hurry); }
  protected engage(now: number, d: number) {
    const { b, w } = this, r = w.rng, k = b.gun.def.kind, steady = k === 'lmg' || k === 'at' || !!b.gun.def.scope; this.mode = 'fight'; this.until = now + r.range(4, 9) * (steady ? 1.9 : 1) * (this.leg === 1 && this.goalIsPost ? 1.5 : 1); this.poseAt = 0; if (b.cover && b.a.arrived) return;
    const spot = d > 13 ? w.cover.find(b.pos, this.c!.last, this.duty ? 5 : steady ? 10 : 7, b.id) : null; if (spot && Math.abs(spot.pos.y - b.pos.y) < 1.2) this.take(spot, flat(spot.pos, b.pos) > 4); else { this.stop(); if (d < 22 && k === 'smg' && !this.duty) this.strafe(); }
  }
  protected strafe() { const { b, w } = this, c = this.c!, x = c.last.x - b.pos.x, z = c.last.z - b.pos.z, l = Math.hypot(x, z) || 1, s = w.rng.chance(0.5) ? 1 : -1, k = w.nav.nearest({ x: b.pos.x + (-z / l) * s * 3.4 + (x / l) * 1.5, y: b.pos.y, z: b.pos.z + (x / l) * s * 3.4 + (z / l) * 1.5 }, 3); if (k >= 0) { b.a.pace = 0.8; this.go(w.nav.point(k)); } }
  protected get goalIsPost() { const o = this.w.orderOf(this.b); return !!o && o.owner === this.b.team; }
  /** Stand and shoot. Returns false when it is time to move on. */
  protected battle(now: number, d: number, near: boolean) {
    const { b, w } = this, a = b.a, r = w.rng, c = this.c; if (!c) { this.mode = 'go'; this.goal = null; this.leave(); return false; }
    if (now > this.until) { this.mode = 'go'; this.goal = null; this.leave(); a.stance = 'stand'; if (!this.goalIsPost || !w.at(b)) this.dash = now + r.range(1.8, 3.8); return false; }
    if (!near) { if (c.age > 3.4 || d > b.gun.reach * 1.15) { this.mode = 'go'; this.goal = null; this.leave(); return false; } }
    a.lookAt(this.point(c)); if (!a.arrived) { a.stance = 'stand'; return true; } a.sprint = false; if (now > this.poseAt || (!near && now > this.poseAt - 0.9)) { this.poseAt = now + r.range(1.3, 2.6); this.pinned = this.posture(c, d); if (!b.cover && d < 24 && b.gun.def.kind !== 'lmg' && r.chance(0.45)) this.strafe(); } a.stance = now < this.duck && this.pinned === 'stand' ? 'crouch' : this.pinned; if (b.gun.loading && this.pinned === 'stand' && b.cover) a.stance = 'crouch'; return true;
  }
  /** The lowest stance from which the enemy can still be hit. */
  protected posture(c: Contact, d: number): Stance { const { b, w } = this, k = b.gun.def.kind, low = k === 'lmg' || k === 'at' || !!b.gun.def.scope, list: Stance[] = b.cover ? ['crouch', 'stand'] : low && d > 28 ? ['prone', 'crouch', 'stand'] : d > 55 ? (b.id % 3 ? ['crouch', 'stand'] : ['prone', 'crouch', 'stand']) : d > 18 || k === 'at' ? ['crouch', 'stand'] : ['stand'], at = { x: c.last.x, y: c.last.y + 1.15, z: c.last.z }; for (const s of list) if (w.sense.open({ x: b.pos.x, y: b.pos.y + STANCE[s].eye, z: b.pos.z }, at)) return s; return w.rng.chance(0.6) ? 'stand' : 'crouch'; }
  /** Walk toward the orders, shoot at whoever turns up close by, and then keep watch at the flag. */
  protected advance(now: number, near: boolean, d: number) {
    const { b, w } = this, a = b.a, r = w.rng, o = w.orderOf(b); if (!o) { if (a.arrived) a.stance = 'crouch'; return; } const inside = flat(b.pos, o) < o.r - 1;
    if (this.mode === 'hold') { if (now > this.until || !inside || b.cover?.gone) { this.mode = 'go'; this.goal = null; this.leave(); this.leg = 1; } else { if (a.arrived) { a.stance = b.cover && now > this.look - 1.2 ? 'stand' : 'crouch'; a.sprint = false; if (now > this.look) { this.look = now + r.range(2, 5); this.eyeing = w.outlook(b, o); } a.lookAt(this.c ? this.c.last : this.eyeing); } return; } }
    if (this.leg === 0) this.detour(o);
    if (this.leg === 1) { if (!this.goal || a.failed) { const s = w.postAt(b, o); if (s.cover) { this.leave(); b.cover = s.cover; s.cover.taken = b.id; } this.go(s.pos, true); } else if (a.arrived && !a.waiting) { this.mode = 'hold'; this.until = now + r.range(9, 22); this.look = 0; return; } }
    const danger = near || (this.c && this.c.age < 4 && d < 70); a.stance = 'stand'; a.pace = 1; a.sprint = now < this.dash || (!danger && a.body.stamina > (a.sprint ? 0.05 : 0.45)); if (near && d < 40 && b.gun.def.kind !== 'at') { a.sprint = now < this.dash && d > 16; if (!a.sprint) { a.lookAt(this.point(this.c!)); a.pace = 0.8; return; } } if (now < this.look && this.eyeing && !a.sprint) a.lookAt(this.eyeing); else a.lookAt(null);
  }
  /** Tank hunters creep up on a tank and burn or blow it up. */
  protected stalk(q: V3, d: number, now: number) {
    const { b, w } = this, a = b.a, tube = !!b.tube && !b.tube.dry, t = b.throws.find((x) => x.n > 0); if (tube) { if (d > 120 || d < b.tube!.reach - 6 || b.scare > 1.2) return false; if (this.mode !== 'stalk' || !this.goal || flat(this.goal, q) > 46) { this.leave(); this.mode = 'stalk'; const x = b.pos.x - q.x, z = b.pos.z - q.z, l = Math.hypot(x, z) || 1, k = w.nav.nearest({ x: q.x + (x / l) * 36, y: b.pos.y, z: q.z + (z / l) * 36 }, 8); if (k < 0) return false; this.go(w.nav.point(k), true); } a.stance = 'stand'; a.lookAt(null); return true; } if (!t || d > 48 || b.scare > 1.6) return false; const it = THROWS[t.id], most = Math.min(16, it.def.kind === 'fire' ? 15 : it.speed > 8 ? 8.5 : 5); if (d < most && now > this.nextThrow - 6 && w.clearThrow(b, q)) { this.stop(); this.begin(t, { x: q.x, y: q.y, z: q.z }, 3.2); return true; } if (this.mode !== 'stalk' || !this.goal || flat(this.goal, q) > most + 2) { this.leave(); this.mode = 'stalk'; const x = b.pos.x - q.x, z = b.pos.z - q.z, l = Math.hypot(x, z) || 1, k = w.nav.nearest({ x: q.x + (x / l) * (most - 1.5), y: b.pos.y, z: q.z + (z / l) * (most - 1.5) }, 6); if (k < 0) return false; this.go(w.nav.point(k), d > 14); } a.stance = 'stand'; a.lookAt(d < 20 ? q : null); return true;
  }
  /** Whoever has charges for it opens the wall of a house where somebody hides, if none of his own are near. */
  protected breach(now: number, c: Contact) {
    const { b, w } = this; if (c.visible || c.age < 0.7 || c.age > 9 || now < this.nextThrow || b.a.body.stance === 'prone' || w.hullOf(c.id)) return false; const t = b.throws.find((x) => x.n > 0 && THROWS[x.id].def.kind === 'satchel'); if (!t) return false;
    const at = w.wallTo(b, c.last, THROWS[t.id].speed); if (!at || w.near(b.team, at, 9.5, b) || w.near(b.team, c.last, 7, b)) return false; this.stop(); this.begin(t, at, w.rng.range(14, 24)); return true;
  }
  /** A grenade for someone who hides, or for several who stand close together. */
  protected tryThrow(now: number, d: number) {
    const { b, w } = this, c = this.c; if (c && b.opens && this.breach(now, c)) return true; if (!c || now < this.nextThrow || d < 10 || d > 27 || w.hullOf(c.id) || b.a.body.stance === 'prone') return false; const t = b.throws.find((x) => x.n > 0 && !/satchel|heat/.test(THROWS[x.id].def.kind)); if (!t) return false; const hidden = !c.visible && c.age > 0.7 && c.age < 5, still = c.visible && Math.hypot(c.vel.x, c.vel.z) < 0.5; if (!hidden && !(still && w.rng.chance(0.12))) return false; this.nextThrow = now + 1.5; if (w.near(b.team, c.last, 9, b) || !w.clearThrow(b, c.last)) return false; this.stop(); this.begin(t, { ...c.last }, w.rng.range(9, 19)); return true;
  }
  protected begin(t: Bot['throws'][number], at: V3, rest: number) { const { b, w } = this; this.nextThrow = w.time + rest; this.wind = { at, id: t, t: 0.75 }; b.a.stance = 'stand'; b.a.lookAt({ x: at.x, y: at.y + 3, z: at.z }); w.events.emit('lob', { bot: b, id: t.id }); }
  /** Which part of him can be seen; the middle of a tank. */
  protected point(c: Contact): V3 { const u = this.w.sense.units.get(c.id), h = this.w.hullOf(c.id); if (h) { const q = h.v.tank.body.translation(); return { x: c.visible ? q.x : c.last.x, y: q.y + 0.05, z: c.visible ? q.z : c.last.z }; } const tall = u ? u.eye.y - u.pos.y : 1.6, hi = this.pin ? tall + 0.05 : tall * 0.74; return { x: c.last.x, y: c.last.y + hi, z: c.last.z }; }
  /** Seconds he goes on shooting at a place where someone has just disappeared. */
  protected get blind(): number { const g = this.b.gun.def; return g.kind === 'lmg' || (g.mode === 'auto' && this.b.id % 2 === 0) ? 2.6 : 0; }
  /** How much worse he shoots than usual. */ protected get shake(): number { return 1; }
  /** Metres he aims past his man on purpose: to the side, and up. */ protected aside(_d: number): [number, number] | null { return null; }
  /** Every step: hold the weapon on the target and pull the trigger. */
  act(dt: number) {
    const { b, w } = this, a = b.a, gun = b.gun, r = w.rng, now = w.time, c = this.c; gun.step(dt); b.scare = Math.max(0, b.scare - dt * 0.75); b.loud = Math.max(0, b.loud - dt * 1.6); b.aiming = !!c && !a.body.sprinting && (this.mode === 'fight' || c.age < 1.5) && !this.wind;
    if (this.wind) { if ((this.wind.t -= dt) <= 0) { const k = this.wind; this.wind = null; k.id.n--; w.lob(b, k.id.id, k.at); a.lookAt(null); } return; }
    if (!c || (this.mode !== 'fight' && this.mode !== 'go' && this.mode !== 'hold' && this.mode !== 'hide')) { this.sight = 0; return; } const u = w.sense.units.get(c.id); if (!u?.alive) { this.c = null; return; } const fresh = c.visible && c.age < 0.5; this.sight = fresh ? this.sight + dt : Math.max(0, this.sight - dt); if (now < this.ready || a.body.sprinting || a.body.vaulting || !a.body.grounded) return;
    const blind = !fresh && c.age < this.blind; if (!fresh && !blind) return; const tank = w.hullOf(c.id), e = a.body.eyePos(), d = dist(e, c.last); if (tank ? !gun.def.ammo.armorPen || (gun.def.kind === 'tube' && d > gun.reach * 1.15) : d > gun.reach * 1.1 || gun.def.kind === 'tube') return; if (gun.def.heavy && (a.body.stance === 'stand' || a.body.speed > 0.4)) return; if (gun.def.kind === 'at' && !tank && d > 120) return; if (gun.cool > 0 || gun.loading) { if (gun.loading && b.cover) this.duck = now + 0.3; return; }
    if ((this.moved += dt) > 0.24) { this.moved = 0; const chest = { x: u.pos.x, y: u.pos.y + (u.eye.y - u.pos.y) * 0.74, z: u.pos.z }; const open = w.ph.clear(e, chest); this.pin = !open && !tank; this.outOfSight = tank || open || w.ph.clear(e, u.eye) ? 0 : this.outOfSight + 1; } if (this.outOfSight > 1 && !blind) return;
    const q = this.point(c), slow = gun.def.kind === 'tube', vel = fresh && !tank ? u.vel : tank && slow ? tank.v.tank.body.linvel() : { x: 0, y: 0, z: 0 }, hold = w.holdover(gun.def.ammo, d), lead = hold.time * (slow ? 1 : 0.85); q.x += vel.x * lead; q.z += vel.z * lead; const yaw = yawOf(q.x - e.x, q.z - e.z); a.lookAt(q); if (Math.abs(wrapAngle(yaw - a.yaw)) > 0.09) return;
    const dir = { x: q.x - e.x, y: q.y + hold.drop - e.y, z: q.z - e.z }, l = Math.hypot(dir.x, dir.y, dir.z); dir.x /= l; dir.y /= l; dir.z /= l; if (w.friendIn(b, e, dir, d)) return; if (!gun.pull(d, r)) { if (gun.loading) w.loading(b); return; }
    const you = c.id === w.you?.id, s = a.body.stance, across = Math.abs(vel.x * dir.z - vel.z * dir.x), wide = ((WIDE * gun.err) / b.skill) * (1 + 2.4 * Math.exp(-this.sight / SETTLE)) * (s === 'prone' ? 0.72 : s === 'crouch' ? 0.85 : 1.1) * (1 + a.body.speed * 0.4) * (1 + b.scare * 0.55) * (1 + Math.min(8, gun.run - 1) * 0.1) * (you ? w.level.aim : 1) * (tank ? 0.7 : 1) * (blind ? 1.8 : 1) * this.shake + (across / Math.max(8, d)) * 0.16; this.ex = this.ex * 0.6 + r.gauss(wide) * 0.8; this.ey = this.ey * 0.6 + r.gauss(wide) * 0.6; const x = dir.x, z = dir.z, h = Math.hypot(x, z) || 1, past = this.aside(d), ex = this.ex + (past ? past[0] / d : 0); dir.x += (-z / h) * ex; dir.z += (x / h) * ex; dir.y += this.ey + (past ? past[1] / d : 0); w.shoot(b, e, dir); if (b.cover && r.chance(gun.def.mode === 'bolt' ? 0.5 : 0.12)) this.duck = now + r.range(0.5, 1.3);
  }
}
