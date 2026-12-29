import { clamp, type V3 } from '../core/math';
import { LEAF, type Leaves } from '../ai/Leaves';
import { Layer, RAPIER, type Physics } from '../physics/Physics';
import type { Region } from '../physics/Destruction';
import { Surface } from '../physics/Heightfield';
import type { NavGrid } from './NavGrid';
/** Heights that matter: the chest of someone who stands and of someone who crouches, and the eyes of whoever looks for them. */
const CHEST = 1.25, LOW = 0.62, EYE = 1.6;
/** How far out it looks, in squares, and the eight directions, in the order of the hiding places. */
const REACH = 42, DX = [1, 1, 0, -1, -1, -1, 0, 1], DZ = [0, 1, 1, 1, 0, -1, -1, -1], LEN = [1, 1.4142, 1, 1.4142, 1, 1.4142, 1, 1.4142];
/** Four spots inside a square, and how much ground at that distance (in squares) counts: right beside him little, far away less and less. */
const FOUR = [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]] as const, WEIGHT = Float32Array.from({ length: REACH + 2 }, (_, s) => (s < 5 ? 0.4 : s < 24 ? 1 : 1 - (s - 24) * 0.035)), FULL = WEIGHT.slice(1, REACH + 1).reduce((a, b) => a + b, 0);
/** The steps of all rays round an eye, worked out once for each reach: how far sideways and forwards, and where that is in the window. */
const PIES = 12, ALL = (1 << PIES) - 1, fans = new Map<number, { rays: number; dx: Int8Array; dz: Int8Array; k: Uint16Array; /** In which twelfth of the circle a square of the window lies. */ pie: Uint8Array }>(), fan = (R: number) => { let f = fans.get(R); if (!f) { const rays = Math.ceil(R * 6.6), w = R * 2 + 1; f = { rays, dx: new Int8Array(rays * R), dz: new Int8Array(rays * R), k: new Uint16Array(rays * R), pie: new Uint8Array(w * w) }; for (let z = -R; z <= R; z++) for (let x = -R; x <= R; x++) f.pie[(z + R) * w + x + R] = Math.floor(((Math.atan2(z, x) / 6.28319 + 1) % 1) * PIES) % PIES; for (let q = 0; q < rays; q++) { const t = (q / rays) * 6.28319; for (let s = 1; s <= R; s++) { const i = q * R + s - 1, x = (f.dx[i] = Math.round(Math.cos(t) * s)), z = (f.dz[i] = Math.round(Math.sin(t) * s)); f.k[i] = (z + R) * w + x + R; } } fans.set(R, f); } return f; };
/** What somebody sees from one place: a window of squares round him. 0 = hidden, 1 = he sees who stands there, 2 = also who crouches there. */
export interface View { key: number; x0: number; z0: number; w: number; /** Only right where somebody has asked already: seen() or whole(). */ see: Uint8Array; /** Which twelfths of the circle have been looked at. */ done: number; eye: number; used: number; /** Where the eye was. */ at: V3; low: boolean }
/** The lie of the land as plain lists of numbers; at = which squares, null = all. */
export interface GroundPack { at: Int32Array | null; floor: Float32Array; top: Float32Array; veil: Uint8Array; brush: Uint8Array; roof: Uint8Array; open: Uint8Array; beyond: Uint8Array }
/** The lie of the land for somebody who wants to live: how open every place is, from which sides one is hidden there, and what is seen from where. It is worked out from the ground and from what stands on it, a little at a time, so it fits every map. Squares of 1.5 m; good enough to choose a way or a place, while the shooting itself always looks closely. */
export class Ground {
  readonly name = 'ground'; readonly n: number; readonly cell: number; readonly half: number;
  /** Height one stands on, and height up to which nobody sees through. */ readonly floor: Float32Array; readonly top: Float32Array;
  /** Branches on eye level and near the ground, 40 = a metre takes away two thirds. */ readonly veil: Uint8Array; readonly brush: Uint8Array;
  /** Something overhead: a house, a cellar, a tunnel. */ readonly roof: Uint8Array;
  /** Metres one can be seen from, for each of the eight directions, standing and crouching. */ readonly far: Uint8Array; readonly deep: Uint8Array;
  /** 0 = hidden from everywhere, 255 = on a plate. For someone who stands, and for someone who crouches. */ readonly open: Uint8Array; readonly bare: Uint8Array;
  /** Bit k: whoever crouches there cannot be seen from more than a few steps away in direction k. */ readonly shade: Uint8Array;
  /** Outside the invisible border of the map, where the bots' map still shows firm ground. */ readonly beyond: Uint8Array;
  private step = 0; private at = 0; private list: RAPIER.Collider[]; private views: View[] = []; private clock = 0; /** New views in this step: after two of them an older one from close by has to do. */ private fresh = 0; private dirty: Region[] = [];
  /** For the tests: how long it took, and how much is done. */ spent = 0; made = 0;
  constructor(private ph: Physics, private nav: NavGrid, private leaves: () => Leaves | null) {
    const t = ph.terrain!; this.cell = nav.cell * 2; this.n = Math.ceil(t.size / this.cell); this.half = t.size / 2; const c = this.n * this.n; this.floor = new Float32Array(c); this.top = new Float32Array(c); this.veil = new Uint8Array(c); this.brush = new Uint8Array(c); this.roof = new Uint8Array(c); this.far = new Uint8Array(c * 8); this.deep = new Uint8Array(c * 8); this.open = new Uint8Array(c); this.bare = new Uint8Array(c); this.shade = new Uint8Array(c); this.beyond = new Uint8Array(c); this.list = ph.statics.slice();
    const rim = ([[1, 0], [-1, 0], [0, 1], [0, -1]] as const).map(([x, z]) => (ph.cast({ x: 0, y: 0, z: 0 }, { x, y: 0, z }, t.size, Layer.Edge)?.dist ?? 1e9) - 0.6); for (let i = 0; i < c; i++) { const x = this.x(i), z = this.z(i); if (x > rim[0] || -x > rim[1] || z > rim[2] || -z > rim[3]) this.beyond[i] = 1; }
  }
  get ready() { return this.step > 3; }
  index(x: number, z: number) { const m = this.n - 1, i = clamp(Math.floor((x + this.half) / this.cell), 0, m), j = clamp(Math.floor((z + this.half) / this.cell), 0, m); return j * this.n + i; }
  x(i: number) { return ((i % this.n) + 0.5) * this.cell - this.half; } z(i: number) { return (Math.floor(i / this.n) + 0.5) * this.cell - this.half; }
  /** Learn for at most this many milliseconds. False = everything is known. */
  work(ms: number) {
    const t0 = performance.now(), end = t0 + ms, c = this.n * this.n; while (this.step < 4 && performance.now() < end) {
      if (this.step === 0) { for (let k = 0; k < 1024 && this.at < c; k++) this.land(this.at++); if (this.at >= c) this.next(); }
      else if (this.step === 1) { for (let k = 0; k < 96 && this.at < this.list.length; k++) this.thing(this.list[this.at++]); if (this.at >= this.list.length) this.next(); }
      else if (this.step === 2) { const l = this.leaves()?.plants ?? []; for (let k = 0; k < 128 && this.at < l.length; k++) this.plant(l[this.at++]); if (this.at >= l.length) this.next(); }
      else { for (let k = 0; k < 128 && this.at < c; k++) this.look(this.at++); if (this.at >= c) { this.next(); this.list = []; } }
    }
    this.spent += performance.now() - t0; return this.step < 4;
  }
  private next() { this.step++; this.at = 0; }
  /** The bare ground, or the highest floor over it. */
  private land(i: number) { const { nav, ph } = this, x = this.x(i), z = this.z(i), t = ph.terrain!; let y = t.height(x, z); if (nav.storeys) y = Math.max(y, nav.top(x, z).y); this.floor[i] = this.top[i] = y; this.roof[i] = 0; this.veil[i] = 0; this.brush[i] = t.crops && t.surface(x, z) === Surface.Field ? 18 : 0; }
  /** One solid thing: what stands on the ground hides, what hangs over it is a roof. */
  private thing(c: RAPIER.Collider, only?: Region) {
    const { ph } = this, tag = ph.infoOf(c)?.tag; if (tag === 'tree') return; const p = c.translation(), r = c.rotation(), s = c.shape as unknown as { halfExtents?: V3; radius?: number; halfHeight?: number; vertices?: Float32Array }, h = s.halfExtents, v = s.vertices, { x, y, z, w } = r, a = 1 - 2 * (y * y + z * z), b = 2 * (x * y - z * w), d = 2 * (x * z + y * w), e = 2 * (x * y + z * w), f = 1 - 2 * (x * x + z * z), g = 2 * (y * z - x * w), i = 2 * (x * z - y * w), j = 2 * (y * z + x * w), k = 1 - 2 * (x * x + y * y);
    let x0: number, x1: number, y0: number, y1: number, z0: number, z1: number; if (h) { const ex = Math.abs(a) * h.x + Math.abs(b) * h.y + Math.abs(d) * h.z, ey = Math.abs(e) * h.x + Math.abs(f) * h.y + Math.abs(g) * h.z, ez = Math.abs(i) * h.x + Math.abs(j) * h.y + Math.abs(k) * h.z; x0 = -ex; x1 = ex; y0 = -ey; y1 = ey; z0 = -ez; z1 = ez; } else if (v?.length) { x0 = y0 = z0 = 1e9; x1 = y1 = z1 = -1e9; for (let q = 0; q < v.length; q += 3) { const X = a * v[q] + b * v[q + 1] + d * v[q + 2], Y = e * v[q] + f * v[q + 1] + g * v[q + 2], Z = i * v[q] + j * v[q + 1] + k * v[q + 2]; if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y; if (Z < z0) z0 = Z; if (Z > z1) z1 = Z; } } else { const q = s.radius ?? 0.5, l = (s.halfHeight ?? 0) + (s.radius && s.halfHeight === undefined ? q : 0); x0 = z0 = -q; x1 = z1 = q; y0 = -l; y1 = l; }
    const m = this.cell * 0.5, X0 = p.x + x0, X1 = p.x + x1, Z0 = p.z + z0, Z1 = p.z + z1; if (only && (X1 < only.x0 || X0 > only.x1 || Z1 < only.z0 || Z0 > only.z1)) return;
    const n = this.n, i0 = clamp(Math.floor((X0 - 0.2 + this.half) / this.cell), 0, n - 1), i1 = clamp(Math.floor((X1 + 0.2 + this.half) / this.cell), 0, n - 1), j0 = clamp(Math.floor((Z0 - 0.2 + this.half) / this.cell), 0, n - 1), j1 = clamp(Math.floor((Z1 + 0.2 + this.half) / this.cell), 0, n - 1), turned = !!h && Math.abs(f) > 0.98 && Math.abs(y) > 0.02 && Math.max(h.x, h.z) > 1, big = !h && Math.max(X1 - X0, Z1 - Z0) > 2.4, ray = big ? this.down : null;
    for (let J = j0; J <= j1; J++) for (let I = i0; I <= i1; I++) {
      const q = J * n + I, cx = (I + 0.5) * this.cell - this.half, cz = (J + 0.5) * this.cell - this.half; if (only && (cx < only.x0 - m || cx > only.x1 + m || cz < only.z0 - m || cz > only.z1 + m)) continue; let hi = p.y + y1, lo = p.y + y0;
      if (turned) { const dx = cx - p.x, dz = cz - p.z; if (Math.abs(a * dx + i * dz) > h!.x + m * 0.8 || Math.abs(d * dx + k * dz) > h!.z + m * 0.8) continue; }
      if (ray) { ray.origin.x = clamp(cx, X0 + 0.05, X1 - 0.05); ray.origin.y = hi + 0.5; ray.origin.z = clamp(cz, Z0 + 0.05, Z1 - 0.05); const o = c.castRay(ray, hi - lo + 1, false); if (o < 0) continue; hi = ray.origin.y - o; if (hi - lo > 1.5 && tag !== 'terrain') lo = Math.min(lo, hi - 1.5); }
      const y = this.floor[q]; if (lo > y + 1.5) { if (lo < y + 14) this.roof[q] = 1; } else if (hi > this.top[q]) this.top[q] = hi;
    }
  }
  private down = new RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: -1, z: 0 });
  private plant({ p, k }: Leaves['plants'][number]) {
    const { dr, hz } = LEAF, r = k.r * p.s, n = this.n, i0 = clamp(Math.floor((p.x - r + this.half) / this.cell), 0, n - 1), i1 = clamp(Math.floor((p.x + r + this.half) / this.cell), 0, n - 1), j0 = clamp(Math.floor((p.z - r + this.half) / this.cell), 0, n - 1), j1 = clamp(Math.floor((p.z + r + this.half) / this.cell), 0, n - 1), hi = k.m[Math.floor(1.4 / p.s / hz)], lo = k.m[Math.floor(0.6 / p.s / hz)]; if (!hi && !lo) return;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { let a = 0, b = 0; for (const [u, v] of FOUR) { const d = Math.hypot((i + u) * this.cell - this.half - p.x, (j + v) * this.cell - this.half - p.z) / p.s / dr; a += hi?.[d | 0] ?? 0; b += lo?.[d | 0] ?? 0; } const q = j * n + i; if (a) this.veil[q] = Math.min(255, this.veil[q] + (a * 10) / p.s); if (b) this.brush[q] = Math.min(255, this.brush[q] + (b * 10) / p.s); }
  }
  /** From which distance somebody in this square is seen, in every direction. */
  private look(i: number) {
    const { n, floor, top, veil, brush, roof } = this, ci = i % n, cj = (i / n) | 0, y = floor[i], a = y + CHEST, b = y + LOW, own = roof[i] ? 1 : 0; let sum = 0, low = 0, shade = 0;
    for (let k = 0; k < 8; k++) {
      let sa = -9, sb = -9, va = veil[i] * 0.4, vb = brush[i] * 0.4, fa = 0, fb = 0, ca = 0, cb = 0, x = ci, z = cj, pa = 0, pb = 0, open = 1, less = 1; /* how much the branches so far let through; only worked out again when there were more of them */ const l = LEN[k] * this.cell, most = Math.floor((REACH * 1.5) / l);
      for (let s = 1; s <= most; s++) { x += DX[k]; z += DZ[k]; if (x < 0 || z < 0 || x >= n || z >= n) break; const q = z * n + x, r = 1 / (s * l), t = (floor[q] + EYE - y - CHEST) * r; if (!roof[q] || s < 5) { if (t >= sa && va < 92) { fa = s; if (va !== pa) open = Math.exp(-(pa = va) / 40); ca += open * WEIGHT[s]; } if ((floor[q] + EYE - b) * r >= sb && vb < 92) { fb = s; if (vb !== pb) less = Math.exp(-(pb = vb) / 40); cb += less * WEIGHT[s]; } }
        const h = Math.max(top[q], floor[q]), ta = (h - a) * r, tb = (h - b) * r; if (ta > sa) sa = ta; if (tb > sb) sb = tb; const m = l * (s < 2 ? 0.6 : 1); va += veil[q] * m; vb += Math.max(brush[q], veil[q] * 0.7) * m; if ((sa > 1.2 || va > 92) && (sb > 1.2 || vb > 92)) break; }
      this.far[i * 8 + k] = Math.min(255, fa * l * 2); this.deep[i * 8 + k] = Math.min(255, fb * l * 2); sum += ca * LEN[k]; low += cb * LEN[k]; if (fb * l < 9) shade |= 1 << k;
    }
    const f = own ? 0.25 : 1; this.open[i] = Math.min(255, (sum / 8 / FULL) * 255 * f); this.bare[i] = Math.min(255, (low / 8 / FULL) * 255 * f); this.shade[i] = shade; this.made++; if (this.beyond[i]) { this.open[i] = this.bare[i] = 255; this.shade[i] = 0; this.far.fill(0, i * 8, i * 8 + 8); this.deep.fill(0, i * 8, i * 8 + 8); }
  }
  /** What is seen from this eye, up to m metres away. Remembered for a while, because several soldiers often think about the same enemy. */
  view(at: V3, eye = EYE, m = 66, /** Exactly from here; otherwise the view from two steps away will do. */ sharp = false): View {
    const n = this.n, i = this.index(at.x, at.z), key = i * 4 + (eye < 1 ? 1 : 0), R = Math.ceil(m / this.cell), low = eye < 1, found = this.views.find((v) => v.w === R * 2 + 1 && v.low === low && (v.key === key || (!sharp && (v.at.x - at.x) ** 2 + (v.at.z - at.z) ** 2 < (this.fresh > 1 ? 50 : 14))) && Math.abs(v.at.y - at.y) < 1.5); this.clock++; if (found) { found.used = this.clock; return found; }
    if (!sharp) this.fresh++; let v = this.views.length < 40 ? undefined : this.views.reduce((a, b) => (a.used < b.used ? a : b)); const w = R * 2 + 1; if (!v || v.see.length < w * w) { const o: View = { key, x0: 0, z0: 0, w, see: new Uint8Array(w * w), done: 0, eye, used: 0, at: { ...at }, low }; if (v) this.views[this.views.indexOf(v)] = o; else this.views.push(o); v = o; } else v.see.fill(0);
    v.key = key; v.low = low; v.w = w; v.used = this.clock; v.at = { ...at }; v.x0 = (i % n) - R; v.z0 = ((i / n) | 0) - R; v.done = 0; v.eye = eye; v.see[R * w + R] = 2; return v;
  }
  /** Look round in the whole circle. */
  /** One twelfth more of the circle. False = he has seen it all. */ more(v: View): boolean { for (let p = 0; p < PIES; p++) if (!((v.done >> p) & 1)) { this.turn(v, p); return true; } return false; }
  whole(v: View): View { while (this.more(v)); return v; }
  /** Look round in one twelfth of the circle: mostly somebody asks only about one side. */
  private turn(v: View, pie: number) {
    v.done |= 1 << pie; const { n, cell, floor, top, veil, brush, roof } = this, R = (v.w - 1) >> 1, ci = v.x0 + R, cj = v.z0 + R, i = cj * n + ci, y = Math.max(v.at.y, floor[i] - 30) + v.eye, see = v.see, F = fan(R), { rays, dx, dz, k: at0 } = F, house = !!roof[i], inner = ci >= R && cj >= R && ci + R < n && cj + R < n, a = Math.floor((pie * rays) / PIES) - 2, b = Math.ceil(((pie + 1) * rays) / PIES) + 1;
    for (let r = a; r <= b; r++) {
      const q = (r + rays) % rays;
      let slope = -9, va = 0, vb = 0, inside = house, e = q * R;
      for (let s = 1; s <= R; s++, e++) { const x = ci + dx[e], z = cj + dz[e]; if (!inner && (x < 0 || z < 0 || x >= n || z >= n)) break; const p = z * n + x, d = 1 / (s * cell), k = at0[e]; if (inside && s < 8 && (roof[p] || top[p] > floor[p] + 1.6)) { if (see[k] < 2 && s < 6) see[k] = 2; continue; } inside = false;
        if (!roof[p] || s < 4) { const f = floor[p] - y; if (va < 80 && (f + CHEST) * d >= slope) { const c = vb < 80 && (f + LOW) * d >= slope ? 2 : 1; if (see[k] < c) see[k] = c; } } const h = (Math.max(top[p], floor[p]) - y) * d; if (h > slope) slope = h; if (slope > 0.9) break; const g = veil[p], c = brush[p]; if (g || c) { const m = cell * (s < 2 ? 0.5 : 1); va += g * m; vb += Math.max(c, g * 0.7) * m; if (va > 92) break; } }
    }
  }
  /** Does this view reach that place? 0 = no, 1 = standing, 2 = also crouching. */
  seen(v: View, i: number) { const n = this.n, x = (i % n) - v.x0, z = ((i / n) | 0) - v.z0, w = v.w; if (x < 0 || z < 0 || x >= w || z >= w) return 0; const k = z * w + x; if (v.done !== ALL) { const p = fan((w - 1) >> 1).pie[k]; if (!((v.done >> p) & 1)) this.turn(v, p); } return v.see[k]; }
  /** Metres somebody at p sees in the direction of q, more or less, and from which he is seen there. */
  sight(p: { x: number; z: number }, q: { x: number; z: number }) { const k = ((Math.round((Math.atan2(q.z - p.z, q.x - p.x) * 4) / Math.PI) % 8) + 8) % 8; return this.far[this.index(p.x, p.z) * 8 + k] / 2; }
  /** Under a roof, or in a tunnel below everything else. */
  under(p: V3) { const i = this.index(p.x, p.z); return !!this.roof[i] || p.y < this.floor[i] - 1.6; }
  /** Something was destroyed: look again at the squares there, a little at a time. */
  patch(r: Region) { if (this.ready) { const m = 0.8; this.dirty.push({ x0: r.x0 - m, x1: r.x1 + m, z0: r.z0 - m, z1: r.z1 + m }); } }
  private job: { r: Region; cells: number[]; things: RAPIER.Collider[]; at: number; all: readonly RAPIER.Collider[] } | null = null;
  fixed() {
    this.fresh = 0; let j = this.job; const { nav, ph, n } = this; if (!j) { const r = this.dirty.shift(); if (!r) return; j = this.job = { r, cells: [], things: [], at: 0, all: ph.statics.slice() }; const a = this.index(r.x0, r.z0), b = this.index(r.x1, r.z1); for (let z = (a / n) | 0; z <= ((b / n) | 0); z++) for (let x = a % n; x <= b % n; x++) j.cells.push(z * n + x); return; }
    if (j.at < j.all.length) { const { r } = j; for (let k = 0; k < 1500 && j.at < j.all.length; k++) { const c = j.all[j.at++], p = nav.place(c); if (p.x + p.ex > r.x0 && p.x - p.ex < r.x1 && p.z + p.ez > r.z0 && p.z - p.ez < r.z1) j.things.push(c); } return; }
    const t = ph.terrain!; for (const c of j.cells) { let y = t.height(this.x(c), this.z(c)); if (nav.storeys) y = Math.max(y, nav.top(this.x(c), this.z(c)).y); this.floor[c] = this.top[c] = y; this.roof[c] = 0; } const live = new Set(ph.statics); for (const c of j.things) if (live.has(c)) this.thing(c, j.r); if (j.cells.length < 400) for (const c of j.cells) this.look(c); this.views.length = 0; this.job = null; this.told?.(j.cells);
  }
  /** Told which squares were looked at again: the second core keeps a copy. */ told: ((cells: readonly number[]) => void) | null = null;
  /** What the copy needs: only what says how dear a square is and what is seen from where. Without a list of squares, all of them. */
  pack(at: Int32Array | null = null): GroundPack { const f = <T extends Float32Array | Uint8Array>(m: T): T => { if (!at) return m.slice() as T; const o = (m instanceof Float32Array ? new Float32Array(at.length) : new Uint8Array(at.length)) as T; for (let i = 0; i < at.length; i++) o[i] = m[at[i]]; return o; }; return { at, floor: f(this.floor), top: f(this.top), veil: f(this.veil), brush: f(this.brush), roof: f(this.roof), open: f(this.open), beyond: f(this.beyond) }; }
  paste(p: GroundPack) { const { at } = p, f = <T extends Float32Array | Uint8Array>(m: T, v: T) => { if (!at) m.set(v); else for (let i = 0; i < at.length; i++) m[at[i]] = v[i]; }; f(this.floor, p.floor); f(this.top, p.top); f(this.veil, p.veil); f(this.brush, p.brush); f(this.roof, p.roof); f(this.open, p.open); f(this.beyond, p.beyond); }
  /** A view exactly from there, whatever others there are: the copy has to see the same as the soldier who asks. */
  from(at: V3, eye: number, w: number): View { const n = this.n, i = this.index(at.x, at.z), R = (w - 1) >> 1, see = new Uint8Array(w * w); see[R * w + R] = 2; return { key: -1, x0: (i % n) - R, z0: ((i / n) | 0) - R, w, see, done: 0, eye, used: 0, at: { ...at }, low: eye < 1 }; }
}
