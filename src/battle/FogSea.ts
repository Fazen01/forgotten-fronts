import { lerp, smoothstep, type V3 } from '../core/math';
import { Rng } from '../core/Rng';
/** Fog that fills the valleys like a sea, sinks away and comes up again, each time a little lower. What one can see through it is worked out the same way for the player's picture and for the bots. */
export interface SeaDef { /** Metres one can make out a man inside it. */ sight: number; /** How high it stands: at the start, then each time it comes back (the last one goes on for good), and when it has sunk. */ tops: number[]; low: number; /** Seconds it stays up, stays away, and takes to climb or sink. */ up: [number, number]; away: [number, number]; turn: number; seed: number }
/** How quickly it thins out above its surface, per metre. */ const EDGE = 0.75;
/** Optical depth at which a man is just visible. */ export const LIMIT = 2.35;
export class FogSea {
  readonly name = 'fog'; /** Height of its surface, and how thick it is. */ top: number; thick: number; time = 0; private n = 0; private at = 0; private phase: 'up' | 'sink' | 'away' | 'rise' = 'up'; private next: number; private rng: Rng;
  constructor(readonly def: SeaDef) { this.rng = new Rng(def.seed); this.top = def.tops[0]; this.thick = LIMIT / def.sight; this.next = this.rng.range(...def.up); }
  /** What it does now, and for how many more seconds. */ get now() { return { phase: this.phase, left: this.next - this.at }; }
  /** One line for the clock: said a little before it turns, and while it moves. */
  get word(): string { const { phase, left } = this.now; return phase === 'up' ? (left < 15 ? 'The fog will sink soon' : 'Fog in the valleys') : phase === 'sink' ? 'The fog is sinking' : phase === 'rise' ? 'The fog is coming up' : left < 15 ? 'The fog will come up soon' : ''; }
  private peak(k: number) { const t = this.def.tops; return t[Math.min(k, t.length - 1)]; }
  step(dt: number) {
    const d = this.def, r = this.rng; this.time += dt; this.at += dt; if (this.at >= this.next) { this.at = 0; if (this.phase === 'up') { this.phase = 'sink'; this.next = d.turn; } else if (this.phase === 'sink') { this.phase = 'away'; this.next = r.range(...d.away); } else if (this.phase === 'away') { this.phase = 'rise'; this.n++; this.next = d.turn; } else { this.phase = 'up'; this.next = r.range(...d.up); } }
    const k = this.phase === 'up' ? 1 : this.phase === 'away' ? 0 : smoothstep(0, 1, this.at / this.next), h = this.phase === 'sink' ? 1 - k : k; this.top = lerp(d.low, this.peak(this.n), h) + 0.35 * Math.sin(this.time * 0.11) * h; this.thick = (LIMIT / d.sight) * lerp(0.42, 1, smoothstep(0, 0.35, h));
  }
  private below(y: number) { const t = y - this.top; return t < 0 ? this.thick * t : (this.thick / EDGE) * (1 - Math.exp(-t * EDGE)); }
  /** How much fog lies between two points. */
  depth(a: V3, b: V3) { const dy = b.y - a.y, d = Math.hypot(b.x - a.x, dy, b.z - a.z); return Math.abs(dy) < 0.05 ? d * this.thick * Math.min(1, Math.exp(-(a.y - this.top) * EDGE)) : (d * (this.below(b.y) - this.below(a.y))) / dy; }
}
/** The same for the graphics card. Needs airColor and SUN_DIR. uLook[6]: height of the surface, thickness, time. */
export const SEA_GLSL = `
#define SEA
float seaIn(float t){ float D = uLook[6].y; return t < 0.0 ? D * t : D / ${EDGE.toFixed(2)} * (1.0 - exp(-t * ${EDGE.toFixed(2)})); }
float seaWave(vec2 p){ float T = uLook[6].z; return (sin(p.x * 0.071 + T * 0.10 + 1.7 * sin(p.y * 0.031)) * sin(p.y * 0.064 - T * 0.07) + 0.6 * sin(p.x * 0.153 - p.y * 0.117 + T * 0.16) + 0.5 * sin(dot(p, vec2(0.023, 0.041)) - T * 0.05)); }
/* how much of it lies along r, and how the surface swells where the look meets it */
vec2 sea(vec3 r){ float y0 = cameraPosition.y - uLook[6].x, d = length(r), t = y0 > 0.0 && r.y < -1e-3 ? min(1.0, y0 / -r.y) : 1.0, w = seaWave(cameraPosition.xz + r.xz * t), a = y0 - w * 0.9 * smoothstep(-6.0, 1.0, y0); if (a > 14.0 && a + r.y > 14.0) return vec2(0.0, w); return vec2(abs(r.y) < 0.05 ? d * uLook[6].y * min(1.0, exp(-a * ${EDGE.toFixed(2)})) : d * (seaIn(a + r.y) - seaIn(a)) / r.y, w); }
vec3 seaColor(vec3 n, float w){ float s = max(dot(n, SUN_DIR), 0.0), k = smoothstep(-11.0, 2.0, cameraPosition.y - uLook[6].x); return mix(uLook[3].rgb * vec3(0.94, 0.97, 1.03), uLook[4].rgb, 0.10 + 0.62 * s * s * s) * mix(0.80, 1.10 + 0.075 * w, k); }
`;
