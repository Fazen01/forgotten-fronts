import { CITY, denChecks } from './denchecks';
/** Every third house of the town, so that all of them are checked at the same time. */
denChecks(CITY.filter((_, i) => i % 3 === 1));
