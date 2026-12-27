import * as THREE from 'three';
import { STRIDE, type Snow } from '../physics/Snow';
import type { Heightfield } from '../physics/Heightfield';
import type { Quality } from './Pipeline';
import type { Terrain } from './Terrain';
const BLOCK = 64, BATCH = 4096, FLOATS = 14;
/** Turns marks into a picture of how far the snow is pressed down. The deepest mark wins, so drawing one twice changes nothing. */
const paint = (far: boolean) => new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false, transparent: true, toneMapped: false, blending: THREE.CustomBlending, blendEquation: far ? THREE.MaxEquation : THREE.MinEquation, blendEquationAlpha: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, defines: far ? { FAR: 1 } : {}, uniforms: { uWin: { value: new THREE.Vector4() }, uSize: { value: 1 }, uPad: { value: far ? 0.45 : 0.03 } },
  vertexShader: `attribute vec4 iA, iB, iC; attribute vec2 iO; uniform float uSize, uPad; varying vec2 vP, vWld; varying vec4 vB, vC; varying float vK;
    void main(){ vec2 o = position.xy * (iC.w + uPad); vWld = iA.xy + o; float s = sin(iA.z), c = cos(iA.z); vP = vec2(o.x * c - o.y * s, -(o.x * s + o.y * c)); vB = iB; vC = iC; vK = iA.w; gl_Position = vec4((vWld / uSize + iO) * 2.0 - 1.0, 0.0, 1.0); }`,
  fragmentShader: `varying vec2 vP, vWld; varying vec4 vB, vC; varying float vK; uniform vec4 uWin;
    float h21(vec2 p){ p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
    float oval(vec2 p, vec2 r){ float k = length(p / r); return (k - 1.0) * k * min(r.x, r.y) / max(k, 0.3); }
    void main(){
      if (vWld.x < uWin.x || vWld.y < uWin.y || vWld.x >= uWin.z || vWld.y >= uWin.w) discard;
      vec2 p = vP, r = vB.yx; float n = vn(vWld * 21.0) * 0.6 + vn(vWld * 47.0) * 0.4 - 0.5, soft = clamp(vB.z / 0.14, 0.0, 1.0), sd, dep = 1.0, rim = 1.0, dirt = 0.0, edge = 0.012 + 0.006 * soft;
      if (vK < 0.5) { float side = vC.z > 0.5 ? 1.0 : -1.0, a = oval(p - vec2(-0.006 * side, 0.36 * r.y), vec2(r.x, 0.64 * r.y)), b = oval(p + vec2(0.0, 0.60 * r.y), vec2(r.x * 0.80, 0.42 * r.y)), k = 0.022 + 0.03 * soft, h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); sd = mix(b, a, h) - k * h * (1.0 - h) + n * 0.022 * soft; dep = 0.90 + 0.10 * smoothstep(-0.2, 0.6, abs(p.y / r.y)) + n * 0.12; }
      else if (vK < 1.5) { float k = length(p / r); sd = (k - 1.0) * min(r.x, r.y) + n * 0.05; dep = (1.0 - smoothstep(0.35, 1.08, k + n * 0.2)) * (0.92 + n * 0.3); edge = 0.03; }
      else if (vK < 2.5) { sd = abs(p.x) - r.x + n * 0.03; dep = step(abs(p.y), r.y) * (0.82 + 0.18 * smoothstep(-0.35, 0.35, sin((p.y + vC.z) * 48.3)) + n * 0.10); rim = step(abs(p.y), r.y); }
      else if (vK < 3.5) { float k = length(p) / r.x; vec2 d = p / max(length(p), 1e-3); k *= 0.86 + 0.32 * vn(d * 2.2 + vC.z) + 0.10 * vn(d * 7.0 + vC.z); sd = (k - 1.0) * r.x; dep = 1.0 - smoothstep(0.18, 1.0, k + n * 0.12); rim = 0.0; edge = 0.3; dirt = max(1.0 - smoothstep(0.30, 0.86, k + n * 0.5), step(0.74, vn(vWld * 8.0 + vC.z)) * step(0.45, vn(vWld * 31.0)) * smoothstep(1.9, 0.7, k)) * vC.y; }
      else if (vK < 4.5) { vec2 q = vec2(p.x, max(abs(p.y) - r.y + r.x, 0.0)); sd = length(q) - r.x + n * 0.02; dep = 0.85 + n * 0.4; }
      else { sd = length(p) - r.x; dep = 1.0 - 0.6 * length(p) / r.x; edge = 0.01; }
      if (vK < 2.5 || vK > 3.5) dirt = vC.y * (1.0 - smoothstep(-0.03, 0.03, sd)) * clamp(0.8 + n * 0.9, 0.0, 1.0);
      #ifdef FAR
        float f = 1.0 - smoothstep(-0.10, 0.16, sd), near = 1.0 - smoothstep(0.26, 0.42, sd); gl_FragColor = vec4(f * vB.z * dep / 0.3, f * vC.x, dirt, near);
      #else
        float f = 1.0 - smoothstep(-edge, edge, sd), up = vK > 2.5 && vK < 3.5 ? smoothstep(-0.12, 0.05, sd / r.x) * smoothstep(0.75, 0.05, sd / r.x) * (0.18 + 0.95 * vn(vWld * 5.0 + vC.z) + n * 0.55) : exp(-max(sd, 0.0) * 26.0) * smoothstep(-0.004, 0.022, sd) * (0.60 + n * 1.3) * rim; gl_FragColor = vec4(-vB.z * dep * f, -vC.x * f, -dirt, max(0.0, up * vB.w));
      #endif
    }`,
});
/** A square metre of ground with k x k faces and a short apron that hides cracks toward its neighbours. */
function tile(k: number) {
  const w = k + 1, p: number[] = [], o: number[] = []; for (let b = 0; b < w; b++) for (let a = 0; a < w; a++) p.push(a / k, 0, b / k); for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) { const v = b * w + a; o.push(v, v + w, v + 1, v + 1, v + w, v + w + 1); }
  for (let e = 0; e < 4; e++) { const s = p.length / 3; for (let i = 0; i < w; i++) { const u = i / k; p.push(e < 2 ? u : e - 2, -0.12, e < 2 ? e : u); } for (let i = 0; i < k; i++) { const t = (j: number) => (e < 2 ? (e ? k * w : 0) + j : j * w + (e - 2) * k), q = [t(i), t(i + 1), s + i, s + i, t(i + 1), s + i + 1]; if (e === 1 || e === 2) q.reverse(); o.push(...q); } }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(o); return g;
}
/** Draws every mark in the snow. Around the player it keeps a sharp picture that moves along with him and really dents the ground; the rest of the map gets a coarse one, so trails can be seen from afar. */
export class SnowView {
  readonly group = new THREE.Group(); private near!: THREE.WebGLRenderTarget; private far: THREE.WebGLRenderTarget; private mats = [paint(false), paint(true)]; private geo: THREE.InstancedBufferGeometry; private buf: THREE.InstancedInterleavedBuffer; private scene = new THREE.Scene(); private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private quad: THREE.Mesh; private n = 0; private size = 51.2; private block = 1.6; private bx = 1e9; private bz = 1e9; private late: number[] = []; private wide: number[] = []; private wait = 0; private pause = 0;
  private lods: { mesh: THREE.Mesh; geo: THREE.InstancedBufferGeometry; buf: THREE.InstancedInterleavedBuffer; count: number }[] = []; private list: number[] = []; private shape = new Float32Array(0); private key = ''; private reach = 0; private fr = new THREE.Frustum(); private pm = new THREE.Matrix4(); private ball = new THREE.Sphere(new THREE.Vector3(), 0.95); stats = { drawn: 0, tiles: 0 };
  constructor(private gl: THREE.WebGLRenderer, private snow: Snow, private hf: Heightfield, private terrain: Terrain, sun: THREE.Vector3, q: Quality) {
    this.group.name = 'snow'; terrain.marks.uSunD.value.copy(sun); const g = (this.geo = new THREE.InstancedBufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const b = (this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(BATCH * FLOATS), FLOATS)); b.setUsage(THREE.DynamicDrawUsage); [['iA', 4, 0], ['iB', 4, 4], ['iC', 4, 8], ['iO', 2, 12]].forEach(([k, n, o]) => g.setAttribute(k as string, new THREE.InterleavedBufferAttribute(b, n as number, o as number)));
    this.quad = new THREE.Mesh(g, this.mats[0]); this.quad.frustumCulled = false; this.scene.add(this.quad); this.far = new THREE.WebGLRenderTarget(2048, 2048, { depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: 4 }); terrain.marks.tTrail.value = this.far.texture;
    [24, 12].forEach((k, i) => { const geo = tile(k), max = i ? 520 : 160, buf = new THREE.InstancedInterleavedBuffer(new Float32Array(max * FLOATS), FLOATS); buf.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('iCell', new THREE.InterleavedBufferAttribute(buf, 2, 0)); geo.setAttribute('iH', new THREE.InterleavedBufferAttribute(buf, 4, 2)); geo.setAttribute('iNx', new THREE.InterleavedBufferAttribute(buf, 4, 6)); geo.setAttribute('iNz', new THREE.InterleavedBufferAttribute(buf, 4, 10)); geo.instanceCount = 1; const mesh = new THREE.Mesh(geo, terrain.fine); mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.renderOrder = 5; mesh.visible = false; this.group.add(mesh); this.lods.push({ mesh, geo, buf, count: max }); });
    this.wipe(this.far); this.setQuality(q);
  }
  setQuality(q: Quality) { const n = q.dents > 1 ? 2048 : 1024, m = this.terrain.marks; this.size = q.dents > 1 ? 51.2 : 40.96; this.block = (this.size / n) * BLOCK; this.near?.dispose(); this.near = new THREE.WebGLRenderTarget(n, n, { type: THREE.HalfFloatType, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }); m.tDent.value = this.near.texture; m.uDent.value.set(this.size, this.size / n, 1e6, 1e6); this.reach = q.dents ? 11 : 0; m.uFine.value.set(q.dents > 1 ? 7 : q.dents ? 5 : 3, q.dents ? 1 : 0, Math.max(0.01, this.reach)); this.bx = this.bz = 1e9; this.key = ''; if (!q.dents) { this.terrain.cut([]); this.list = []; for (const l of this.lods) l.mesh.visible = false; } }
  /** Empty a picture, or only part of it. */
  private wipe(t: THREE.WebGLRenderTarget, x = 0, y = 0, w = t.width, h = t.height) { const { gl } = this, c = gl.getClearColor(new THREE.Color()), a = gl.getClearAlpha(); t.scissorTest = true; t.scissor.set(x, y, w, h); gl.setRenderTarget(t); gl.setClearColor(0, 0); gl.clear(true, false, false); t.scissorTest = false; gl.setRenderTarget(null); gl.setClearColor(c, a); }
  private flush(far: boolean) { if (!this.n) return; const { gl, buf } = this, m = this.mats[far ? 1 : 0], t = far ? this.far : this.near, auto = gl.autoClear, sh = gl.shadowMap.autoUpdate; buf.clearUpdateRanges(); buf.addUpdateRange(0, this.n * FLOATS); buf.needsUpdate = true; this.geo.instanceCount = this.n; this.quad.material = m; gl.autoClear = false; gl.shadowMap.autoUpdate = false; gl.setRenderTarget(t); gl.render(this.scene, this.cam); gl.setRenderTarget(null); gl.autoClear = auto; gl.shadowMap.autoUpdate = sh; this.stats.drawn += this.n; this.n = 0; }
  /** Draws a mark of no size into both pictures, so that the first footprint finds its shaders ready. */
  ready() { for (const far of [false, true]) { this.flush(far); (this.buf.array as Float32Array).fill(0, 0, FLOATS); this.n = 1; this.flush(far); } }
  private put(i: number, ox: number, oz: number, far: boolean) { const { marks } = this.snow, o = i * STRIDE, a = this.buf.array as Float32Array, k = this.n * FLOATS; for (let j = 0; j < STRIDE; j++) a[k + j] = marks[o + j]; a[k + 12] = ox; a[k + 13] = oz; if (++this.n >= BATCH) this.flush(far); }
  /** Draw marks into the close picture, which wraps around like a tile. */
  private sharp(list: readonly number[]) {
    const S = this.size, M = this.snow.marks, w = this.mats[0].uniforms, x0 = this.bx * this.block, z0 = this.bz * this.block, x1 = x0 + S, z1 = z0 + S; w.uWin.value.set(x0, z0, x1, z1); w.uSize.value = S;
    for (const i of list) { const o = i * STRIDE, x = M[o], z = M[o + 1], r = M[o + 11] + 0.03; if (x + r < x0 || x - r > x1 || z + r < z0 || z - r > z1) continue; for (let a = Math.floor((x - r) / S); a <= Math.floor((x + r) / S); a++) for (let b = Math.floor((z - r) / S); b <= Math.floor((z + r) / S); b++) this.put(i, -a, -b, false); } this.flush(false);
  }
  private coarse(list: readonly number[], mips: boolean) { const S = this.hf.size, w = this.mats[1].uniforms; w.uWin.value.set(-S, -S, S, S); w.uSize.value = S; this.far.texture.generateMipmaps = mips; for (const i of list) this.put(i, 0.5, 0.5, true); this.flush(true); }
  /** Move the close picture along with the camera: only the strips that come into view are drawn again. */
  private follow(cx: number, cz: number) {
    const N = this.near.width / BLOCK, b = this.block, x = Math.floor(cx / b) - N / 2, z = Math.floor(cz / b) - N / 2, dx = x - this.bx, dz = z - this.bz; if (!dx && !dz) return false; const wrap = (v: number) => ((v % N) + N) % N, old = { x: this.bx, z: this.bz }; this.bx = x; this.bz = z; const c = this.terrain.marks.uDent.value; c.z = (x + N / 2 + 0.5) * b; c.w = (z + N / 2 + 0.5) * b; const get: number[] = [];
    if (Math.abs(dx) >= N || Math.abs(dz) >= N) { this.wipe(this.near); this.snow.collect(x * b, z * b, (x + N) * b, (z + N) * b, get); }
    else { for (let i = 0; i < Math.abs(dx); i++) { const k = dx > 0 ? old.x + N + i : old.x - 1 - i; this.wipe(this.near, wrap(k) * BLOCK, 0, BLOCK, this.near.height); this.snow.collect(k * b, z * b, (k + 1) * b, (z + N) * b, get); } for (let i = 0; i < Math.abs(dz); i++) { const k = dz > 0 ? old.z + N + i : old.z - 1 - i; this.wipe(this.near, 0, wrap(k) * BLOCK, this.near.width, BLOCK); this.snow.collect(x * b, k * b, (x + N) * b, (k + 1) * b, get); } }
    this.sharp(get); return true;
  }
  /** Ground squares near the camera that have marks in them get fine geometry; the plain ground leaves them out. */
  private squares(cam: THREE.PerspectiveCamera) {
    const { hf, snow, reach } = this, w = snow.w, h = hf.size / 2, ex = cam.matrixWorld.elements[12], ez = cam.matrixWorld.elements[14], cx = Math.floor(ex + h), cz = Math.floor(ez + h), key = `${cx} ${cz} ${snow.version}`, R = reach + 1;
    if (key !== this.key) { this.key = key; const L: number[] = (this.list = []); for (let z = Math.max(0, Math.floor(cz - R)); z <= Math.min(w - 1, cz + R); z++) for (let x = Math.max(0, Math.floor(cx - R)); x <= Math.min(w - 1, cx + R); x++) if (snow.cells[z * w + x] && Math.hypot(x - cx, z - cz) < R) L.push(z * w + x); this.terrain.cut(L); if (this.shape.length < L.length * FLOATS) this.shape = new Float32Array((L.length + 80) * FLOATS); const o = { x: 0, y: 0, z: 0 }, f = this.shape; L.forEach((c, i) => { const x = c % w, z = (c / w) | 0, k = i * FLOATS; f[k] = x - h; f[k + 1] = z - h; for (let q = 0; q < 4; q++) { const a = x + (q & 1), b = z + (q >> 1); f[k + 2 + q] = hf.h[b * hf.n + a]; hf.normal(a - h, b - h, o); f[k + 6 + q] = o.x / o.y; f[k + 10 + q] = o.z / o.y; } }); }
    this.fr.setFromProjectionMatrix(this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const n = [0, 0], f = this.shape; this.list.forEach((_, i) => { const k = i * FLOATS, x = f[k] + 0.5, z = f[k + 1] + 0.5; this.ball.center.set(x, (f[k + 2] + f[k + 5]) / 2, z); if (!this.fr.intersectsSphere(this.ball)) return; let l = Math.hypot(x - ex, z - ez) < 4.6 ? 0 : 1; if (!l && n[0] >= this.lods[0].count) l = 1; if (n[l] >= this.lods[l].count) return; (this.lods[l].buf.array as Float32Array).set(f.subarray(k, k + FLOATS), n[l]++ * FLOATS); });
    this.lods.forEach((l, i) => { l.mesh.visible = n[i] > 0; l.geo.instanceCount = n[i]; if (n[i]) { l.buf.clearUpdateRanges(); l.buf.addUpdateRange(0, n[i] * FLOATS); l.buf.needsUpdate = true; } }); this.stats.tiles = n[0] + n[1];
  }
  frame(cam: THREE.PerspectiveCamera, dt: number) {
    const { fresh } = this.snow, e = cam.matrixWorld.elements; this.stats.drawn = 0; if (fresh.length) { const l = fresh.splice(0); this.late.push(...l); this.wide.push(...l); this.follow(e[12], e[14]); this.sharp(l); } else this.follow(e[12], e[14]);
    if (this.wide.length && ((this.pause -= dt) <= 0 || this.wide.length > 60)) { this.pause = 0.1; this.coarse(this.wide.splice(0), false); } /* with 36 people walking there is a new footprint in almost every picture: for the view from afar they are drawn together, ten times a second */
    if (this.late.length && (this.wait -= dt) <= 0 && !this.wide.length) { this.wait = 0.5; this.coarse(this.late.splice(0).slice(-1), true); } /* the smaller copies for far away can come a little later */ if (this.reach) this.squares(cam);
  }
}
