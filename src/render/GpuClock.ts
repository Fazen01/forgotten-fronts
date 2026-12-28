/** How long the graphics chip works on a picture. Only some browsers tell (Chrome and Edge do, Firefox does not), and always a few pictures late, so nothing ever waits for the answer. */
export class GpuClock {
  private ext: { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number } | null; private free: WebGLQuery[] = []; private asked: { q: WebGLQuery; id: number }[] = []; private open = false;
  /** Number of the picture that is being painted. */ id = 0;
  constructor(private gl: WebGL2RenderingContext, private tell: (id: number, ms: number) => void) { this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); for (let i = 0; this.ext && i < 8; i++) this.free.push(gl.createQuery()!); }
  get works() { return !!this.ext; }
  begin() { const { ext, gl } = this, q = ext && !this.open ? this.free.pop() : undefined; if (!q) return; gl.beginQuery(ext!.TIME_ELAPSED_EXT, q); this.asked.push({ q, id: this.id }); this.open = true; }
  end() { if (!this.open) return; this.gl.endQuery(this.ext!.TIME_ELAPSED_EXT); this.open = false; }
  /** Fetch the answers that have come in. */
  poll() {
    const { ext, gl, asked } = this; if (!ext || !asked.length || this.open) return; const torn = gl.getParameter(ext.GPU_DISJOINT_EXT) as boolean;
    while (asked.length && gl.getQueryParameter(asked[0].q, gl.QUERY_RESULT_AVAILABLE)) { const { q, id } = asked.shift()!, ns = gl.getQueryParameter(q, gl.QUERY_RESULT) as number; this.free.push(q); if (!torn) this.tell(id, ns / 1e6); }
  }
}
