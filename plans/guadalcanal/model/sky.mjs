import { writeFileSync } from 'node:fs';
export default async ({ run, wait }) => {
  const P = import.meta.dirname + '/d/';
  console.log(await run(`Object.assign(SKIES, { solomon: ${process.env.SKY} }); return await paint('solomon', ${process.env.SW ?? 2048}, ${(+(process.env.SW ?? 2048)) / 4}, ${process.env.PASS ?? 1});`));
  const n = await run('return out.d.length'), parts = []; for (let i = 0; i < n; i += 3e6) parts.push(Buffer.from(await run(`let s = ''; const d = out.d.subarray(${i}, ${i + 3e6}); for (let k = 0; k < d.length; k += 8192) s += String.fromCharCode(...d.subarray(k, k + 8192)); return btoa(s);`), 'base64')); writeFileSync(P + 'sky.rgb', Buffer.concat(parts)); await wait(10);
};
