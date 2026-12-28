"""The colour script of the desert map: every stuff gets a colour of its own, so that a place is known by it from afar.
The painters decide the pattern; here the mean is moved to the wanted colour and the hues are spread a little round it (first colour in the light parts, second in the dark ones)."""
import colorsys, numpy as np
H = lambda h, s, v: np.array(colorsys.hsv_to_rgb(h / 360, s, v))
#            light parts        dark parts        how much of the pattern's contrast stays
TONE = {
    'd_sand': (H(31, .27, .88), H(20, .36, .70), 1.0),      # pale, with rose in the hollows
    'd_reg': (H(34, .20, .76), H(16, .27, .50), 1.05),      # grey and wine-red pebbles on bone-coloured dust
    'd_track': (H(32, .22, .86), H(24, .30, .70), 1.0),
    'd_floor': (H(33, .23, .84), H(25, .30, .68), .9),      # trodden clay
    'd_soil': (H(30, .40, .40), H(24, .46, .26), 1.0),      # dark, wet garden earth
    'd_earth': (H(24, .38, .72), H(17, .46, .50), 1.0),     # the red earth the pit houses are dug into
    'd_clay': (H(38, .16, .88), H(28, .24, .70), 1.0),
    'd_bed': (H(38, .10, .80), H(18, .20, .50), 1.1),       # washed river stones, almost white
    'sandrock': (H(29, .27, .86), H(17, .39, .62), 1.0),   # rose rock with cream bands
    'adobe': (H(36, .38, .82), H(27, .48, .62), 1.0),       # honey: the storehouse
    'matmata': (H(33, .30, .87), H(24, .38, .69), .9),     # pale honey and rose: the walls of the pit houses
    'd_rubble': (H(35, .34, .84), H(25, .46, .50), 1.0),    # the fallen walls of the storehouse
    'drystone': (H(39, .22, .84), H(27, .32, .54), 1.0),     # the watchtower on the ridge and its walls
    'forumslab': (H(43, .16, .88), H(34, .24, .70), 1.0), 'romanstone': (H(42, .19, .84), H(30, .30, .62), 1.0), 'opus': (H(30, .17, .78), H(24, .27, .58), 1.0),
}
KEEP = {'drystone': .6, 'matmata': .5, 'sandrock': .35, 'opus': .35, 'd_rubble': .25}  # how much of the painter's own hues stays
def tone(name, col):
    if name not in TONE: return col
    a, b, k = TONE[name]; lum = col @ np.array([.30, .55, .15]); lo, mid, hi = np.percentile(lum, [12, 50, 88]); t = np.clip((lum - lo) / (hi - lo + 1e-6), 0, 1)[..., None]; want = b + (a - b) * t
    own = col / (lum[..., None] + 1e-4); own = own / own.reshape(-1, 3).mean(0); l2 = want @ np.array([.30, .55, .15])                                   # hue differences the painter made (weeds, rust) stay
    over = np.where(lum > hi, (lum / hi) ** k, np.where(lum < lo, (lum / lo) ** k, 1.0)); return np.clip(want * (own ** KEEP.get(name, .75)) * over[..., None], 0, 1)
