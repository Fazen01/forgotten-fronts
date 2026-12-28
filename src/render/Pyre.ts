import * as THREE from 'three';
import { Rng } from '../core/Rng';
import type { V3 } from '../core/math';
/** Burning houses: tall columns of smoke that are seen across the whole map, and flames. Everything moves by itself on the graphics card, so it costs one draw call and no thinking. */
export class Pyre {
  readonly group = new THREE.Group(); private rows: number[][] = []; private r = new Rng(31); private t = { value: 0 }; /** 0 = nothing to see, 1 = burns. */ readonly on = { value: 1 }; /** How high the smoke has climbed so far, in metres. */ readonly rise = { value: 1e6 }; readonly glow: { at: V3; power: number }[] = [];
  constructor(private sun: THREE.Vector3) {}
  /** A column of smoke, high metres tall. k = how wide and thick. dark: 1 = oily black, 0 = pale. */
  column(at: V3, high = 90, k = 1, dark = 0.8) { const n = Math.round(30 * Math.sqrt(high / 90)); for (let i = 0; i < n; i++) this.rows.push([at.x + this.r.gauss(0.8 * k), at.y, at.z + this.r.gauss(0.8 * k), 0, i / n, high, k, dark, this.r.next(), this.r.range(0.85, 1.2), high / 5.2, 0]); }
  /** Fire that stays in one place. r = how far it spreads. */
  fire(at: V3, r = 0.7, size = 1) { const n = Math.round(9 + r * 5); for (let i = 0; i < n; i++) { const a = this.r.range(0, 6.28), d = Math.sqrt(this.r.next()) * r; this.rows.push([at.x + Math.cos(a) * d, at.y, at.z + Math.sin(a) * d, 1, this.r.next(), 1.9 * size * this.r.range(0.7, 1.25), size, 0, this.r.next(), this.r.range(0.7, 1.3), this.r.range(0.55, 0.95), 0]); } for (let i = 0; i < 4; i++) this.rows.push([at.x + this.r.gauss(r * 0.5), at.y + 0.3, at.z + this.r.gauss(r * 0.5), 2, this.r.next(), this.r.range(3, 8), 1, 0, this.r.next(), this.r.range(0.6, 1.4), this.r.range(1.4, 2.8), 0]); this.glow.push({ at: { x: at.x, y: at.y + 0.8, z: at.z }, power: 9 * size }); }
  /** Call once everything that burns is known. tex: the picture sheet of the effects. */
  finish(tex: THREE.Texture, wind: { x: number; z: number }) {
    const n = this.rows.length; if (!n) return; this.rows.sort((a, b) => a[3] - b[3]); const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; for (const [k, o] of [['iA', 0], ['iB', 4], ['iC', 8]] as const) g.setAttribute(k, new THREE.InstancedBufferAttribute(Float32Array.from({ length: n * 4 }, (_, i) => this.rows[i >> 2][o + (i & 3)]), 4));
    const m = new THREE.ShaderMaterial({ fog: true, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), t: { value: tex }, time: this.t, on: this.on, rise: this.rise, sunD: { value: this.sun }, wind: { value: new THREE.Vector2(wind.x, wind.z) } },
      vertexShader: `#include <fog_pars_vertex>
        attribute vec4 iA, iB, iC; uniform float time, on, rise; uniform vec2 wind; uniform vec3 sunD; varying vec2 vU; varying vec4 vC; varying float vAdd;
        void main(){ float f = fract(iB.x + time / iC.z), s = 1.0, a = 1.0, roll = iC.x * 6.28 + time * 0.12 * (iC.x - 0.5), cell; vec3 p = iA.xyz, c; vec2 q = position.xy; vAdd = 0.0; float cyc = floor(iB.x + time / iC.z), r = fract(iC.x * 7.3 + cyc * 0.618);
          if (iA.w < 0.5) { float h = iB.y * pow(f, 0.82); s = iB.z * (2.2 + h * 0.21) * iC.y * 1.6; p += vec3(wind.x * h * h * 0.0062 + sin(h * 0.09 + r * 6.0 + time * 0.1) * h * 0.045, h, wind.y * h * h * 0.0062 + cos(h * 0.075 + r * 5.0) * h * 0.045); a = smoothstep(0.0, 0.05, f) * (1.0 - smoothstep(0.45, 1.0, f)) * 0.74 * (1.0 - smoothstep(rise - 9.0, rise, h)); cell = floor(r * 3.99); float up = clamp(f * 1.6, 0.0, 1.0); c = mix(mix(vec3(0.17), vec3(0.025, 0.023, 0.022), iB.w), mix(vec3(0.42, 0.42, 0.43), vec3(0.15, 0.145, 0.145), iB.w), up); vec3 side = (viewMatrix * vec4(sunD, 0.0)).xyz; c *= 0.75 + 0.75 * dot(normalize(side.xy + 1e-4), q * 1.6) * 0.6 + 0.25 * sunD.y; c += vec3(1.6, 0.55, 0.12) * exp(-h * 0.7) * 0.5; }
          else if (iA.w < 1.5) { s = iB.z * iC.y * (0.55 + 0.75 * sin(3.14 * min(1.0, f * 1.25 + 0.12))); p += vec3(wind.x * f * 0.5 + (r - 0.5) * 0.5 * f, iB.y * f, wind.y * f * 0.5 + (fract(r * 9.0) - 0.5) * 0.5 * f); a = smoothstep(0.0, 0.12, f) * (1.0 - smoothstep(0.5, 1.0, f)); cell = 4.0 + floor(r * 3.99); c = mix(vec3(6.4, 3.1, 1.0), vec3(3.4, 0.9, 0.16), f); vAdd = 0.88; roll *= 0.25; }
          else { s = 0.045 * iC.y; p += vec3(wind.x * f * 3.0 + sin(time * 2.0 + r * 20.0) * f * 0.7, iB.y * f, wind.y * f * 3.0 + cos(time * 1.7 + r * 30.0) * f * 0.7); a = 1.0 - f * f; cell = 9.0; c = vec3(9.0, 3.6, 0.8); vAdd = 1.0; }
          a *= on; float k = sin(roll), l = cos(roll); vec4 mvPosition = viewMatrix * vec4(p, 1.0); if (iA.w < 0.5) a *= smoothstep(0.5, 6.0, -mvPosition.z); mvPosition.xy += mat2(l, k, -k, l) * q * s; gl_Position = projectionMatrix * mvPosition; vU = (vec2(mod(cell, 4.0), 3.0 - floor(cell / 4.0)) + q * 0.98 + 0.5) * 0.25; vC = vec4(c, a);
          #include <fog_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <fog_pars_fragment>
        uniform sampler2D t; varying vec2 vU; varying vec4 vC; varying float vAdd; void main(){ vec4 x = texture2D(t, vU); float a = x.a * vC.a; if (a < 0.004) discard; vec3 c = x.rgb * vC.rgb;
        #ifdef USE_FOG
        float f = fogAmount(vFogRay); c = mix(c, airColor(normalize(vFogRay)) * (1.0 - vAdd), f);
        #endif
        gl_FragColor = vec4(c * a, a * (1.0 - vAdd)); }` });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 1990; mesh.name = 'pyre'; this.group.add(mesh);
  }
  frame(dt: number) { this.t.value += dt; }
}
