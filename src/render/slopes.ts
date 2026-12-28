/** Pictures that share their slopes with another one. */
const SLOPES: Record<string, string> = { e_track: 'd_track', e_soil: 'd_soil', e_earth: 'd_earth', e_rock: 'sandrock', e_clay: 'd_clay', e_sand: 'd_sand', gr_track: 'd_track', gr_sand: 'd_sand' };
/** Name of the picture with the slopes of a surface. */
export const slopesOf = (n: string) => (SLOPES[n] ?? n) + '_n';
