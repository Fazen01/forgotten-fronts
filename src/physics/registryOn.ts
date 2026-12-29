import { kept } from './registryOff';
(globalThis as { FinalizationRegistry?: unknown }).FinalizationRegistry = kept;
