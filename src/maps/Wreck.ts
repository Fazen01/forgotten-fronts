import { lerp, smoothstep } from '../core/math';
import { noise } from './Land';
/** The broken ship: where its three models stand and how the sand lies under them. The numbers match bar() and the origins in tools/blender/laiva.py, because the sand is the floor of the holds. */
const V = [-60, -48, -44, -36, -28, -20, -14.5, -5.5, 0, 5.5, 14, 24, 32], H = [-4.0, -3.0, -2.6, -1.35, -0.62, 0.02, 0.4, 0.85, 1.0, 1.05, 1.12, 1.15, 1.0];
/** Height of the sand v metres along the ship, + towards the bow. */
export const bar = (v: number) => { if (v <= V[0]) return H[0]; for (let i = 1; i < V.length; i++) if (v <= V[i]) return lerp(H[i - 1], H[i], (v - V[i - 1]) / (V[i] - V[i - 1])); return H[H.length - 1]; };
/** A ship lying at (x, z), her bow towards (sin yaw, cos yaw). */
export function wreck(x: number, z: number, yaw: number) {
  const s = Math.sin(yaw), c = Math.cos(yaw), at = (u: number, v: number): [number, number] => [x + u * c + v * s, z - u * s + v * c];
  /** Across (+ = port side) and along the ship. */
  const local = (a: number, b: number): [number, number] => [(a - x) * c - (b - z) * s, (a - x) * s + (b - z) * c];
  return {
    at, local, parts: ([['laiva_a', -25], ['laiva_b', 13.5], ['laiva_c', 0]] as const).map(([name, v]) => ({ name, x: x + v * s, z: z + v * c, yaw: yaw - Math.PI / 2 })),
    /** The ground with the sand shaped to the hull; y = how it would be without the ship. */
    ground: (a: number, b: number, y: number) => { const [u, v] = local(a, b); if (Math.abs(u) > 17 || v < -58 || v > 33) return y; const k = smoothstep(15.5, 8.6, Math.abs(u)) * smoothstep(-57, -46, v) * smoothstep(32, 24, v); return y + (bar(v) + 0.05 * noise(a / 3.1, b / 3.1, 5) - y) * k; },
  };
}
