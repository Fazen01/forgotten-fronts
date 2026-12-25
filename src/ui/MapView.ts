import type { TestRange } from '../testrange/TestRange';
import { CREAM, INK, Ground, drawSheet, placeWord, print, square, type MapSource } from './sheet';
/** Your own side, on the map and over their heads. */
export const FRIEND = '#1d6b2c', YOU = '#c43d0a';
const RED = '#c4202b', BLUE = '#1c4e9c';
type Ctx = CanvasRenderingContext2D;
/** The map on M: the paper sheet underneath, everything that moves on a second sheet of glass, and a list of your team beside it. The battle goes on meanwhile. */
export class MapView {
  open = false; private src: MapSource; private ground: Ground; private raster: HTMLCanvasElement | null = null; private paper = document.createElement('canvas'); private glass = document.createElement('canvas'); readonly sheet = document.createElement('div'); readonly side = document.createElement('aside'); /** Something else beside the map instead of the list of your team. */ readonly panel = document.createElement('div'); picking = false; private list = document.createElement('ul'); private head = document.createElement('h2'); private s = 1; private m = 1; private u = 1; private drawn = ''; private rows = ''; private odd = false;
  constructor(private g: TestRange, root: HTMLElement) {
    const { hf } = g, o = hf.size / 2 - 6; this.src = { hf, box: g.area.edge ?? [-o, -o, o, o], trees: g.trees, things: g.broken.structures, words: g.area.words ?? [], tracks: g.town?.tracks }; this.ground = new Ground(this.src);
    const { sheet, side } = this, keys = document.createElement('p'); sheet.className = 'sheet'; sheet.append(this.paper, this.glass); keys.innerHTML = '<b>M</b> Close the map'; this.panel.id = 'panel'; side.append(this.panel, this.head, this.list, keys); root.append(sheet, side); let wait = 0; addEventListener('resize', () => { clearTimeout(wait); wait = window.setTimeout(() => { if (!this.ground.done) return; this.lay(); this.frame(true); }, this.open ? 0 : 250); });
    const more = () => { if (this.ground.work(9)) setTimeout(more, 24); else this.lay(); }; setTimeout(more, 600); // painted while the start screen is up, so opening it never stutters
  }
  set(on: boolean) { if (on === this.open) return; this.open = on; document.body.classList.toggle('mapping', on); this.g.input.mute(['fire', 'aim', 'grenade', 'melee'], on); if (on) { this.lay(); this.frame(true); } }
  toggle() { this.set(!this.open); }
  /** The map as the place where you choose where to come in. */
  pick(on: boolean) { if (on === this.picking) return; this.picking = on; if (on) this.set(false); this.open = on; if (on) { this.lay(); this.frame(true); } }
  /** A place on the map, in pixels on the sheet. */
  spot(x: number, z: number) { const d = Math.min(2, devicePixelRatio || 1); return { x: this.x(x) / d, y: this.z(z) / d }; }
  /** Fit the sheet to the window, and draw the paper again if its size changed. */
  private lay() {
    const [x0, z0, x1, z1] = this.src.box, w = x1 - x0, h = z1 - z0, d = Math.min(2, devicePixelRatio || 1), room = innerWidth > 1000 ? 300 : 24, k = 0.045 * Math.max(w, h), css = Math.min((innerHeight - 28) / (h + 2 * k), (innerWidth - room) / (w + 2 * k)); this.s = css * d; this.m = Math.round(k * this.s); this.u = Math.max(d, this.s / 2.2);
    const W = Math.round(w * this.s + 2 * this.m), H = Math.round(h * this.s + 2 * this.m), key = `${W} ${H}`; if (key === this.drawn) return; this.drawn = key; for (const c of [this.paper, this.glass]) { c.width = W; c.height = H; c.style.width = `${W / d}px`; c.style.height = `${H / d}px`; }
    if (!this.raster) { this.ground.work(); const r = (this.raster = document.createElement('canvas')); r.width = this.ground.w; r.height = this.ground.h; r.getContext('2d')!.putImageData(new ImageData(this.ground.px, r.width, r.height), 0, 0); }
    drawSheet(this.paper.getContext('2d')!, this.src, this.raster, this.s, this.m);
  }
  private x(x: number) { return this.m + (x - this.src.box[0]) * this.s; }
  private z(z: number) { return this.m + (z - this.src.box[1]) * this.s; }
  /** Called for every picture; draws every other one while the map is open. */
  frame(now = false) {
    if (!this.open || (!(this.odd = !this.odd) && !now)) return; const { g, u } = this, c = this.glass.getContext('2d')!, busy: [number, number, number, number][] = [], sans = (px: number, w = 600) => { c.font = `${w} ${Math.round(px * u)}px "Segoe UI", system-ui, sans-serif`; }; c.clearRect(0, 0, this.glass.width, this.glass.height); c.textAlign = 'left'; c.textBaseline = 'middle';
    const mine = g.war?.you?.team, spot = (x: number, z: number, r: number) => busy.push([x - r, z - r, x + r, z + r]), word = (t: string, x: number, z: number, px: number, col: string, gap: number) => { const w = c.measureText(t).width, [a, b] = placeWord(busy, x, z, w, px * u * 1.15, gap * u, this.glass.width - 4 * u); print(c, t, a, b + px * u * 0.57, col, 3.4 * u); };
    const me = g.whereabouts(), mates = g.mates.filter((b) => !b.down && !b.ride), tanks = g.rides.filter((r) => r !== g.ride && (r.crew ? r.crew.team === mine : r.v.def.side === g.nation) && !r.v.dead).map((r) => ({ r, p: r.v.tank.body.translation() }));
    for (const p of g.posts) spot(this.x(p.x), this.z(p.z), 9 * u); for (const b of mates) spot(this.x(b.a.body.pos.x), this.z(b.a.body.pos.z), 6 * u); for (const { p } of tanks) spot(this.x(p.x), this.z(p.z), 8 * u); if (!g.dead) spot(this.x(me.x), this.z(me.z), 9 * u);
    for (const p of g.posts) { this.flag(c, this.x(p.x), this.z(p.z), p.point ? (p.point.owner < 0 ? null : p.point.owner === mine) : p.flag.owner === 'none' ? null : p.flag.owner === g.nation); if (p.name) { c.font = `600 ${Math.round(13.5 * u)}px Georgia, "Times New Roman", serif`; word(p.name, this.x(p.x) + 3 * u, this.z(p.z) - 5 * u, 13.5, INK, 13); } }
    for (const m of g.mines.all) this.mine(c, this.x(m.at.x), this.z(m.at.z)); sans(11.5); for (const { r, p } of tanks) { const q = r.v.tank; this.tank(c, this.x(p.x), this.z(p.z), q.yaw, FRIEND); word(r.crew ? `${r.crew.name}, ${r.v.def.name}` : r.v.def.name, this.x(p.x), this.z(p.z), 11.5, FRIEND, 10); }
    for (const b of mates) { const p = b.a.body.pos; this.man(c, this.x(p.x), this.z(p.z), b.a.yaw, 5.6 * u, FRIEND); } sans(12.5); for (const b of mates) word(b.name, this.x(b.a.body.pos.x), this.z(b.a.body.pos.z), 12.5, FRIEND, 8);
    if (!g.dead) { const x = this.x(me.x), z = this.z(me.z), r = 46 * u, a = -me.yaw - Math.PI / 2, f = c.createRadialGradient(x, z, 0, x, z, r); f.addColorStop(0, '#c43d0a88'); f.addColorStop(1, '#c43d0a00'); c.fillStyle = f; c.beginPath(); c.moveTo(x, z); c.arc(x, z, r, a - 0.6, a + 0.6); c.closePath(); c.fill(); if (g.ride) this.tank(c, x, z, g.ride.v.tank.yaw, YOU); else this.man(c, x, z, me.yaw, 8 * u, YOU); sans(13.5, 700); word('You', x, z, 13.5, YOU, 11); }
    const rows = g.mates.map((b) => `${b.name}\t${b.role}${g.war?.wits[b.team] === 'mixed' ? `, ${b.temper.id}` : ''}\t${b.down ? 'Down' : b.ride ? (b.ride.v.def.room ? 'Truck' : 'Tank') : square(this.src.box, b.a.body.pos.x, b.a.body.pos.z)}`), all = `${g.nation}\n${rows.join('\n')}\n${square(this.src.box, me.x, me.z)}`; if (all === this.rows) return; this.rows = all; this.head.textContent = 'Your team'; const n = g.mates.length + 1, room = innerHeight - 118, tight = n * 50 > room; this.list.classList.toggle('tight', tight); this.list.style.setProperty('--pad', `${Math.max(1, Math.min(7, (room / n - 19) / 2)).toFixed(1)}px`); // many names: one line each
    this.list.replaceChildren(...[`You\t${g.role}\t${square(this.src.box, me.x, me.z)}`, ...rows].map((t, i) => { const li = document.createElement('li'); if (!i) li.className = 'you'; const [a, b, d] = t.split('\t'); if (d === 'Down') li.classList.add('down'); for (const [tag, s] of [['strong', a], ['span', d], ['small', b]]) { const e = document.createElement(tag); e.textContent = s; li.append(e); } return li; }));
  }
  /** Arrowhead in the direction someone looks; yaw 0 is north. */
  private man(c: Ctx, x: number, z: number, yaw: number, r: number, col: string) { c.save(); c.translate(x, z); c.rotate(-yaw); c.beginPath(); c.moveTo(0, -r * 1.35); c.lineTo(r, r * 0.95); c.lineTo(0, r * 0.45); c.lineTo(-r, r * 0.95); c.closePath(); c.lineJoin = 'round'; c.strokeStyle = CREAM; c.lineWidth = r * 0.62; c.stroke(); c.fillStyle = col; c.fill(); c.restore(); }
  private tank(c: Ctx, x: number, z: number, yaw: number, col: string) { const r = 6.5 * this.u; c.save(); c.translate(x, z); c.rotate(-yaw); c.fillStyle = col; c.strokeStyle = CREAM; c.lineWidth = 2.6 * this.u; c.beginPath(); c.rect(-r * 0.72, -r, r * 1.44, r * 2); c.stroke(); c.fill(); c.fillRect(-r * 0.16, -r * 1.85, r * 0.32, r * 1.4); c.fillStyle = CREAM; c.beginPath(); c.arc(0, 0, r * 0.36, 0, 6.283); c.fill(); c.restore(); }
  /** One of your mines: a round dot with a ring. */
  private mine(c: Ctx, x: number, z: number) { const u = this.u; c.fillStyle = CREAM; c.beginPath(); c.arc(x, z, 5.4 * u, 0, 6.283); c.fill(); c.strokeStyle = c.fillStyle = YOU; c.lineWidth = 1.5 * u; c.beginPath(); c.arc(x, z, 3.7 * u, 0, 6.283); c.stroke(); c.beginPath(); c.arc(x, z, 1.5 * u, 0, 6.283); c.fill(); }
  /** Small flag on a pole, blue for your side and red for the enemy; the foot of the pole is the spot itself. */
  private flag(c: Ctx, x: number, z: number, ours: boolean | null) { const u = this.u, w = 15 * u, h = 10 * u, t = z - 19 * u; c.strokeStyle = CREAM; c.lineWidth = 4 * u; c.lineJoin = 'round'; c.beginPath(); c.moveTo(x, z); c.lineTo(x, t); c.stroke(); c.strokeRect(x, t, w, h); c.fillStyle = ours === null ? '#d8d3c4' : ours ? BLUE : RED; c.fillRect(x, t, w, h); c.strokeStyle = INK; c.lineWidth = u; c.strokeRect(x, t, w, h); c.lineWidth = 1.6 * u; c.beginPath(); c.moveTo(x, z); c.lineTo(x, t); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(x, z, 1.9 * u, 0, 6.283); c.fill(); }
}
