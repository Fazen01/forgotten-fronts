"""One man's head for every army, modelled after average measurements of grown men (metres; chin at 1.555, eyes at 1.673, crown at 1.785). KIND holds the small differences between people.
field(P, k) is the shape, colour(Q, k) the skin, brows, beard shadow and eyes."""
import numpy as np
from clay import ss, noise, fbm, smin, smax, cap, ell
EYE = (.0315, .0598, 1.6728); BALL = .0126
# brow: how strong the brow bone is; bridge: how far out the bridge of the nose sits; wing: half the width of the nose; crease: fold above the eye; open: how open the eyes are; tilt: outer corner higher; cheek; jaw; lips; lines: folds beside the mouth
KIND = {'': dict(brow=1.0, bridge=0.0, wing=.0170, tip=0.0, crease=1.0, open=.0039, tilt=.0008, cheek=0.0, jaw=0.0, lips=1.0, lines=1.0, iris=(.085, .125, .155), hair=(.085, .050, .028), skin=(.440, .262, .180), beard=.62)}
def kind(name, **k): KIND[name] = {**KIND[''], **k}
kind('fi', iris=(.13, .19, .24), hair=(.150, .098, .046), skin=(.455, .275, .195), beard=.50); kind('fi44', iris=(.13, .19, .24), hair=(.115, .078, .040), skin=(.440, .262, .180), beard=.55)
kind('su', iris=(.10, .12, .10), hair=(.075, .044, .024), cheek=.0012, wing=.0176, skin=(.440, .265, .185), beard=.62); kind('su44', iris=(.10, .12, .10), hair=(.075, .044, .024), cheek=.0012, wing=.0176, skin=(.425, .252, .172), beard=.62)
kind('us', iris=(.085, .135, .165), jaw=.0015, hair=(.085, .052, .027), skin=(.430, .250, .170), beard=.70)
kind('jp', brow=.45, bridge=-.0035, wing=.0182, tip=-.0015, crease=.25, open=.0033, tilt=.0014, cheek=.0018, lips=1.08, lines=.8, iris=(.045, .022, .012), hair=(.012, .010, .009), skin=(.430, .272, .172), beard=.38)
kind('cn', brow=.45, bridge=-.0032, wing=.0184, tip=-.0015, crease=.30, open=.0034, tilt=.0012, cheek=.0014, lips=1.08, lines=.7, iris=(.045, .022, .012), hair=(.012, .010, .009), skin=(.435, .275, .170), beard=.34)
kind('de', iris=(.10, .15, .18), hair=(.130, .085, .040), jaw=.0010, skin=(.440, .262, .182), beard=.62); kind('uk', iris=(.09, .13, .14), hair=(.110, .058, .026), skin=(.455, .262, .185), beard=.60); kind('it', iris=(.060, .036, .018), hair=(.022, .015, .011), tip=.0012, skin=(.400, .235, .150), beard=.95); kind('gr', iris=(.060, .036, .018), hair=(.020, .014, .010), tip=.0010, skin=(.395, .232, .148), beard=.98)
NECK = [.0600, .0560]  # slimmer without a hood or a scarf round it
def lid(ax, z, k):
    """Gap between the eyelids: under 0 inside it."""
    q = (ax - EYE[0]) / .0142; mid = EYE[2] - .0004 + k['tilt'] * q; arch = np.sqrt(np.clip(1 - np.abs(q) ** 2.3, 0, 1)); up = z - mid - k['open'] * 1.12 * arch * (1 - .10 * q); dn = mid - z - k['open'] * .88 * arch * (1 + .10 * q); return np.maximum(up, dn)
