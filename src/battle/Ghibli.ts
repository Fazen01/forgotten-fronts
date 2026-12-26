import { clamp, clamp01, lerp, smoothstep, type V3 } from '../core/math';
import { Rng } from '../core/Rng';
/** A sandstorm that rolls over the map as a wall: seen from far off, it swallows the sun, then the land, stays for a while and moves on. What one can see through it is worked out the same way for the player's picture and for the bots. */
export interface DustDef { /** Metres it moves in a second. */ speed: number; /** How far one can make out a man in it: between two gusts, in a gust. */ calm: number; gust: number; /** When it comes, by how far the battle has come (0 to 1, see share): one pair for each storm. All after the first come only while the battle is still open. */ when: readonly (readonly [number, number])[]; /** Seconds it stays over the middle of the map. */ last: [number, number]; /** Without a battle: seconds until the first one, and of clear air between two. */ idle: [number, number]; seed: number; /** Rooms under the ground where the air stays clear: x0, z0, x1, z1, and how high they reach. */ clear?: readonly (readonly [number, number, number, number, number])[] }
/** Optical depth at which a man is just visible. */ const LIMIT = 2.35;
/** Shape of the dust, metres: how deep its edges are in front and behind, from which height on it thins out, how quickly, and how high the wall stands. */
export const FRONT = 46, BACK = 230, LOW = 9, HIGH = 26, TALL = 330;
/** Share of the sun that gets through it. */ const THROUGH = 0.24;
/** Seen from this far off. */ export const FAR = 1500; /** Out of sight when it has moved on this far. */ export const GONE = 1050; /** Seconds between the first glimpse of it and its arrival. */ const WARNING = 104;
/** How far a battle has come, 0 to 1: whichever is nearer to its end, the side with fewer men left or the clock. */
export const share = (b: { tickets: readonly number[]; time: number; rules: { tickets: number; limit: number } }) => clamp01(Math.max(1 - Math.min(...b.tickets) / b.rules.tickets, b.time / b.rules.limit));
/** The battle calls the storm, and the storm the next big attack: a whistle blows while everybody is blind. */
export function conduct(g: Ghibli, w: { battle: Parameters<typeof share>[0] & { over: unknown }; assault: { with(seconds: number): void } | null }) { const b = w.battle; if (b.over) return; g.follow(share(b), Math.abs(b.tickets[0] - b.tickets[1]) < b.rules.tickets * 0.3, b.time); const due = g.due({ x: 0, z: 0 }); if (due > 0 && due < 60) w.assault?.with(due + 7); }
const ramp = (x: number, r: number) => (x <= 0 ? 0 : x < r ? (x * x) / (2 * r) : x - r / 2), rise = (x: number) => (x < 0 ? x : 1 - Math.exp(-x));
/** Veils that drift through it: thicker and thinner air, as at a place across the wind (u) and along it (s). */
const veil = (u: number, s: number, drift: number) => Math.sin((s - drift) * 0.049 + 1.5 * Math.sin(u * 0.037 + 0.4)) * 0.6 + Math.sin(u * 0.083 - (s - drift * 0.8) * 0.031) * 0.4;
export class Ghibli {
  readonly name = 'dust'; /** Where its front and its tail are, metres along the wind; 0 is the middle of the map. */ front = -1e5; tail = -2e5; /** 0 between two gusts, 1 in the worst one. */ k = 0; /** Metres the dust has blown since the start. */ blown = 0; time = 0; private at = 1e9; private stay = 150; private rng: Rng; private targets: number[] = []; /** How many have been sent. */ count = 0; /** Does a battle decide when it comes? */ private led = false; private clear = 1e9; private seen = { share: 0, t: 0, rate: 0 };
  /** dir: which way it moves (x, z), a step of one metre. */
  constructor(readonly def: DustDef, readonly dir: readonly [number, number], /** Slope of the sunlight. */ private slope: number) { this.rng = new Rng(def.seed); this.reset(); this.at = this.rng.range(...def.idle); this.move(); }
  /** A new battle: clear air, and new moments. */
  reset() { this.at = 1e9; this.count = 0; this.clear = 1e9; this.seen = { share: 0, t: 0, rate: 0 }; this.targets = this.def.when.map(([a, b]) => this.rng.range(a, b)); this.stay = this.rng.range(...this.def.last); this.move(); }
  private move() { const v = this.def.speed; this.front = (this.time - this.at) * v; this.tail = this.front - this.stay * v; }
  step(dt: number) {
    const t = (this.time += dt), r = this.rng; if (this.tail > GONE) { this.at = this.led ? 1e9 : t + r.range(...this.def.idle); this.stay = r.range(...this.def.last); this.clear = 0; } if (!this.near) this.clear += dt; this.move();
    const head = Math.exp(-Math.max(0, t - this.at) / 9), breath = 0.5 + 0.30 * Math.sin(t * 0.21 + 1.1) + 0.20 * Math.sin(t * 0.53); this.k = clamp01(Math.max(head, breath * 0.94)); this.blown += dt * (9 + 8 * this.k);
  }
  /** The battle decides when it comes. share: how far the battle has come; open: can both sides still win? It has to be seen coming, so it is sent off early: how quickly the battle goes tells when the moment will be there. */
  follow(share: number, open: boolean, time: number) {
    if (!this.led || time < this.seen.t) { this.led = true; this.reset(); } const s = this.seen, d = time - s.t; if (d < 5) return; const now = Math.max(0, share - s.share) / d, k = Math.min(0.12, 5 / Math.max(time, 5) + 0.04); s.rate = s.rate ? lerp(s.rate, now, k) : now; s.share = share; s.t = time; if (this.near || this.count >= this.targets.length || time < 60) return;
    const soon = share + ((s.rate + share / time) / 2) * WARNING; if (soon < this.targets[this.count] || this.clear < 8) return; if (this.count && !open) { this.count = this.targets.length; return; } this.count++; this.call(WARNING);
  }
  /** Sets it going: its front is this many seconds away from the middle of the map (below 0: it is already past it). */
  call(seconds: number) { this.at = this.time + seconds; this.move(); }
  along(p: { x: number; z: number }) { return p.x * this.dir[0] + p.z * this.dir[1]; }
  /** Metres one can make out a man in the thick of it. */ get sight() { return 1 / ((1 - this.k) / this.def.calm + this.k / this.def.gust); }
  /** How much of it is in the air here, 0 to 1. */ here(p: { x: number; z: number }) { const s = this.along(p); return clamp01((this.front - s) / FRONT) * clamp01((s - this.tail) / BACK); }
  /** Is there any to be seen at all? */ get near() { return this.front > -FAR && this.tail < GONE; }
  /** Seconds until it arrives here, or until it has passed; below 0 when there is nothing to say. */
  due(p: { x: number; z: number }) { return (this.along(p) - this.front) / this.def.speed; }
  over(p: { x: number; z: number }) { return (this.along(p) + BACK * 0.55 - this.tail) / this.def.speed; }
  /** One line beside the clock. */
  word(p: { x: number; z: number }) { const a = Math.ceil(this.due(p)), b = Math.ceil(this.over(p)); return a > 80 ? '' : a > 0 ? `Sandstorm in ${a} s` : b > 25 ? 'Sandstorm' : b > 0 ? 'The sandstorm is passing' : ''; }
  private laid(s: number) { return ramp(s - this.tail, BACK) - ramp(s - this.front + FRONT, FRONT); }
  /** Rooms under the ground: nothing of it gets in there. */
  still(p: V3) { for (const [x0, z0, x1, z1, y] of this.def.clear ?? []) if (p.y < y && p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1) return true; return false; }
  /** How much of it lies between two points. */
  depth(a: V3, b: V3) {
    const s0 = this.along(a), s1 = this.along(b); if (Math.min(s0, s1) > this.front || Math.max(s0, s1) < this.tail || (this.still(a) && this.still(b))) return 0; const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.hypot(dx, dy, dz), ds = s1 - s0;
    const g = Math.abs(ds) < 0.5 ? this.laid(s0 + 0.5) - this.laid(s0 - 0.5) : (this.laid(s1) - this.laid(s0)) / ds, y = (a.y - LOW) / HIGH, up = dy / HIGH, h = Math.abs(up) < 0.01 ? Math.min(1, Math.exp(-y)) : (rise(y + up) - rise(y)) / up, q = Math.min(1, 28 / Math.max(d, 1)), mx = a.x + dx * q, mz = a.z + dz * q; return (d * g * h * (1 + 0.24 * veil(mx * -this.dir[1] + mz * this.dir[0], mx * this.dir[0] + mz * this.dir[1], this.blown)) * LIMIT) / this.sight;
  }
  /** Light in it at a place: dark right behind the front, golden after a while, bright toward the end. */
  glow(p: { x: number; z: number }) { const v = this.def.speed, s = this.along(p), i = (this.front - s) / v, o = (s - this.tail) / v; return lerp(0.36, 1, smoothstep(2, 19, i)) * lerp(1.22, 1, smoothstep(2, 26, o)); }
  /** Share of the sun that reaches a place. Long before the dust itself, its shadow comes over the land. */
  sun(p: V3) { const s = this.along(p), a = s - this.front; if (a > 0) return lerp(0.10, 1, smoothstep(TALL * 0.74, TALL * 1.04, p.y + a * this.slope)); const b = s - this.tail; return b < 0 ? 1 : lerp(1, lerp(0.10, THROUGH, smoothstep(0, 190, -a)), smoothstep(0, 150, b)); }
  /** How much of the sky the wall hides, seen from here: 0 far away, 1 when one stands in it. */
  loom(p: { x: number; z: number }) { const a = this.along(p) - this.front, b = this.along(p) - this.tail; return a > 0 ? clamp(Math.atan2(TALL, a) / 1.57, 0, 1) : smoothstep(-260, 120, b); }
}
/** The same for the graphics card. Needs airColor and SUN_DIR. uLook[7]: front, tail, how thick (0 = none in sight), light in it | uLook[8]: colour of the light under it, metres of clear air round an eye that is under a roof | uLook[9]: how much of it is at the eye, how much the wall hides, metres blown, how hard it blows */
const f = (v: number) => v.toFixed(3);
export const DUST_GLSL = `
#define DUST
float dustRamp(float x, float r){ return x <= 0.0 ? 0.0 : x < r ? x * x / (2.0 * r) : x - 0.5 * r; } float dustRise(float x){ return x < 0.0 ? x : 1.0 - exp(-x); }
float dustLaid(float s){ return dustRamp(s - uLook[7].y, ${f(BACK)}) - dustRamp(s - uLook[7].x + ${f(FRONT)}, ${f(FRONT)}); }
vec2 dustWay(){ return -SUN_DIR.xz / length(SUN_DIR.xz); }
float dustVeil(vec2 p){ vec2 w = dustWay(); float u = dot(p, vec2(-w.y, w.x)), s = dot(p, w), b = uLook[9].z; return sin((s - b) * 0.049 + 1.5 * sin(u * 0.037 + 0.4)) * 0.6 + sin(u * 0.083 - (s - b * 0.8) * 0.031) * 0.4; }
/* how much of it lies along r */
float dust(vec3 r){ if (uLook[7].z <= 0.0) return 0.0; vec2 w = dustWay(); float s0 = dot(cameraPosition.xz, w), ds = dot(r.xz, w), s1 = s0 + ds; if (min(s0, s1) > uLook[7].x || max(s0, s1) < uLook[7].y) return 0.0; float d = length(r), g = abs(ds) < 0.5 ? dustLaid(s0 + 0.5) - dustLaid(s0 - 0.5) : (dustLaid(s1) - dustLaid(s0)) / ds, y = (cameraPosition.y - ${f(LOW)}) / ${f(HIGH)}, up = r.y / ${f(HIGH)}, h = abs(up) < 0.01 ? min(1.0, exp(-y)) : (dustRise(y + up) - dustRise(y)) / up;
  return max(0.0, d - uLook[8].a) * uLook[7].z * g * h * (1.0 + 0.24 * dustVeil(cameraPosition.xz + r.xz * min(1.0, 28.0 / max(d, 1.0)))); }
/* its colour in a direction: brown away from the sun, gold toward it, paler above, with veils that drift across */
vec3 dustColor(vec3 n){ float s = max(dot(n, SUN_DIR), 0.0), up = smoothstep(-0.25, 0.9, n.y), v = dustVeil(cameraPosition.xz + n.xz * 42.0) * (1.0 - abs(n.y)), late = smoothstep(0.38, 0.86, uLook[7].w); /* the sun finds its way in only after a while */ vec3 c = mix(vec3(0.430, 0.262, 0.138), vec3(0.735, 0.520, 0.318), 0.30 + 0.70 * up + 0.10 * v); c = mix(c, vec3(1.120, 0.800, 0.470), 0.62 * late * s * s * (0.55 + 0.45 * up)); c += vec3(1.0, 0.72, 0.40) * late * (0.40 * pow(s, 9.0) + 0.55 * pow(s, 60.0)); return c * (0.74 + 0.26 * late) * (1.0 + 0.07 * v) * uLook[7].w; }
/* share of the sun that gets through it */
float dustSun(vec3 p){ if (uLook[7].z <= 0.0) return 1.0; float s = dot(p.xz, dustWay()), a = s - uLook[7].x; if (a > 0.0) return mix(0.10, 1.0, smoothstep(${f(TALL * 0.74)}, ${f(TALL * 1.04)}, p.y + a * SUN_DIR.y / length(SUN_DIR.xz) + 16.0 * sin(dot(p.xz, vec2(0.021, 0.013))))); float b = s - uLook[7].y; return b < 0.0 ? 1.0 : mix(1.0, mix(0.10, ${f(THROUGH)}, smoothstep(0.0, 190.0, -a)), smoothstep(0.0, 150.0, b)); }
`;
