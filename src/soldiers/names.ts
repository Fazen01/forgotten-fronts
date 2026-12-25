import type { Nation } from '../weapons/defs';
/** Common surnames of the time. No two soldiers on a side share one. */
const NAMES: Record<Nation, string[]> = {
  fi: ['Virtanen', 'Nieminen', 'Korhonen', 'Laine', 'Heikkinen', 'Koskinen', 'Salminen', 'Lehtonen', 'Rantanen', 'Karjalainen', 'Savolainen', 'Heinonen', 'Niemi', 'Hiltunen', 'Ahonen', 'Kettunen', 'Toivonen', 'Miettinen', 'Pitkänen', 'Laaksonen', 'Turunen', 'Rautio', 'Jokinen', 'Lindholm', 'Leppänen', 'Mattila', 'Kallio', 'Peltonen', 'Oksanen', 'Manninen', 'Saarinen', 'Hakala'],
  su: ['Ivanov', 'Smirnov', 'Petrov', 'Sokolov', 'Popov', 'Lebedev', 'Morozov', 'Novikov', 'Kuznetsov', 'Volkov', 'Orlov', 'Semyonov', 'Kovalenko', 'Shevchenko', 'Fyodorov', 'Mikhailov', 'Belov', 'Tarasov', 'Bondarenko', 'Kiselyov', 'Makarov', 'Andreyev', 'Nikitin', 'Zakharov', 'Borisov', 'Yakovlev', 'Grigoryev', 'Romanov', 'Vorobyov', 'Sergeyev', 'Kuzmin', 'Sorokin'],
};
/** Name of the i:th soldier on a side. When the list runs out it starts over with a number. */
export function nameOf(n: Nation, i: number) { const l = NAMES[n], k = Math.floor(i / l.length); return l[i % l.length] + (k ? ` ${k + 1}` : ''); }
