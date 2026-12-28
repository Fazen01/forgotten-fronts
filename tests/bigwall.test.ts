import { bigChecks } from './bigchecks';
import { HEADS, wallWorld } from './wallworld';
import { bigWall } from '../src/testrange/bigwall';
/** The big map of the Great Wall. */
bigChecks({ area: bigWall, make: () => wallWorld(true) as never, heads: HEADS, shrubs: /^(vitex|jujube|hazel|oakY|pineY|sorghum)/, row: /^(rata|kapearata|qiang_|laituri|asemalaituri|sandbags|yuemen|menlou|tukimuuri|treppe|kaivos)/, laid: /^(rata|kapearata|asemalaituri|laatat|treppe|ting|tukimuuri|kaivostuki|kaivossuu|tunnelilamppu)/, over: /^(kavelysilta|tunnelilamppu|rata|kapearata|asemalaituri|laituriluiska|raunio|lohkare|tiilia|treppe|tukimuuri|laatat|kaivos|kippo|temppelikello)/, houses: /^(tang|xiang|dian|chezhan|konehuone|paahalli|pagodi|qiang|menlou|yuemen|stupa|nostotorni|lastaus|umpivaunu|hiilivaunu)/, far: 560 });
