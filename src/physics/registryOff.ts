/** The physics engine writes every ray and every point it is asked about into a list for the browser's memory cleaner, although it always gives them back by itself right away. In Firefox each entry goes into the old part of the memory, and a game that casts a thousand rays a second then stops again and again for a big cleaning. Without this class at the moment the engine is loaded it keeps no such list. registryOn.ts puts it back for everybody else. */
const g = globalThis as { FinalizationRegistry?: unknown };
export const kept = g.FinalizationRegistry;
g.FinalizationRegistry = undefined;
