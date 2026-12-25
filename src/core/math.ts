export const clamp = (v: number, lo: number, hi: number) => (v < lo ? lo : v > hi ? hi : v);
export const clamp01 = (v: number) => clamp(v, 0, 1);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** Frame-rate independent smoothing toward a target. */
export const damp = (a: number, b: number, rate: number, dt: number) => lerp(a, b, 1 - Math.exp(-rate * dt));
export const smoothstep = (a: number, b: number, x: number) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** Move toward a target by at most `step`. */
export const approach = (a: number, b: number, step: number) => (a < b ? Math.min(b, a + step) : Math.max(b, a - step));
/** Wrap an angle to -PI..PI. */
export const wrapAngle = (a: number) => { a = (a + Math.PI) % (Math.PI * 2); return a < 0 ? a + Math.PI : a - Math.PI; };
export const approachAngle = (a: number, b: number, step: number) => { const d = wrapAngle(b - a); return Math.abs(d) <= step ? b : a + Math.sign(d) * step; };
/** Yaw that looks along (dx, dz); yaw 0 faces -Z. */
export const yawOf = (dx: number, dz: number) => Math.atan2(-dx, -dz);
export const DEG = Math.PI / 180;
export interface V3 { x: number; y: number; z: number }
export const dist2 = (a: V3, b: V3) => { const x = a.x - b.x, y = a.y - b.y, z = a.z - b.z; return x * x + y * y + z * z; };
export const dist = (a: V3, b: V3) => Math.sqrt(dist2(a, b));
