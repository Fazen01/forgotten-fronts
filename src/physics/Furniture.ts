import type { V3 } from '../core/math';
import { clamp } from '../core/math';
import { isChair, isLamp, type Destruction, type Moved, type Piece } from './Destruction';
import { SOLID, type Physics } from './Physics';
/** Somebody who walks into things. */
export interface Walker { pos: V3; vel: V3; tall: number }
/** A lamp on its rod: how far it hangs from straight down, in radians, and how fast that changes. a0 = one step ago. */
export interface Swing { p: Piece; pivot: V3; len: number; ax: number; az: number; ax0: number; az0: number; vx: number; vz: number; still: number }
const CELL = 2, LAMP = 0.3, key = (x: number, z: number) => Math.floor(x / CELL) * 8192 + Math.floor(z / CELL);
/** Chairs that slide and topple, and lamps that swing, when somebody walks into them. Nothing here costs anything until it is touched. */
export class Furniture {
  readonly name = 'furniture'; readonly swings: Swing[] = []; private cells = new Map<number, Piece[]>(); private known = 0; /** Everybody on foot. */ walkers: () => Walker[] = () => []; onBump: (what: 'chair' | 'lamp', at: V3, speed: number) => void = () => {}; private quiet = new Map<object, number>(); private time = 0;
  constructor(private ph: Physics, private d: Destruction) { d.events.on('lamp', (e) => { const k = clamp(e.energy / 900, 0.6, 4), s = this.swing(e.piece); s.vx += (e.dir.x * k) / s.len; s.vz += (e.dir.z * k) / s.len; }); d.events.on('gust', (e) => { const s = this.swing(e.piece), k = clamp(e.k / 900, 0.3, 2.6); s.vx += (e.dir.x * k) / s.len; s.vz += (e.dir.z * k) / s.len; }); }
  private collect() { for (const s of this.d.structures.slice(this.known)) for (const p of s.pieces) { if (!isChair(p.def) && !isLamp(p.def)) continue; const c = p.world[0].c; for (const k of new Set([-0.8, 0.8].flatMap((a) => [-0.8, 0.8].map((b) => key(c.x + a, c.z + b))))) { const l = this.cells.get(k); if (l) l.push(p); else this.cells.set(k, [p]); } } this.known = this.d.structures.length; }
  fixed(dt: number) {
    this.time += dt; if (this.d.structures.length !== this.known) this.collect(); const all = this.walkers(); for (const w of all) {
      const near = this.cells.get(key(w.pos.x, w.pos.z)); if (near) for (const p of near) { if (p.state !== 'ok' && p.state !== 'hurt') continue; const c = p.world[0].c; if (isLamp(p.def)) { if (!p.apart && this.hits(w, c.x, c.y, c.z) && Math.hypot(w.vel.x, w.vel.z) > 0.2) this.swing(p); continue; }
        if (w.pos.y > c.y + 0.35 || w.pos.y < c.y - 0.75) continue; const at = { x: w.pos.x, y: c.y, z: w.pos.z }, n = { x: c.x - w.pos.x, z: c.z - w.pos.z }, l = Math.hypot(n.x, n.z) || 1; if (this.d.gap(p, at) < 0.36 && (w.vel.x * n.x + w.vel.z * n.z) / l > 0.1) this.d.loosen(p); }
      for (const m of this.d.moved) this.shove(m, w);
    }
    for (let i = this.swings.length - 1; i >= 0; i--) this.sway(this.swings[i], i, dt, all);
  }
  private hits(w: Walker, x: number, y: number, z: number) { return Math.hypot(x - w.pos.x, z - w.pos.z) < LAMP + 0.06 && w.pos.y + w.tall > y - 0.2 && w.pos.y + 0.6 < y; }
  /** Legs against a loose chair: it is pushed ahead, a little faster than one walks, and never holds anybody up. */
  private shove(m: Moved, w: Walker) {
    const c = m.body.translation(); if (w.pos.y > c.y + 0.5 || w.pos.y < c.y - 0.8) return; let x = c.x - w.pos.x, z = c.z - w.pos.z; const d = Math.hypot(x, z); if (d > 0.52) return; const sp = Math.hypot(w.vel.x, w.vel.z); if (d < 0.05) { x = w.vel.x; z = w.vel.z; } const l = Math.hypot(x, z) || 1; x /= l; z /= l;
    const v = m.body.linvel(), want = Math.max(0, w.vel.x * x + w.vel.z * z) * 1.05 + (0.52 - d) * 2.2, add = Math.min(want, 3.6) - (v.x * x + v.z * z); if (add <= 0.02 || want < 0.12) return; const k = m.body.mass() * add; m.body.applyImpulseAtPoint({ x: x * k, y: k * 0.05, z: z * k }, { x: c.x, y: Math.min(c.y + 0.02, w.pos.y + 0.42), z: c.z }, true); if (add > 0.5 && sp > 0.4) this.noise(m, 'chair', { x: c.x, y: c.y, z: c.z }, add);
  }
  private noise(o: object, what: 'chair' | 'lamp', at: V3, speed: number) { if ((this.quiet.get(o) ?? -9) > this.time - 0.28) return; this.quiet.set(o, this.time); this.onBump(what, at, speed); }
  swing(p: Piece) { let s = this.swings.find((q) => q.p === p); if (!s) { const c = p.world[0].c, h = this.ph.cast(c, { x: 0, y: 1, z: 0 }, 7, SOLID), up = Math.max(0.2, h ? h.dist : 1); s = { p, pivot: { x: c.x, y: c.y + up, z: c.z }, len: up + 0.1, ax: 0, az: 0, ax0: 0, az0: 0, vx: 0, vz: 0, still: 0 }; this.swings.push(s); this.d.hang(p, s); } s.still = 0; return s; }
  private sway(s: Swing, i: number, dt: number, all: Walker[]) {
    s.ax0 = s.ax; s.az0 = s.az; if (s.p.state !== 'ok' && s.p.state !== 'hurt') { this.swings.splice(i, 1); this.d.hang(s.p, null); return; } const g = 9.81 / s.len, calm = Math.exp(-0.55 * dt); s.vx = (s.vx - g * Math.sin(s.ax) * dt) * calm; s.vz = (s.vz - g * Math.sin(s.az) * dt) * calm; s.ax += s.vx * dt; s.az += s.vz * dt; const L = s.len;
    let x = s.pivot.x + Math.sin(s.ax) * L, z = s.pivot.z + Math.sin(s.az) * L; const y = s.pivot.y - L + 0.1; for (const w of all) { if (!this.hits(w, x, y, z)) continue; let nx = x - w.pos.x, nz = z - w.pos.z; const d = Math.hypot(nx, nz); if (d < 0.04) { nx = w.vel.x; nz = w.vel.z; } const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l; const v = Math.max(0, w.vel.x * nx + w.vel.z * nz) * 0.9, now = (s.vx * nx + s.vz * nz) * L; if (v > now) { s.vx += (nx * (v - now)) / L; s.vz += (nz * (v - now)) / L; if (v - now > 0.4) this.noise(s, 'lamp', { x, y, z }, v - now); } const out = (LAMP + 0.06 - d) * 0.35; s.ax += (nx * out) / L; s.az += (nz * out) / L; s.still = 0; }
    s.ax = clamp(s.ax, -1.15, 1.15); s.az = clamp(s.az, -1.15, 1.15); if (Math.abs(s.ax) === 1.15) s.vx *= -0.2; if (Math.abs(s.az) === 1.15) s.vz *= -0.2; x = s.pivot.x + Math.sin(s.ax) * L; z = s.pivot.z + Math.sin(s.az) * L; s.p.hook?.setTranslation({ x, y: s.pivot.y - Math.cos(s.ax) * Math.cos(s.az) * L + 0.1, z }); if (Math.abs(s.ax) + Math.abs(s.az) + (Math.abs(s.vx) + Math.abs(s.vz)) * 0.2 > 0.006) s.still = 0; else if ((s.still += dt) > 0.4) { this.swings.splice(i, 1); s.p.hook?.setTranslation(s.p.world[0].c); this.d.hang(s.p, null); }
  }
}
