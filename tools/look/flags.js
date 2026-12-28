// Every flag of the map that is open, seen from the side of the middle: window.RES = await (await import('/tools/look/flags.js')).flags(30)
export const flags = async (off = 30, up = 2.2, turn = 0) => {
  const ready = await (await import('/tools/look/see.js')).see(), id = new URLSearchParams(location.search).get('area'), A = (await import('/src/testrange/areas.ts')).AREAS[id], F = A.war.flags, C = Object.values(A.camps), list = [...F.map((f) => ({ n: f.name ?? f.id, x: f.x ?? f.at.x, z: f.z ?? f.at.z })), ...C.map((c, i) => ({ n: 'camp ' + i, x: c.x, z: c.z }))], cx = F.length ? list.slice(0, F.length).reduce((q, v) => q + v.x, 0) / F.length : 0, cz = list.slice(0, F.length).reduce((q, v) => q + v.z, 0) / F.length;
  const views = list.map((v) => { let a = Math.atan2(cz - v.z, cx - v.x); if (Math.hypot(cz - v.z, cx - v.x) < 12) a = 0.8; a += turn; return [v.n, ...GR(v.x + Math.cos(a) * off, v.z + Math.sin(a) * off, up), ...GR(v.x, v.z, 2)]; });
  SEE(views, 3, Math.ceil(views.length / 3)); return ready + ' ' + list.length + ' places';
};
