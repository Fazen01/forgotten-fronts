import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { smax, smin, vault, type Clay } from './clay';
import { mound, wild } from './palaceland';
import { RUIN } from './palaceplan';
/** The ruin on the mound: built broken, as a gentleman's garden wanted it a hundred and fifty years ago. A round tower with a stair in it, a wall one can walk on, a great pointed window that looks over the pond, and under it all a grotto from which a hidden stair climbs up into the middle of the ruin. u = metres east, v = metres north of the flag; all numbers in metres. */
const { hypot, abs, max, min, floor, atan2, PI } = Math;
type P3 = readonly [number, number, number];
/** Height of the ground at the flag. */ export const TOP = RUIN.y;
/** Where the grotto opens to the pond. */ export const MOUTH = { v: 18.2, y: 3.35, half: 1.75 } as const;
/** The chamber of the grotto. */ export const CAVE = { u: 0, v: 11.4, r: 4.3, y: 3.4 } as const;
/** The hidden stair: east, north, height of the step. */
export const grotto: readonly P3[] = [[-2.6, 11.4, 3.4], [-4.6, 11.2, 3.4], [-9.4, 7.8, 6.55], [-10.2, 1.4, 9.95], [-6.2, -0.4, 12.35], [-5.0, -0.5, TOP], [-3.6, -0.5, TOP]];
const HALF = 1.1;
/** The tower: middle, outer and inner half width, height of the way that leads out of it. */
export const TOWER = { u: 6.2, v: -4.6, out: 3.35, in: 2.4, up: 4.4 } as const;
/** The wall one can walk on, from the tower to the west, and the fallen stones at its end. */
export const WALK = { v: -5.4, half: 1.0, from: 3.2, to: -4.6, up: TOWER.up } as const;
const DOOR = atan2(-TOWER.v, -TOWER.u);
/** Nearest place on the hidden stair: [metres along it, to the side, height there, its length, metres beyond its ends]. */
export const along = (u: number, v: number): [number, number, number, number, number] => { let best = 1e9, at = 0, y = 0, s = 0, over = 0; const n = grotto.length; for (let i = 0; i + 1 < n; i++) { const [ax, az, ay] = grotto[i], [bx, bz, by] = grotto[i + 1], dx = bx - ax, dz = bz - az, L = hypot(dx, dz), q = ((u - ax) * dx + (v - az) * dz) / (L * L), t = clamp01(q), d = hypot(u - ax - dx * t, v - az - dz * t); if (d < best) { best = d; at = s + t * L; y = lerp(ay, by, t); over = i === 0 && q < 0 ? -q * L : i === n - 2 && q > 1 ? (q - 1) * L : 0; } s += L; } return [at, best, y, s, over]; };
/** How far a spot lies from the edge of the rock on the plan, negative inside. */
export const bodyRim = (u: number, v: number) => { const [, o] = along(u, v); return min(hypot(u, v - CAVE.v) - 6.6, o - 3.1, max(abs(u) - 5.6, abs(v - 15.2) - 3.2)) + 0.5 * noise(u / 3.1, v / 3.1, 791); };
export const covered = (x: number, z: number) => { const u = x - RUIN.x, v = RUIN.z - z; return abs(u) < 16 && abs(v) < 26 && bodyRim(u, v) < -0.7; };
const land = (x: number, z: number) => mound(x, z, wild(x, z));
const tread = (y: number) => { const q = (y - 3.4) / 0.27, k = floor(q); return 3.4 + (k + smoothstep(0.6, 1, q - k)) * 0.27; };
const step = (y: number) => { const q = y / 0.275, k = floor(q); return (k + smoothstep(0.66, 1, q - k)) * 0.275; };
/** Pointed opening: s to the side, y above its sill. */
const gothic = (s: number, y: number, half: number, spring: number) => (y < spring ? abs(s) - half : hypot(abs(s) + half * 0.75, y - spring) - half * 1.75);
const worn = (x: number, y: number, z: number) => 0.05 * noise(x / 1.3 + y / 1.7, z / 1.3 - y / 1.4, 792) + 0.12 * smoothstep(0.35, 0.8, noise(x / 1.9 + y / 2.1, z / 1.9 + y / 1.7, 793));
/** Rows of hewn stone on the walls: the joints lie a little deeper. */
const rows = (h: number) => 0.035 * smoothstep(0.42, 0.5, abs((h / 0.52) % 1 - 0.5));
/** Layers in the rock: some stand out, some are worn away. */
const ledges = (x: number, y: number, z: number) => { let o = 0; for (const [size, much, seed] of [[1.5, 0.75, 811], [0.6, 0.28, 812]] as const) { const q = (y + 0.9 * noise(x / 6, z / 6, seed + 5)) / size, k = floor(q), f = q - k, w = smoothstep(-0.3, 0.5, noise(x / 3.2 + k * 5.3, z / 3.2 - k * 3.1, seed)); o += much * w * (smoothstep(0, 0.16, f) - smoothstep(0.4, 1, f)); } return o + 0.55 * smoothstep(0.12, 0, abs(noise(x / 2.6, z / 2.6, 813))) * -1; };
const rock = (x: number, y: number, z: number, u: number, v: number) => {
  const e = bodyRim(u, v); if (e > 1.6) return min(e, 3); const n = 0.34 * noise(x / 2.2, z / 2.2 + y / 1.9, 794) + 0.14 * noise(x / 0.8 + y, z / 0.8, 795), crag = smoothstep(13, 16.5, v) * smoothstep(5.8, 2.6, abs(u)), g = land(x, z), top = g + 0.10 + 0.10 * noise(x / 1.4, z / 1.4, 796) * (1 + 3 * crag) + crag * max(0, 7.8 + 1.1 * noise(x / 2.4, z / 2.4, 797) - g);
  let d = smax((e + n * smoothstep(0.4, 2, abs(y - top) + crag * 2) + (0.16 * (y - 4) - ledges(x, y, z)) * crag * smoothstep(14, 17, v)) * 0.75, (y - top) * 0.92, 0.3);
  /* the grotto */ const q = hypot(u * 0.94, v - CAVE.v), wall = q - CAVE.r - 0.5 * noise(u / 1.5, v / 1.5 + y / 1.6, 798), dome = y - CAVE.y - 3.7 + 0.16 * q * q * 0.9 - 0.5 * noise(x / 1.1, z / 1.1, 799), drip = 0.34 * smoothstep(0.35, 0.8, noise(x / 0.62, z / 0.62, 800)) * smoothstep(1.7, 3, y - CAVE.y); let c = max(smax(wall, dome, 0.7) + drip, CAVE.y - y);
  /* a bench of rock along the wall */ c = max(c, min(9, -max(CAVE.r - 0.75 - q, y - CAVE.y - 0.46, abs(u) < 2.2 && v > CAVE.v ? 1 : -1, u < -2.4 && abs(v - CAVE.v) < 1.8 ? 1 : -1)));
  { const f = MOUTH.y + 0.05 * clamp01((MOUTH.v - v) / 4), s = u - 0.5 * noise(v / 3, 1, 801); c = min(c, max(vault(s, y - f, MOUTH.half + 0.3 * noise(v / 1.3, y / 1.2, 802) + 0.25 * smoothstep(15, 18.5, v), 1.45), f - y, CAVE.v - v, v - 24)); }
  { const [s, o, sy, L, over] = along(u, v), f = s > 1.8 && s < L - 1.3 ? tread(sy) : sy; if (o < HALF + 3) { c = min(c, max(vault(o, y - f, HALF, 1.35), (f - y) * 0.9, over - 0.4)); /* the last steps lie under the open sky */ c = min(c, max(o - HALF - 0.06 * max(0, y - TOP), (f - y) * 0.9, L - 6.6 - s, over - 1)); } }
  return max(d, -c - 0.05 * noise(x / 0.7, z / 0.7 + y / 0.6, 803));
};
const walls = (x: number, y: number, z: number, u: number, v: number) => {
  const h = y - TOP; if (h < -3 || h > 12) return 3; let d = 3;
  /* the tower */ { const a = u - TOWER.u, b = v - TOWER.v, r = hypot(a, b); if (r < 6) {
    const t = atan2(b, a), top = 7.4 + 1.5 * Math.cos(t + 0.9) + 0.7 * noise(Math.cos(t) * 2.6, Math.sin(t) * 2.6, 804) + 0.45 * smoothstep(0.1, 0.4, noise(t * 3, 5, 805)), foot = 0.22 * smoothstep(1.1, 0.6, h) + 0.12 * smoothstep(5.0, 5.1, h) * smoothstep(5.5, 5.4, h); let k = max(r - TOWER.out - foot + rows(h) + worn(x, y, z), h - top);
    /* turned from the door against the clock's way round: 0 at the door, 1 where the wall begins */ const g = (((DOOR - 0.42 - t) % (2 * PI)) + 2 * PI) % (2 * PI), full = 2 * PI - 0.84 - 0.62, up = g < full ? step((g / full) * TOWER.up) : g < full + 0.80 ? TOWER.up : 0, inn = max(r - TOWER.in, up + 0.05 - h, 0.42 - r); /* newel */ const rail = max(abs(g - full - 0.80) * r - 0.13, h - TOWER.up - 1.0, -h); k = max(k, -max(inn, -rail));
    if (r < TOWER.in && r > 0.3 && h < -0.2) k = min(k, h);
    /* door, way out to the wall, slits */ const D = (t0: number) => { const p = a * Math.cos(t0) + b * Math.sin(t0), q = -a * Math.sin(t0) + b * Math.cos(t0); return [p, q]; };
    { const [p, q] = D(DOOR); k = max(k, -max(gothic(q, h - 0.05, 0.82, 1.35), 0.05 - h, 1.6 - p, p - 5)); } { const [p, q] = D(PI + 0.06); k = max(k, -max(gothic(q, h - TOWER.up - 0.05, 0.78, 1.3), TOWER.up + 0.05 - h, 1.5 - p, p - 5)); } for (const [t0, s0] of [[0.9, 3.0], [-0.5, 1.7], [-1.7, 4.6], [2.0, 5.4]] as const) { const [p, q] = D(t0); k = max(k, -max(gothic(q, h - s0, 0.20 + 0.14 * max(0, TOWER.out - p), 0.9), s0 - h, 1.6 - p)); }
    d = min(d, k); } }
  /* the wall with the way on it, two arches below, its outer edge a little higher */ { const w = WALK, s = u, o = v - w.v, end = w.to - 0.4 * noise(h / 1.1, 3, 806), top = w.up + (o < -w.half + 0.42 ? 0.62 + 0.45 * noise(s / 1.2, 7, 807) : 0) - 0.03; let k = max(abs(o) - w.half - 0.14 * smoothstep(0.9, 0.5, h) + rows(h) + worn(x, y, z), h - top, s - w.from - 0.6, end - s); for (const c of [1.0, -2.3]) k = max(k, -max(gothic(s - c, h, 1.05, 1.6), -h)); d = min(d, k);
    /* fallen stones one can climb */ if (s < w.to + 1.6 && s > -13) { const f = w.up * clamp01((s + 11.6) / 7.0), lump = 0.30 * noise(x / 1.0, z / 1.0, 808) + 0.18 * noise(x / 0.5, z / 0.5 + y, 809), side = abs(o + 0.2) - 1.3; d = min(d, max((h - f - lump * clamp01(f) + 0.75 * max(0, side)) * 0.78, s - w.to - 1.2, -12.2 - s, side - 3.4)); } }
  /* the great window to the pond */ { const o = v - 6.9, s = u + 0.4, top = 8.9 - 0.62 * abs(s - 0.4) - 0.045 * s * s + 0.8 * noise(s / 1.5, 9, 810) - 2.4 * smoothstep(3.4, 4.6, s); let k = max(abs(o) - 0.52 - 0.18 * smoothstep(0.8, 0.45, h) + rows(h) + worn(x, y, z), h - top, abs(s) - 6.2); const win = gothic(s, h - 0.95, 1.75, 2.5), stem = max(abs(s) - 0.17, h - 4.0), ring = abs(hypot(s, h - 4.75) - 0.78) - 0.16; let hole = max(win, -min(max(stem, abs(o) - 0.24), max(ring, abs(o) - 0.24))); hole = max(hole, 0.95 - h); for (const c of [-4.0, 4.0]) hole = min(hole, max(gothic(s - c, h - 1.15, 0.6, 1.5), 1.15 - h)); /* the frame is cut in steps */ k = max(k, -hole, -max(win - 0.26, 0.95 - h, 0.22 - o)); d = min(d, k);
    for (const c of [-6.0, -2.5, 2.5, 6.0]) d = min(d, max(abs(s - c) - 0.42, o - 1.25 + 0.42 * max(0, h - 1.6), -o, h - min(top - 0.4, 5.2))); }
  /* blocks and drums that lie about */ for (const [p, q, r, a, k] of [[-7.6, 3.6, 0.5, 0.5, 0], [-6.8, 4.6, 0.36, 1.2, 0], [2.6, 3.3, 0.48, 0.2, 1], [8.0, 3.8, 0.55, 0.9, 0], [3.6, 4.6, 0.42, 2.0, 1]] as const) { const A = (u - p) * Math.cos(a) + (v - q) * Math.sin(a), B = -(u - p) * Math.sin(a) + (v - q) * Math.cos(a); d = min(d, k ? max(hypot(B, h - r + 0.12) - r, abs(A) - r * 1.3) : max(abs(A) - r * 1.7, abs(B) - r, h - r * 1.35) + 0.03); }
  return d;
};
const shape = (x: number, y: number, z: number) => { const u = x - RUIN.x, v = RUIN.z - z; return min(rock(x, y, z, u, v), walls(x, y, z, u, v)); };
export const sculpture: Clay = {
  key: 'ruin', dark: [0.34, 0.66], lo: [RUIN.x - 16, 1.2, RUIN.z - 22], hi: [RUIN.x + 12, 24, RUIN.z + 10], step: 0.17, tris: 52000, f: shape, hollow: covered,
  mat: (x, y, z, _nx, ny) => { const u = x - RUIN.x, v = RUIN.z - z, h = y - TOP, [s, o, sy, L] = along(u, v); if (s > 1.2 && s < L - 0.4 && o < HALF + 0.35 && y < sy + 3 && y > sy - 0.5 && ny > 0.5) return 'grottostep'; if (rock(x, y, z, u, v) < walls(x, y, z, u, v)) { const g = land(x, z); if (y > g - 0.35 && ny > 0.55) return 'ruinmoss'; return ny > 0.6 && y < MOUTH.y + 0.4 ? 'grottofloor' : 'grottorock'; } if (ny > 0.6 && h > 0.6) { const a = hypot(u - TOWER.u, v - TOWER.v); return a < TOWER.in + 0.3 || (h > WALK.up - 0.4 && h < WALK.up + 0.3) ? 'grottostep' : 'ruinmoss'; } return 'ruinstone'; },
};
void smin;
