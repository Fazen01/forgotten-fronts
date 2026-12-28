import { clamp, dist, wrapAngle, yawOf, type V3 } from '../core/math';
import { Brain } from './Brain';
import type { Contact } from '../ai/Perception';
import type { Stance } from '../physics/Character';
import { papery, type Nest } from './Dens';
import type { Point } from './rules';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
type Sort = 'hit' | 'near' | 'told' | 'shot';
/** How much he cares, and how much less for every metre. */
const WEIGHT: Record<Sort, [number, number]> = { hit: [100, 0.1], near: [72, 0.15], told: [58, 0.3], shot: [36, 0.5] };
/** Something he noticed but has not seen yet. */
interface Hint { at: V3; t: number; /** From when on he reacts to it. */ act: number; w: number; id: number; sort: Sort; /** Where he looks first, by mistake. */ off: V3 | null }
interface Hunt { at: V3; id: number; until: number; step: number; next: number; look: V3 | null }
/** He goes around an enemy who is busy with somebody else. */
interface Round { id: number; to: V3; at: V3; until: number }
/** He keeps an enemy who is out of sight behind his cover. */
interface Press { id: number; at: V3; until: number; next: number }
interface Pot { at: V3; n: number; until: number; wide: number }
/** The classic soldiers. They run in and fight, everyone for himself, but they listen, warn each other, look after themselves when hurt, look for whoever disappeared, use windows, go around, and every one is a character of his own. */
export class Mind extends Brain {
  /** What he is turning to. */ hint: Hint | null = null; /** Whom he is looking for. */ hunt: Hunt | null = null; round: Round | null = null; press: Press | null = null; protected tried = { id: -1, t: -9 }; /** Since when he has been looking after a wound. */ sick = 0; protected pose: 'stand' | 'crouch' = 'crouch'; protected pot: Pot | null = null; protected cry: { id: number; at: V3; t: number } | null = null; protected cried = -9; protected dazed = 0; protected healed = -99; protected lastC = -1; protected smash = 0; /** For whom he has already made up his mind whether to go and look. */ protected asked = { id: -1, t: -9 }; protected weighed = { id: -1, t: -9 }; /** He has a place from which he sees the flag. */ protected posted = false; protected spot: Point | null = null; /** Shots that still go past you, and when he last shot at you. */ protected warn = 0; protected atYou = -99; protected sure = true; protected leafy = 0;
  protected get me() { return this.b.temper; }
  /** Snipers and machine gunners shoot from a good place instead of running in. */ protected get steady() { return this.b.cls === 'sniper' || this.b.cls === 'mg'; }
  /** His place is a window, a loft or a tower. */ get nest(): Nest | null { const c = this.b.cover as Nest | null; return c?.den ? c : null; }
  /** He is really there, not only on the way. */ get lodged() { const n = this.nest; return !!n && this.b.a.arrived && flat(n.pos, this.b.pos) < 1.3 && Math.abs(n.pos.y - this.b.pos.y) < 1.2; }
  override fresh() { super.fresh(); this.hint = this.hunt = this.round = this.press = this.pot = this.cry = this.spot = null; this.sick = this.dazed = 0; this.posted = false; this.lastC = -1; this.atYou = -99; this.b.a.turnRate = 5; }
  override ordered() { this.spot = null; if (this.posted) this.leave(); super.ordered(); }
  protected slips(you: boolean) { return this.me.slip * (you ? this.w.level.slip : 1); }
  protected isYou(id: number, at: V3) { const y = this.w.you; return !!y && y.team !== this.b.team && (id >= 0 ? id === y.id : !y.down && flat(y.pos, at) < 3); }
  // ---- what he notices
  override startle(from: V3, k: number) { const { w } = this, r = w.rng, e = this.c?.visible ? 0 : flat(from, this.b.pos) * 0.05, p = { x: from.x + r.gauss(e), y: from.y, z: from.z + r.gauss(e) }; super.startle(p, k * this.me.fear); this.eyeing = null; this.notice(p, k >= 1 ? 'hit' : 'near', -1); }
  override hear(at: V3, id: number, told: boolean) { const { b, w } = this; if (told) { w.sense.tell(b.id, id, at); this.notice(at, 'told', id); return; } const d = flat(at, b.pos); if (d > 85) return; const e = d * 0.09, r = w.rng; this.notice({ x: at.x + r.gauss(e), y: at.y, z: at.z + r.gauss(e) }, 'shot', id); }
  /** He sees an enemy: a moment later the others know. */
  override spotted(id: number) { const { w } = this, c = w.sense.contacts(this.b.id).get(id); if (!c || w.time < this.cried + 3 || this.cry) return; this.cry = { id, at: { ...c.last }, t: w.time + w.rng.range(0.25, 0.7) }; }
  protected notice(at: V3, sort: Sort, id: number) {
    const { b, w } = this, now = w.time, r = w.rng, d = flat(at, b.pos), k = WEIGHT[sort], v = k[0] - k[1] * d, h = this.hint; if (v < 6) return; if (h) { const old = h.w - (now - h.t) * 11; if (v < old || (now - h.t < 0.8 && h.sort === sort)) return; }
    if (this.c?.visible && sort !== 'hit') return; const you = this.isYou(id, at), slow = (r.range(0.18, 0.5) * this.me.react * (you ? w.level.react : 1)) / b.skill, same = !!h && flat(h.at, at) < 10 && now - h.t < 4; let off: V3 | null = null;
    if (!same && sort !== 'told' && r.chance(0.15 * this.slips(you))) { const a = r.range(0.7, 1.7) * (r.chance(0.5) ? 1 : -1), x = at.x - b.pos.x, z = at.z - b.pos.z; off = { x: b.pos.x + x * Math.cos(a) - z * Math.sin(a), y: at.y, z: b.pos.z + z * Math.cos(a) + x * Math.sin(a) }; }
    this.hint = { at: { ...at }, t: now, act: same ? Math.min(h!.act, now + slow) : now + slow, w: v, id, sort, off }; if (sort === 'hit' && now > this.cried + 2.5 && !this.cry) this.cry = { id: -1, at: { ...at }, t: now + 0.7 };
    // a few rounds at a noise in the bushes; nervous ones do it all the time
    if (!this.c?.visible && !this.pot && sort !== 'told' && d < 65 && d > 8 && r.chance(this.me.jumpy * (you ? w.level.slip : 1) * (sort === 'shot' ? 0.25 : 0.6) + (sort === 'hit' || sort === 'near' ? 0.12 : 0))) this.shootAt({ x: at.x + r.gauss(1 + d * 0.05), y: at.y + 0.9, z: at.z + r.gauss(1 + d * 0.05) }, slow + 2.4, 0.03);
  }
  protected shootAt(at: V3, secs: number, wide: number) { const { b, w } = this; this.pot = { at, n: b.gun.def.mode === 'auto' ? w.rng.int(4, 9) : w.rng.int(1, 2), until: w.time + secs, wide }; }
  /** Where something is that needs looking at now. */
  protected get call(): V3 | null { const h = this.hint, now = this.w.time; if (!h || now < h.act) return null; const long = h.sort === 'hit' ? 4.5 : h.sort === 'near' ? 3.2 : h.sort === 'told' ? 3.4 : 1.9; if (now - h.t > long) return null; const p = h.off && now < h.act + 0.9 ? h.off : h.at; return { x: p.x, y: p.y + 1.2, z: p.z }; }
  protected override choose(now: number) {
    const { b, w } = this, r = w.rng, was = this.c?.visible; super.choose(now); const c = this.c, id = c?.id ?? -1; if (c && was && !c.visible && now > this.leafy && !w.hullOf(c.id)) { // gone, but only behind branches: he may shoot into them
      this.leafy = now + 3; const e = b.a.body.eyePos(), q = { x: c.last.x, y: c.last.y + 1, z: c.last.z }, d = dist(e, q); if (!this.pot && d > 6 && d < 70 && w.ph.view(e, q) && !w.sense.open(e, q) && r.chance(0.35 + this.me.jumpy)) this.shootAt({ x: q.x + r.gauss(0.5 + d * 0.012), y: q.y, z: q.z + r.gauss(0.5 + d * 0.012) }, 2.2, 0.02); }
    if (id === this.lastC) return; this.lastC = id; if (!c) return; const you = c.id === w.you?.id || !!w.hullOf(c.id)?.you, d = flat(c.last, b.pos), off = Math.abs(wrapAngle(yawOf(c.last.x - b.pos.x, c.last.z - b.pos.z) - b.a.yaw)), knew = !!this.hint && now - this.hint.t < 5 && flat(this.hint.at, c.last) < 14; let k = this.me.react;
    if (!knew && d < 28 && r.chance((off > 0.6 ? 0.5 : 0.22) * this.slips(you))) { this.dazed = now + r.range(0.35, 0.85); k += r.range(0.6, 1.4); } /* he did not expect anyone there */ this.ready = now + (this.ready - now) * k + Math.max(0, this.dazed - now) * 0.5;
  }
  protected override get shake() { const m = this.me; return m.err * (m.id === 'nervous' && this.sight < 0.7 ? 1.35 : 1) * (this.b.hp < 40 ? 1.2 : 1) * (this.sure ? 1 : 1.7); }
  /** Against you: the first shots go past, close enough to hear, so there is time to do something. And only a few aim well at you at once. */
  protected override aside(d: number): [number, number] | null {
    const { b, w } = this, r = w.rng, now = w.time, l = w.level; this.sure = true; if (this.c?.id !== w.you?.id || w.you!.team === b.team) return null; if (now > this.atYou + 7) { const auto = b.gun.def.mode === 'auto'; this.warn = r.chance(l.warn) ? (auto ? r.int(3, 6) : l.warn >= 1 ? r.int(1, 2) : 1) : 0; if (this.warn) w.pals.tally.warn++; } this.atYou = now; if (d < 8) { this.warn = 0; return null; }
    this.sure = w.pals.aims(b, l.aims); if (this.warn > 0) { this.warn--; return [r.range(0.65, 1.25) * (r.chance(0.5) ? 1 : -1), r.range(-0.1, 0.55)]; } if (!this.sure && r.chance(0.7 * l.warn)) return [r.range(0.5, 1.3) * (r.chance(0.5) ? 1 : -1), r.range(-0.2, 0.6)]; return null;
  }
  // ---- places
  protected override leave() { super.leave(); this.posted = this.watching = false; } /** Stands guard outside, on the walls of a place that is safely ours. */ protected watching = false;
  /** Whoever stops on the way to his cover has none. */
  protected override stop() { super.stop(); const k = this.b.cover; if (k && (flat(k.pos, this.b.pos) > 1.3 || Math.abs(k.pos.y - this.b.pos.y) > 1.2)) this.leave(); }
  protected override go(p: V3, sprint = false) { const n = this.nest, a = this.b.a; if (!n || dist(n.pos, p) > 0.1) { super.go(p, sprint); return; } a.sprint = sprint; if (this.goal && dist(this.goal, p) < 0.6 && (!a.arrived || flat(a.body.pos, p) < 1.2)) return; this.goal = { ...p }; a.visit(n, { danger: 0.7 + this.b.skill, surface: 0.7 }); }
  override makeRoom() { super.makeRoom(); this.spot = null; }
  protected quit() { this.leave(); this.goal = null; if (this.mode === 'hold') this.mode = 'go'; }
  override think() {
    const { b, w } = this, a = b.a, p = b.pos, now = w.time, r = w.rng; if (this.wind) return; a.turnRate = now < this.dazed ? 1.6 : 5;
    if (this.cry && now > this.cry.t) { const k = this.cry; this.cry = null; this.cried = now; if (k.id < 0 || w.sense.units.get(k.id)?.alive) w.pals.shout(b, k.id, k.at); }
    const run = this.peril(p); if (run) { this.leave(); this.hunt = this.round = null; this.mode = 'flee'; this.until = now + 1.7; a.stance = 'stand'; a.pace = 1; a.lookAt(null); this.go(run, true); return; } if (this.mode === 'flee') { if (now < this.until && !a.arrived) return; this.mode = 'go'; this.goal = null; }
    if (this.mode === 'board') { if (this.aboard(p)) return; this.mode = 'go'; this.goal = null; }
    this.choose(now); const c = this.c, tank = c ? w.hullOf(c.id) : null, d = c ? dist(c.last, p) : 1e9; if (b.tube) w.wield(b, tank && d < 85 && !b.tube.dry ? b.tube : b.main); const gun = b.gun, seen = !!c?.visible, reach = tank ? (gun.def.kind === 'tube' ? gun.reach : gun.def.ammo.armorPen ? 200 : 0) : gun.reach, near = seen && d < reach;
    if (flat(p, this.stood) > 0.5 || a.body.climbing) { this.stood = { ...p }; this.stall = 0; } else if (!a.arrived || a.waiting) { if ((this.stall += 0.22) > 5) { this.stall = 0; this.quit(); a.halt(); this.leg = 1; this.hunt = this.round = null; this.mode = 'go'; } }
    if (tank && b.cls === 'at' && !this.sick && this.stalk(tank.v.tank.body.translation(), d, now)) return; if (this.mode === 'stalk') { this.mode = 'go'; this.goal = null; }
    if (tank && !reach && seen && d < 75 && this.mode !== 'hide' && !this.duty) { b.from = { ...c!.last }; b.scare = Math.max(b.scare, 1); }
    if (this.nurse(now, near, d)) return;
    if (this.storming) { /* a few shots, then on: whoever lies down stays down */ if (this.mode === 'fight' && d > 14 && now > this.brave + 2.6) { this.mode = 'go'; this.goal = null; this.leave(); this.brave = now + r.range(2.4, 4.2); this.dash = Math.max(this.dash, this.brave - 0.8); } else if (this.mode === 'hide' && !this.sick && now > this.brave + 3) { this.mode = 'go'; this.goal = null; this.leave(); this.brave = now + r.range(2, 3.4); this.dash = Math.max(this.dash, this.brave - 0.6); b.scare = Math.min(b.scare, 0.6); } }
    if (b.scare > 0.85 && this.mode !== 'hide' && now > this.dash && !(this.round && b.scare < 1.5)) { this.round = null; return this.hide(now); }
    if (this.mode === 'hide') { if (b.cover && a.arrived) { a.stance = 'crouch'; const q = c ? c.last : this.call ?? (b.scare > 0 ? { x: b.from.x, y: b.from.y + 1.2, z: b.from.z } : null); if (q) a.lookAt(q); } else if (b.cover && now > this.until + 3 && !this.nest) this.leave(); if (now < this.until || b.scare > 0.7) return; const keep = this.posted; this.mode = near ? 'fight' : keep ? 'hold' : 'go'; this.until = now + r.range(4, 8) * this.me.stay; if (!keep) { this.goal = null; if (!near) this.leave(); } }
    if (this.tryThrow(now, d)) return; if (this.circle(now, near, d)) return;
    if (near && now > this.dash && this.mode !== 'fight' && this.bothers(now, d)) { this.hunt = null; this.engage(now, d); } if (this.mode === 'fight') { if (this.battle(now, d, near)) return; }
    const sh = w.barrage?.over(p); if (sh && w.barrage!.heard(sh, b.id) && w.barrage!.roofed(p)) { this.stop(); a.stance = 'crouch'; return; } /* he waits under his roof until it is over */ if (this.search(now, near)) return; if (!c && gun.rounds < gun.def.mag * 0.5 && !gun.loading) w.reload(b); const h = this.hint; if (!c && h && now > h.act && now - h.t < 2 && h.sort !== 'near' && flat(h.at, p) < 38 && (this.mode === 'hold' || h.sort !== 'shot')) { this.begun(h.at, h.id, flat(h.at, p), now); if (this.search(now, near)) return; } this.advance(now, near, d);
  }
  /** He runs with a big attack. */ protected brave = 0;
  protected get storming() { const { b, w } = this, a = w.assault?.now; return !!a && a.t >= 0 && a.team === b.team && !this.steady && w.orderOf(b) === a.at && flat(b.pos, a.at) > 13; }
  /** Is this one worth stopping for? On the way to the flag nobody lies down for every shape far off, unless it shoots at him. */
  protected bothers(now: number, d: number) { const { b } = this; if (this.storming && now < this.brave) return d < 14; return d < 68 || b.scare > 0.3 || now - b.hurtAt < 3 || this.posted || (this.steady && d < 110) || this.mode === 'hold' || !!this.w.hullOf(this.c!.id); }
  // ---- wounds
  /** Badly hurt: into cover, or under a spruce, away from the enemy, until it is better. */
  protected nurse(now: number, near: boolean, d: number) {
    const { b, w } = this, a = b.a, lim = this.me.hurt; if (this.sick) {
      if (b.hp >= Math.min(80, lim + 22) || now > this.sick + 17) { this.sick = 0; this.healed = now; this.mode = 'go'; this.goal = null; this.leave(); a.stance = 'stand'; return false; } if (near && d < 24 && (a.arrived || d < 9)) { if (this.mode !== 'fight') this.engage(now, d); this.battle(now, d, near); return true; }
      if (this.mode !== 'hide') { this.mode = 'hide'; this.shelter(); } if (b.cover?.gone) { this.leave(); this.shelter(); } if (a.arrived) { a.sprint = false; const q = this.call ?? (this.c ? this.c.last : { x: b.from.x, y: b.from.y + 1.2, z: b.from.z }), e = { x: q.x, y: q.y + (this.c && !this.call ? 1.5 : 0.3), z: q.z }; a.stance = this.lodged || (b.cover && !w.sense.open(e, { x: b.pos.x, y: b.pos.y + 1, z: b.pos.z })) ? 'crouch' : 'prone'; /* whatever it is has to hide his head as well */ a.lookAt(q); if (!b.gun.loading && b.gun.rounds < b.gun.def.mag * 0.6) w.reload(b); } else { a.stance = 'stand'; a.lookAt(null); } return true; }
    if (b.hp > lim || now - b.hurtAt > 3 || now < this.healed + 8) return false; const o = w.orderOf(b); if (o && this.duty && o.push === b.team && o.men[b.team] < 2) return false; /* he alone is bringing the flag down */ this.sick = now; this.hunt = this.round = null; this.mode = 'hide'; this.until = now; this.shelter(); return true;
  }
  protected shelter() {
    const { b, w } = this, a = b.a, t = this.c?.last ?? b.from, x = b.pos.x - t.x, z = b.pos.z - t.z, l = Math.hypot(x, z) || 1, away = { x: b.pos.x + (x / l) * 24, y: b.pos.y, z: b.pos.z + (z / l) * 24 }; if (this.lodged) { a.stance = 'crouch'; return; } this.leave(); const k = w.cover.find(b.pos, t, 18, b.id, away); a.pace = 1; const fir = w.sense.leaves?.behind(b.pos, t, k ? Math.min(12, flat(k.pos, b.pos)) : 16) ?? []; for (const p of fir) { const q = w.nav.nearest(p, 1.6); if (q < 0) continue; a.stance = 'stand'; this.go(w.nav.point(q), true); return; }
    if (k) { this.take(k, true); return; } const q = w.nav.nearest({ x: b.pos.x + (x / l) * 15, y: b.pos.y, z: b.pos.z + (z / l) * 15 }, 8); if (q >= 0) { a.stance = 'stand'; this.go(w.nav.point(q), true); } else { this.stop(); a.stance = 'prone'; }
  }
  // ---- fighting
  protected override engage(now: number, d: number) {
    const { b, w } = this, c = this.c!; if (this.posted && b.a.arrived) { this.mode = 'fight'; this.poseAt = 0; this.until = now + 12; return; }
    if (!b.cover && d > 14 && d < 90 && w.dens && !this.b.a.den && b.cls !== 'at' && w.rng.chance(this.me.id === 'brave' ? 0.3 : 0.65)) { // a window close by, if its door is not on their side
      let best: Nest | null = null, bd = 13; for (const n of w.dens.near(b.pos, 11)) { if (n.taken || n.up > 2 || !w.dens.faces(n, c.last) || !n.den.safe(n)) continue; const q = n.den.door(n.node), s = n.den.s.at, x = c.last.x - s.x, z = c.last.z - s.z, l = Math.hypot(x, z) || 1; if (((q.x - s.x) * x + (q.z - s.z) * z) / l > 2) continue; const e = flat(q, b.pos) + flat(q, n.pos); if (e < bd) { bd = e; best = n; } }
      if (best) { this.mode = 'fight'; this.poseAt = 0; this.until = now + w.rng.range(8, 14) * this.me.stay; this.take(best, true); return; } }
    super.engage(now, d); this.until = now + (this.until - now) * this.me.stay;
  }
  protected override battle(now: number, d: number, near: boolean) {
    const c = this.c, r = this.w.rng; if (this.lodged && this.closed) this.breakOut(now);
    if (this.hold(now, d, near)) return true; if (this.posted && !this.sick) { this.until = Math.max(this.until, now + 0.6); if (!c || (!near && c.age > 3.4)) { if (c) this.remember(c.last, c.id, now); this.mode = 'hold'; this.look = 0; this.until = now + r.range(8, 16); return true; } }
    if (c && !near && c.age > 1.8 && !this.posted) { this.begun(c.last, c.id, d, now); if (this.hunt) { this.mode = 'go'; return false; } } const on = super.battle(now, d, near); if (on) return true; if (this.dash > now) this.dash = now + (this.dash - now) * this.me.rush; return false;
  }
  /** The enemy is behind his cover: keep shooting at it, so that he stays there while the others run. Machine gunners do it by themselves, the others when somebody is on his way. */
  protected hold(now: number, d: number, near: boolean) {
    const { b, w } = this, a = b.a, c = this.c, r = w.rng, g = b.gun, k = this.press; if (k) {
      if (near || now > k.until || this.sick || b.scare > 0.85 || !w.sense.units.get(k.id)?.alive || w.near(b.team, k.at, 9, b)) { this.press = null; this.pot = null; return false; }
      a.sprint = false; if (a.arrived) a.stance = this.lodged || b.cover ? 'stand' : this.pinned; a.lookAt(k.at); this.until = Math.max(this.until, now + 1); if (!this.pot && now > k.next && !g.loading) { const you = this.isYou(k.id, k.at), e = Math.min(1, 0.35 + d * 0.012); this.shootAt({ x: k.at.x + r.gauss(e), y: k.at.y + r.range(0.55, 1.35), z: k.at.z + r.gauss(e) }, 2.2, 0.009 * (you ? w.level.aim : 1)); if (g.def.kind === 'lmg') this.pot!.n = r.int(4, 8); k.next = now + (g.def.mode === 'auto' ? r.range(0.7, 1.3) : r.range(1.3, 2.4)); } return true; }
    if (!c || near || c.age < 0.6 || c.age > 4.5 || this.sick || this.round || this.hunt || d < 14 || d > Math.min(g.reach, 100) || w.hullOf(c.id) || g.def.kind === 'tube' || g.def.kind === 'at' || (this.tried.id === c.id && now < this.tried.t + 9)) return false; const mg = g.def.kind === 'lmg'; if (!mg && !w.pals.coming(c.id)) return false;
    this.tried = { id: c.id, t: now }; const you = this.isYou(c.id, c.last), e = a.body.eyePos(), at = { x: c.last.x, y: c.last.y + 1.1, z: c.last.z }, l = dist(e, at) || 1, m = Math.min(6, l) / l; if (!r.chance((mg ? 0.9 : 0.5) * (you ? clamp(1.25 - 0.35 * w.level.slip, 0.5, 1) : 1)) || !w.ph.view(e, { x: e.x + (at.x - e.x) * m, y: e.y + (at.y - e.y) * m, z: e.z + (at.z - e.z) * m })) return false;
    const secs = mg ? r.range(6, 10) : r.range(4, 7); if (!w.pals.press(b, c.id, secs)) return false; this.press = { id: c.id, at: { ...c.last }, until: now + secs, next: now }; if (!b.cover && !this.lodged) this.stop(); return true;
  }
  /** While he keeps somebody down he aims at the place itself, he does not spray on the move. */ protected override get blind() { return this.press ? 0 : super.blind; }
  // ---- going around
  /** Somebody else keeps the enemy busy: he slips away and comes back from the side. */
  protected circle(now: number, near: boolean, d: number) {
    const { b, w } = this, a = b.a, c = this.c, r = w.rng, k = this.round; if (k) {
      const e = w.sense.units.get(k.id); if (c?.id === k.id && c.visible) k.at = { ...c.last }; if (!e?.alive || now > k.until || (near && (d < 13 || c!.id !== k.id) && d < 40) || a.failed) { this.round = null; this.goal = null; this.mode = 'go'; return false; }
      if ((a.arrived && !a.waiting) || flat(b.pos, k.to) < 2.5) { this.round = null; this.goal = null; this.mode = 'go'; if (near) { this.engage(now, d); return this.battle(now, d, near); } this.asked.id = -1; if (w.pals.hunt(b, k.id)) this.seek(k.at, k.id, flat(k.at, b.pos), now); else a.lookAt({ x: k.at.x, y: k.at.y + 1.2, z: k.at.z }); return this.search(now, near); }
      this.mode = 'go'; a.stance = 'stand'; a.pace = 1; a.sprint = a.body.stamina > (a.sprint ? 0.05 : 0.3); a.lookAt(a.sprint ? null : { x: k.at.x, y: k.at.y + 1.2, z: k.at.z }); this.go(k.to, a.sprint); return true; }
    if (!c || this.steady || b.cls === 'at' || this.sick || (this.mode !== 'fight' && !(this.mode === 'go' && w.pals.pressed(c.id))) || this.press || w.hullOf(c.id) || d < 18 || d > 80 || c.age > (w.pals.pressed(c.id) ? 6 : 3) || (this.weighed.id === c.id && now < this.weighed.t + 5) || !w.pals.busy(b, c.id)) return false; this.weighed = { id: c.id, t: now }; if (!r.chance({ brave: 0.7, calm: 0.55, careful: 0.35, nervous: 0.12 }[this.me.id] * (w.pals.pressed(c.id) ? 1.4 : 1))) return false;
    // left or right, whichever way he is seen the least
    const from = Math.atan2(b.pos.z - c.last.z, b.pos.x - c.last.x), eye = { x: c.last.x, y: c.last.y + 1.5, z: c.last.z }; let best: V3 | null = null, bs = 1e9; for (let i = 0; i < 6; i++) { const t = from + (i % 2 ? 1 : -1) * r.range(0.95, 1.75), q = clamp(d * r.range(0.45, 0.75), 11, 30), n = w.nav.nearest({ x: c.last.x + Math.cos(t) * q, y: c.last.y, z: c.last.z + Math.sin(t) * q }, 5, 1); if (n < 0) continue; const p = w.nav.point(n); let s = w.nav.danger[n] * 0.4 + r.range(0, 0.5) + flat(p, b.pos) * 0.02 + (w.near(b.team ? 0 : 1, p, 9) ? 3 : 0); for (const f of [0.35, 0.7]) { const x = b.pos.x + (p.x - b.pos.x) * f, z = b.pos.z + (p.z - b.pos.z) * f, y = (w.ph.terrain?.height(x, z) ?? p.y) + 1.1; if (w.sense.open(eye, { x, y, z })) s += 1; } if (s < bs) { bs = s; best = p; } }
    if (!best || !w.pals.round(b, c.id)) return false; this.leave(); this.goal = null; this.round = { id: c.id, to: best, at: { ...c.last }, until: now + 5 + flat(best, b.pos) / 2.6 }; this.mode = 'go'; this.go(best, true); return true;
  }
  // ---- looking for someone
  protected remember(at: V3, id: number, now: number) { this.hint = { at: { ...at }, t: now, act: now, w: 60, id, sort: 'told', off: null }; }
  /** He was there a moment ago. */
  protected begun(at: V3, id: number, d: number, now: number) { const { b, w } = this; if (this.asked.id === id && now < this.asked.t + 9) return; this.asked = { id, t: now }; if (this.posted || this.steady || this.sick || this.hunt || w.hullOf(id) || d > 60 || d < 2 || !w.rng.chance(this.me.curious * (this.isYou(id, at) ? Math.min(1, 1.25 / w.level.slip) : 1)) || !w.pals.hunt(b, id)) { this.remember(at, id, now); return; } this.seek(at, id, d, now); }
  protected seek(at: V3, id: number, d: number, now: number) { const { w } = this, k = w.nav.nearest({ x: at.x, y: at.y, z: at.z }, 5); if (k < 0) return; this.hunt = { at: w.nav.point(k), id, until: now + 6 + d / 2.4, step: 0, next: 0, look: null }; this.leave(); this.goal = null; }
  protected search(now: number, near: boolean) {
    const h = this.hunt; if (!h) return false; const { b, w } = this, a = b.a, r = w.rng, d = flat(h.at, b.pos); if (near || now > h.until || (h.id >= 0 && !w.sense.units.get(h.id)?.alive)) { this.hunt = null; this.goal = null; return false; } this.mode = 'go'; a.sprint = false;
    if (!h.step) { this.go(h.at); if (a.failed) { this.hunt = null; this.goal = null; return false; } a.pace = d > 18 ? 1 : 0.75; a.stance = d < 11 && (this.me.id === 'careful' || this.me.id === 'nervous') && !a.den ? 'crouch' : 'stand'; a.lookAt(this.call ?? { x: h.at.x, y: h.at.y + 1.1, z: h.at.z }); if ((a.arrived && !a.waiting) || d < 1.5) { h.step = 1; h.next = 0; w.shouts.say(b, 'lost', 0.8); this.stop(); h.until = now + r.range(2.4, 3.8); } return true; }
    // there now: behind the things around, one after another
    a.stance = 'stand'; if (now > h.next) { h.next = now + r.range(0.75, 1.2); const l = w.cover.near(b.pos, 14).filter((c) => flat(c.pos, b.pos) > 3), t = l.length && r.chance(0.7) ? r.pick(l).pos : null, y = a.yaw + r.range(1.1, 2.4) * (h.step++ % 2 ? 1 : -1); h.look = t ? { x: t.x, y: t.y + 0.9, z: t.z } : { x: b.pos.x - Math.sin(y) * 12, y: b.pos.y + 1.4, z: b.pos.z - Math.cos(y) * 12 }; } a.lookAt(this.call ?? h.look); return true;
  }
  // ---- on the way, and at the flag
  protected override advance(now: number, near: boolean, d: number) {
    const { b, w } = this, a = b.a, r = w.rng, o = w.orderOf(b); if (!o) { if (a.arrived) a.stance = 'crouch'; return; } const p = b.pos; if (this.mode === 'hold') { if (this.guard(now, o)) return; }
    if (this.steady && this.spot !== o && flat(p, o) < 125) { this.spot = o; const l = r.chance(b.cls === 'sniper' ? 0.9 : 0.7) ? w.pals.lookout(b, o) : null; if (l) { this.leave(); b.cover = l.cover; if (l.cover) l.cover.taken = b.id; this.pose = l.stance === 'crouch' ? 'crouch' : 'stand'; this.goal = null; this.leg = 1; this.go(l.pos, true); this.posted = true; } }
    if (this.posted && b.cover?.gone) this.quit();
    if (this.leg === 0) this.detour(o);
    if (this.leg === 1) { if (!this.goal || a.failed) this.pick(o); else if (a.arrived && !a.waiting) { this.mode = 'hold'; this.until = now + (this.posted ? r.range(16, 30) : r.range(9, 22)); this.look = 0; this.guard(now, o); return; } }
    const call = this.call, danger = near || (this.c && this.c.age < 4 && d < 70), wary = !!call && flat(call, p) < (this.hint!.sort === 'told' ? 60 : 45); a.stance = 'stand'; a.pace = 1; a.sprint = now < this.dash || (!danger && !wary && a.body.stamina > (a.sprint ? 0.05 : 0.45));
    if (near && d < 40 && b.gun.def.kind !== 'at') { a.sprint = now < this.dash && d > 16; if (!a.sprint) { a.lookAt(this.point(this.c!)); a.pace = 0.8; return; } } if (wary && !a.sprint) { a.lookAt(call); a.pace = 0.9; } else a.lookAt(null);
  }
  protected pick(o: Point) {
    const { b, w } = this, r = w.rng, sure = o.owner === b.team && Math.abs(o.hold) > 0.95 && !o.contested; this.leave(); if (w.dens && b.cls !== 'at' && r.chance(sure ? 0.65 : 0.4)) { const l = w.dens.near(o, o.r + (sure ? 12 : -1.5)).filter((n) => !n.taken && n.den.safe(n)); if (l.length) { const e = w.outlook(b, o), f = l.filter((n) => w.dens!.faces(n, e)), n = r.pick(f.length ? f : l); b.cover = n; n.taken = b.id; this.pose = 'stand'; this.go(n.pos, true); return; } }
    if (o.watch && r.chance(sure ? 0.6 : o.watch.fight ?? 0)) { const l = w.watch(b, o, !sure); if (l) { b.cover = l; l.taken = b.id; this.pose = 'stand'; this.go(l.pos, true); this.posted = this.watching = true; return; } }
    const q = w.postAt(b, o); if (q.cover) { b.cover = q.cover; q.cover.taken = b.id; } this.pose = 'crouch'; this.go(q.pos, true);
  }
  /** At his place, keeping his eyes open. */
  protected guard(now: number, o: Point) {
    const { b, w } = this, a = b.a, r = w.rng, n = this.nest; if (b.cover?.gone || (n && !n.den.safe(n)) || now > this.until || (!this.posted && flat(b.pos, o) > o.r - 0.5 && !n)) { this.leg = 1; this.quit(); return false; }
    if (!a.arrived) return true; a.sprint = false; if (this.lodged && this.closed) this.breakOut(now);
    if (now > this.look) { this.look = now + r.range(2, 5); if (n) { const t = Math.atan2(n.out.z, n.out.x) + r.range(-0.8, 0.8) * n.half; this.eyeing = this.posted && w.dens!.faces(n, o) && r.chance(0.6) ? this.toward(o, 9) : { x: b.pos.x + Math.cos(t) * 30, y: b.pos.y + 1.5 - Math.min(5, n.up * 0.8), z: b.pos.z + Math.sin(t) * 30 }; } else this.eyeing = this.posted && !this.watching && r.chance(0.7) ? this.toward(o, 12) : w.outlook(b, o); }
    const call = this.call, up = b.scare < 0.35 && (n ? !n.crouch || (now + b.id) % 11 < 7 : b.cover ? now > this.look - 1.2 || !!call || (this.posted && this.pose === 'stand') : !!call); a.stance = up ? 'stand' : 'crouch'; if (!b.cover && this.posted && b.gun.def.kind === 'lmg') a.stance = 'prone'; a.lookAt(this.c && this.c.age < 6 ? this.c.last : call ?? this.eyeing); return true;
  }
  protected toward(o: { x: number; z: number; y?: number }, m: number): V3 { const r = this.w.rng, x = o.x + r.range(-m, m), z = o.z + r.range(-m, m); return { x, y: (o.y ?? this.w.ph.terrain?.height(x, z) ?? 0) + 1.2, z }; }
  // ---- windows
  protected low = false; protected lowAt = 0;
  /** The enemy is so far down that the gun would have to go through the window sill. */
  protected sill() { const { b, w } = this, t = this.c?.last ?? this.pot?.at; if (!t) return false; if (w.time > this.lowAt) { this.lowAt = w.time + 0.25; const e = b.a.body.eyePos(), x = t.x - e.x, y = t.y + (this.c ? 1.15 : 0) - e.y, z = t.z - e.z, l = Math.hypot(x, y, z) || 1, m = Math.min(l, 2.5) / l; this.low = !w.ph.view({ x: e.x, y: e.y - 0.2, z: e.z }, { x: e.x + x * m, y: e.y - 0.2 + y * m, z: e.z + z * m }); } return this.low; }
  /** At a window one stands up to shoot, or the gun would go through the boards below it. */
  protected override posture(c: Contact, d: number): Stance { return this.lodged ? 'stand' : super.posture(c, d); }
  /** There is still glass between him and the world. */
  protected get closed() { return !!this.nest?.panes.some((p) => p.state !== 'gone' && (papery(p) || p.panes?.some((q) => q.c && !q.open))); }
  protected breakOut(now: number) { if (now < this.smash) return; this.smash = now + 0.2; this.w.smash(this.b, this.nest!.panes, this.nest!.out); }
  override act(dt: number) {
    if (this.lodged && (this.b.a.body.stance !== 'stand' || this.sill())) this.ready = Math.max(this.ready, this.w.time + 0.15); super.act(dt); const k = this.pot, { b, w } = this, a = b.a, now = w.time; if (!k) return; if (this.c?.visible || now > k.until || k.n <= 0 || this.wind || this.sick || this.round || this.mode === 'flee' || this.mode === 'stalk' || (this.lodged && (a.body.stance !== 'stand' || this.sill())) || a.body.sprinting || a.body.vaulting || !a.body.grounded || (this.press && a.body.speed > 1)) { if (this.c?.visible || now > k.until || k.n <= 0) this.pot = null; return; }
    if (this.hint && now < this.hint.act) return; const gun = b.gun, e = a.body.eyePos(), d = dist(e, k.at); b.aiming = true; a.lookAt(k.at); if (gun.def.heavy && a.body.stance === 'stand') a.stance = 'crouch'; if (d > gun.reach || gun.def.kind === 'tube' || gun.loading || Math.abs(wrapAngle(yawOf(k.at.x - e.x, k.at.z - e.z) - a.yaw)) > 0.12) return;
    const dir = { x: (k.at.x - e.x) / d, y: (k.at.y - e.y) / d, z: (k.at.z - e.z) / d }; if (w.friendIn(b, e, dir, d + 15) || w.near(b.team, k.at, 9, b) || !w.ph.view(e, { x: e.x + dir.x * 5, y: e.y + dir.y * 5, z: e.z + dir.z * 5 })) { this.pot = null; return; } if (!gun.pull(d, w.rng)) { if (gun.loading) w.loading(b); return; } k.n--; const s = clamp(k.wide, 0, 0.06), r = w.rng, x = dir.x, z = dir.z; dir.x += -z * r.gauss(s); dir.z += x * r.gauss(s); dir.y += r.gauss(s * 0.6); w.shoot(b, e, dir);
  }
}
