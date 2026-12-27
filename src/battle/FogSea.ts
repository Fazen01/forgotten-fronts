import { lerp, smoothstep, type V3 } from '../core/math';
/** Morning mist in the valleys: thin and low, one sees the ground through it. It is there when the battle begins, dissolves once and does not come back. What one can see through it is worked out the same way for the player's picture and for the bots. */
export interface SeaDef { /** Metres one can make out a man inside it. */ sight: number; /** How high it stands, and how low it has sunk when the last of it is gone. */ top: number; low: number; /** Seconds it stays, and seconds it takes to dissolve. */ stays: number; turn: number }
/** How quickly it thins out above its surface, per metre: a soft top, not the surface of a lake. */ const EDGE = 0.3;
/** Optical depth at which a man is just visible. */ export const LIMIT = 2.35;
export class FogSea {
  readonly name = 'fog'; /** Height of its surface, and how thick it is. */ top: number; thick: number; time = 0;
  constructor(readonly def: SeaDef) { this.top = def.top; this.thick = LIMIT / def.sight; }
  /** 1 = the whole of it, 0 = gone. */ get left() { return 1 - smoothstep(0, 1, (this.time - this.def.stays) / this.def.turn); }
  /** One line for the clock. */
  get word(): string { const t = this.time - this.def.stays; return t < 0 ? 'Morning mist' : t < this.def.turn ? 'The mist is lifting' : ''; }
  step(dt: number) { this.time += dt; const d = this.def, k = this.left; this.top = lerp(d.low, d.top, k) + 0.35 * Math.sin(this.time * 0.11) * k; this.thick = k > 0 ? (LIMIT / d.sight) * smoothstep(0, 0.7, k) : 0; }
  private below(y: number) { const t = y - this.top; return t < 0 ? this.thick * t : (this.thick / EDGE) * (1 - Math.exp(-t * EDGE)); }
  /** How much mist lies between two points. */
  depth(a: V3, b: V3) { if (!this.thick) return 0; const dy = b.y - a.y, d = Math.hypot(b.x - a.x, dy, b.z - a.z); return Math.abs(dy) < 0.05 ? d * this.thick * Math.min(1, Math.exp(-(a.y - this.top) * EDGE)) : (d * (this.below(b.y) - this.below(a.y))) / dy; }
}
/** The same for the graphics card. Needs airColor and SUN_DIR. uLook[6]: height of the surface, thickness, time. */
export const SEA_GLSL = `
#define SEA
float seaIn(float t){ float D = uLook[6].y; return t < 0.0 ? D * t : D / ${EDGE.toFixed(2)} * (1.0 - exp(-t * ${EDGE.toFixed(2)})); }
float seaWave(vec2 p){ float T = uLook[6].z; return (sin(p.x * 0.071 + T * 0.10 + 1.7 * sin(p.y * 0.031)) * sin(p.y * 0.064 - T * 0.07) + 0.6 * sin(p.x * 0.153 - p.y * 0.117 + T * 0.16) + 0.5 * sin(dot(p, vec2(0.023, 0.041)) - T * 0.05)); }
/* how much of it lies along r, and how the banks swell where the look goes through them: it lies thicker here and thinner there */
vec2 sea(vec3 r){ if (uLook[6].y < 1e-5) return vec2(0.0); float y0 = cameraPosition.y - uLook[6].x; if (y0 > 18.0 && y0 + r.y > 18.0) return vec2(0.0); float d = length(r), t = y0 > 0.0 && r.y < -1e-3 ? min(1.0, (y0 + 1.5) / -r.y) : 1.0, w = seaWave(cameraPosition.xz + r.xz * t), a = y0 - w * 0.8 * smoothstep(-5.0, 2.0, y0);
  return vec2((1.0 + 0.30 * clamp(w, -1.8, 1.8)) * (abs(r.y) < 0.05 ? d * uLook[6].y * min(1.0, exp(-a * ${EDGE.toFixed(2)})) : d * (seaIn(a + r.y) - seaIn(a)) / r.y), w); }
/* pale and cool, only towards the sun warm: light that comes through from behind */
vec3 seaColor(vec3 n, float w){ float s = max(dot(n, SUN_DIR), 0.0), s4 = s * s * s * s; return mix(uLook[3].rgb * vec3(0.93, 0.98, 1.05), uLook[4].rgb, 0.04 + 0.30 * s4 + 0.25 * s4 * s4 * s4) * (0.98 + 0.05 * w); }
`;
