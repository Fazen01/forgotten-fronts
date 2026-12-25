/** Typed event emitter. Handlers may unsubscribe while an event is being sent. */
export class Events<M extends object> {
  private map = new Map<keyof M, Set<(e: never) => void>>();
  on<K extends keyof M>(k: K, fn: (e: M[K]) => void) { let s = this.map.get(k); if (!s) this.map.set(k, (s = new Set())); s.add(fn as (e: never) => void); return () => { s.delete(fn as (e: never) => void); }; }
  emit<K extends keyof M>(k: K, e: M[K]) { const s = this.map.get(k); if (s) for (const fn of [...s]) (fn as (e: M[K]) => void)(e); }
  clear() { this.map.clear(); }
}