def field(P, k=KIND['']):
    if isinstance(k, str): k = KIND[k]
    x = P[0]; X = (np.abs(P[0]), P[1], P[2]); ax, y, z = X; B, C, J = k['brow'], k['cheek'], k['jaw']
    d = ell(P, (0, -.017, 1.700), (.0755, .0960, .0850)); d = smin(d, ell(P, (0, .004, 1.690), (.0670, .0790, .0600)), .03)                       # skull, forehead
    d = smin(d, ell(P, (0, .012, 1.640), (.0560, .0660, .0560)), .035); d = smin(d, ell(P, (0, .038, 1.603), (.0375, .0430, .0400)), .030)          # middle of the face, muzzle
    d = smin(d, cap(X, (.0475 + J, -.012, 1.614), (.0185 + J, .056, 1.5735), .0125, .0130), .032)                                                  # jaw bone
    d = smin(d, ell(P, (0, .0650, 1.5735), (.0205 + J, .0160, .0160)), .020)                                                                       # chin
    d = smin(d, cap(X, (.0400, .0480 + C, 1.6520), (.0660, .0060, 1.6600), .0125, .0070), .020)                                                    # cheek bone
    d = smin(d, ell(X, (.0345, .0510, 1.6370), (.0205, .0170, .0230)), .022)                                                                       # soft cheek beside the nose
    d = smax(d, -ell(X, (.0820, .0330, 1.7000), (.0140, .0300, .0230)), .016)                                                                      # temples
    d = smax(d, -ell(X, (.0640, .0480, 1.6260), (.0130, .0250, .0170)), .026)                                                                      # hollow under the cheek bone
    d = smin(d, cap(X, (.0060, .0690 + .0030 * B, 1.6925), (.0330, .0635 + .0030 * B, 1.6965), .0072, .0066), .012); d = smin(d, cap(X, (.0330, .0635 + .0030 * B, 1.6965), (.0540, .0410, 1.6860), .0066, .0050), .010)  # brow
    d = smax(d, -ell(X, (EYE[0] + .0005, .0795, 1.6735), (.0200, .0150, .0112)), .012); d = smax(d, -cap(X, (.0160, .0800, 1.6780), (.0175, .0780, 1.6690), .0040), .008)  # eye sockets
    b = k['bridge']; t = k['tip']; nose = cap(P, (0, .0695 + b, 1.6830), (0, .0790 + b * .7, 1.6600), .0072, .0078); nose = smin(nose, cap(P, (0, .0790 + b * .7, 1.6600), (0, .0915 + t, 1.6440), .0078, .0082), .008); nose = smin(nose, ell(P, (0, .0930 + t, 1.6415), (.0088, .0088, .0080)), .007)
    w = k['wing']; nose = smin(nose, ell(X, (w - .0062, .0800, 1.6385), (.0064, .0108, .0072)), .006); nose = smin(nose, cap(P, (0, .0900 + t, 1.6365), (0, .0770, 1.6320), .0042, .0040), .005); d = smin(d, nose, .009)
    d = smax(d, -ell(X, (.0066, .0860, 1.6318), (.0030, .0055, .0030)), .003)                                                                      # nostrils
    d = smax(d, -cap(X, (w + .0030, .0800, 1.6400), (w + .0022, .0850, 1.6330), .0017), .005)                                                      # behind the wings
    L = k['lines']; d = smax(d, -(cap(X, (w + .0050, .0800, 1.6360), (.0320, .0755, 1.6060), .0030, .0028) + .0030 * (1 - L * .75)), .011)         # fold from nose to mouth
    d = smin(d, ell(P, (0, .0675, 1.6080), (.0310, .0170, .0220)), .014)                                                                           # around the mouth
    Y = y + 13.5 * x * x; sag = 1.6070 - 1.6 * ax * ax; tp = np.sqrt(np.clip(1 - (ax / .0262) ** 2, 0, 1)); K = k['lips']; bow = .0008 * np.exp(-((ax - .0062) / .0045) ** 2) - .0010 * np.exp(-(x / .0030) ** 2)
    up = np.sqrt(((Y - .0822) / 1.15) ** 2 + ((z - sag - .0038 * tp) / .80) ** 2) - (.0062 + bow) * K * (.22 + .78 * tp); dn = np.sqrt(((Y - .0808) / 1.10) ** 2 + ((z - sag + .0046 * tp) / .88) ** 2) - .0066 * K * (.18 + .82 * tp * np.sqrt(tp + 1e-6)); side = (ax - .0258)
    d = smin(d, np.maximum(up, side), .0040); d = smin(d, np.maximum(dn, side), .0040); crease = np.sqrt((np.maximum(Y - .0880, 0) * 0 + (Y - .0915) / 2.4) ** 2 + (z - sag) ** 2) - .0019; d = smax(d, -np.maximum(crease, ax - .0268), .0022)
    d = smax(d, -cap(X, (.0268, .0790, 1.6055), (.0276, .0780, 1.6040), .0018), .005); d = smax(d, -cap(P, (0, .0905, 1.6275), (0, .0905, 1.6180), .0026), .006); d = smax(d, -cap(P, (-.0100, .0870, 1.5905), (.0100, .0870, 1.5905), .0050), .010)  # corners, groove under the nose, groove above the chin
    d = smin(d, cap(P, (0, -.030, 1.44), (0, -.020, 1.60), *NECK), .028); d = smin(d, cap(P, (0, .048, 1.578), (0, .012, 1.548), .0200, .0230), .024); d = smin(d, ell(P, (0, .0265, 1.512), (.0085, .0085, .0140)), .022)      # neck, Adam's apple
    e = np.sqrt((ax - EYE[0]) ** 2 + (y - EYE[1]) ** 2 + (z - EYE[2]) ** 2); E = np.sqrt(((ax - EYE[0]) * .90) ** 2 + (y - EYE[1]) ** 2 + (z - EYE[2]) ** 2); gap = lid(ax, z, k); front = EYE[1] - .001 - y
    lids = smax(E - .0147, -gap, .0012); lids = np.maximum(lids, front); d = smin(d, lids, .0045)
    fold = np.sqrt((z - EYE[2] - .0078 - k['tilt'] * (ax - EYE[0]) / .0142 + 14 * (ax - EYE[0]) ** 2) ** 2 + (np.maximum(E - .0158, 0)) ** 2) - .0010; d = smax(d, -np.maximum(np.maximum(fold, np.abs(ax - EYE[0]) - .0150), front) - .0012 * (1 - k['crease']), .0026)
    d = np.maximum(d, -np.maximum(np.maximum(gap, e - .0175), front))
    return np.minimum(d, np.maximum(e - BALL, front)).astype(np.float32)
def colour(Q, k=KIND['']):
    if isinstance(k, str): k = KIND[k]
    x, y, z = Q; ax = np.abs(x); n = fbm(x * 40, y * 40, z * 40, 61); n2 = noise(x * 150, y * 150, z * 150, 67); S = np.array(k['skin'], np.float32); c = np.tile(S, (len(x), 1)); mix = lambda c, q, w: c * (1 - w[:, None]) + np.array(q, np.float32) * w[:, None]; blob = lambda cx, cy, cz, r: np.exp(-(((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / r ** 2))
    red = S * np.array((1.08, .62, .66)); c = mix(c, red, np.clip(.60 * blob(0, .098, 1.642, .016) + .42 * blob(.040, .056, 1.645, .022) + .5 * blob(.080, -.015, 1.665, .022) + .22 * blob(0, .08, 1.57, .02) + .13 * n, 0, .7)); c = mix(c, S * np.array((1.10, 1.10, 1.06)), np.clip(.5 * ss(1.695, 1.725, z) * (y > .03) + .3 * blob(0, .092, 1.665, .010), 0, .6))
    jaw = np.clip(ss(1.632, 1.612, z) * ss(1.515, 1.545, z) * ss(-.010, .025, y) + ss(1.655, 1.625, z) * ss(-.02, .0, y) * ss(.035, .01, y) * .7 * (ax > .045), 0, 1); beard = np.clip(jaw * (1 - .75 * blob(.034, .064, 1.628, .014)) + .55 * np.exp(-((z - 1.6200) / .0050) ** 2 - (ax / .027) ** 4) * (y > .066), 0, 1); c = mix(c, S * np.array((.50, .56, .64)), np.clip(k['beard'] * beard * (.72 + .45 * n + .35 * n2), 0, .72))
    sag = 1.6070 - 1.6 * ax * ax; tp = np.sqrt(np.clip(1 - (ax / .0262) ** 2, 0, 1)); bow = .0008 * np.exp(-((ax - .0062) / .0045) ** 2) - .0010 * np.exp(-(x / .0030) ** 2); K = k['lips']; u = (z - sag) / np.maximum(1e-4, (.0078 + bow * 1.6) * K * tp); v = (sag - z) / np.maximum(1e-4, .0094 * K * tp); lips = np.where(z > sag, ss(1.08, .86, u), ss(1.08, .82, v)) * (ax < .0258) * (y > .064)
    c = mix(c, S * np.array((.86, .50, .52)), np.clip(lips * (.82 + .2 * n2), 0, .92)); c = mix(c, (.045, .018, .016), np.clip(np.exp(-((z - sag) / .0011) ** 2) * ss(.0272, .0245, ax) * (y > .066), 0, .88))
    c = mix(c, (.040, .016, .013), np.clip(1.3 * np.exp(-(((ax - .0066) / .0028) ** 2 + ((z - 1.6320) / .0018) ** 2)) * (y > .078), 0, .92)); w = k['wing']; c = mix(c, S * np.array((.55, .36, .34)), np.clip(.6 * np.exp(-(((ax - w - .003) / .0022) ** 2 + ((z - 1.637) / .006) ** 2)) * (y > .068), 0, .6))
    c = mix(c, S * np.array((.62, .42, .44)), np.clip(.50 * blob(EYE[0] - .002, .072, 1.6630, .0100) + .25 * blob(.0165, .070, 1.6740, .0070) + .30 * blob(EYE[0], .072, 1.683, .009), 0, .55))
    t = np.clip((ax - .0110) / .0400, 0, 1); arch = 1.6925 + .0052 * np.sin(np.clip(t * 1.25, 0, 1) * 2.75) - .0040 * ss(.65, 1, t); thick = .0047 * (1 - .60 * t); hair = np.exp(-(np.abs(z - arch) / thick) ** 2.6) * ss(.0085, .0135, ax) * ss(.0530, .0440, ax) * (y > .030); strand = noise(x * 300 + z * 260, y * 60, z * 330 - ax * 200, 63); c = mix(c, k['hair'], np.clip(hair * (.86 + .55 * strand), 0, .93))
    e = np.sqrt((ax - EYE[0]) ** 2 + (y - EYE[1]) ** 2 + (z - EYE[2]) ** 2); gap = lid(ax, z, k); front = y > EYE[1] - .001; ball = (e < BALL + .0009) & (gap < .0003) & front; r = np.sqrt((x - np.sign(x) * EYE[0]) ** 2 + (z - EYE[2] - .0002) ** 2)
    inn = ss(.0147, .0132, np.abs(ax - EYE[0])); lash = inn * np.exp(-(np.abs(gap) / .0009) ** 2) * front * (e < .0168) * (z > EYE[2]); c = mix(c, (.030, .018, .014), np.clip(lash * .92, 0, .9)); low = inn * np.exp(-(np.abs(gap) / .0008) ** 2) * front * (e < .0168) * (z <= EYE[2]); c = mix(c, S * np.array((.70, .42, .42)), np.clip(low * .8, 0, .8))
    white = np.array((.400, .355, .325)); q = np.tile(white, (len(x), 1)) * (1 - .55 * ss(.0060, .0140, np.abs(ax - EYE[0])) - .42 * ss(-.0030, .0040, z - EYE[2]))[:, None]; q = mix(q, (.40, .16, .13), .5 * ss(.0118, .0140, EYE[0] - ax)); I = np.array(k['iris'], np.float32); ir = np.tile(I, (len(x), 1)) * (.75 + .75 * ss(.0024, .0050, r) + .35 * noise(np.arctan2(z - EYE[2], x - np.sign(x) * EYE[0]) * 9, r * 500, 0 * r, 71))[:, None] * (1 - .55 * ss(.0005, .0040, z - EYE[2]))[:, None]; q = np.where((r < .0060)[:, None], ir, q); q = np.where(((r > .0053) & (r < .0061))[:, None], q * .35, q); q[r < .0024] = (.004, .004, .005); q[((x - np.sign(x) * EYE[0] + .0018) ** 2 + (z - EYE[2] - .0020) ** 2) < .00085 ** 2] = (.75, .76, .78); c[ball] = q[ball]
    return np.clip(c, 0, 1)
