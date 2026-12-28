"""Weapon and vehicle workshop: precise parts, painted by rules (wood grain, blued steel, worn edges, dirt) and baked to textures.
Space: +Y towards the muzzle, +Z up, +X right, origin on the bore line above the trigger. In the game +Y becomes -Z."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(__file__))
from common import *
import bmesh
from mathutils.bvhtree import BVHTree
OUT = os.path.join(ROOT, 'public', 'assets', 'guns'); PREV = os.path.join(os.environ.get('TEMP', '/tmp'), 'fh', 'guns'); V = Vector; os.makedirs(PREV, exist_ok=True)
FAST = 'fast' in sys.argv or 'shape' in sys.argv  # shapes only, no textures
# ------------------------------------------------------------------ paint: k = recipe, c = colour, w = wear on edges, r = roughness
PAINT = {
    'blued': dict(k='metal', c=(.056, .056, .060), bare=(.40, .39, .37), r=.39, w=.75), 'blued_old': dict(k='metal', c=(.075, .074, .078), bare=(.42, .40, .37), r=.42, w=1.1), 'steel': dict(k='metal', c=(.36, .355, .345), bare=(.62, .61, .59), r=.33, w=.5), 'bright': dict(k='metal', c=(.55, .545, .53), bare=(.7, .69, .67), r=.24, w=.3), 'iron': dict(k='metal', c=(.10, .095, .09), bare=(.33, .31, .29), r=.55, w=.8),
    'brass': dict(k='metal', c=(.60, .40, .16), bare=(.75, .56, .27), r=.30, w=.4), 'copper': dict(k='metal', c=(.52, .25, .13), bare=(.66, .36, .2), r=.30, w=.4), 'lead': dict(k='metal', c=(.18, .18, .19), bare=(.3, .3, .3), r=.5, w=.2),
    'pan': dict(k='metal', c=(.064, .064, .068), bare=(.42, .41, .39), r=.40, w=1.0), 'wood_dp': dict(k='wood', c=(.215, .078, .028), d=(.088, .028, .011), r=.40, w=1.0),
    'wood_fi': dict(k='wood', c=(.265, .118, .042), d=(.105, .038, .013), r=.40, w=.55), 'wood_su': dict(k='wood', c=(.235, .072, .022), d=(.092, .024, .009), r=.36, w=.65), 'wood_dark': dict(k='wood', c=(.125, .055, .024), d=(.05, .02, .01), r=.45, w=.6), 'wood_raw': dict(k='wood', c=(.46, .30, .16), d=(.30, .17, .08), r=.7, w=.2),
    'bakelite': dict(k='flat', c=(.028, .018, .014), r=.32, w=.3), 'rubber': dict(k='flat', c=(.016, .016, .017), r=.8, w=.1), 'black': dict(k='flat', c=(.004, .004, .005), r=.9, w=0), 'leather': dict(k='leather', c=(.115, .052, .024), r=.52, w=.6), 'leather_dk': dict(k='leather', c=(.04, .022, .014), r=.5, w=.7),
    'web': dict(k='cloth', c=(.205, .165, .095), r=.95, s=900, w=.3), 'rag': dict(k='cloth', c=(.46, .44, .39), r=.97, s=520, w=0), 'cork': dict(k='flat', c=(.28, .17, .09), r=.9, w=.2), 'paper': dict(k='flat', c=(.52, .47, .36), r=.85, w=.25),
    # vehicle paint: ww = worn whitewash, snow = lying snow, low = mud and packed snow (None: by height above the ground)
    'tsu': dict(k='tank', c=(.050, .064, .031), r=.62, w=.75, ww=.44, snow=.5), 'tsu_star': dict(k='tank', c=(.050, .064, .031), r=.62, w=.75, ww=.36, snow=.5, decal='star', dy=.32, dz=.985), 'tsu_num': dict(k='tank', c=(.050, .064, .031), r=.62, w=.75, ww=.36, snow=.5, decal='num_su', dy=-.30, dz=1.035, dw=.28, dh=.14), 'tfi_num': dict(k='tank', c=(.060, .076, .044), r=.60, w=.8, ww=0, snow=.7, decal='num_fi', dy=.09, dz=.45, dw=.50, dh=.25), 'log': dict(k='wood', c=(.135, .092, .058), d=(.05, .034, .022), r=.88, w=.1), 'tfi': dict(k='tank', c=(.060, .076, .044), r=.60, w=.8, ww=0, snow=.7), 'tfi_band': dict(k='tank', c=(.060, .076, .044), r=.60, w=.8, ww=0, snow=.6, band=[(1.0, 1.065, (.62, .64, .65)), (1.065, 1.135, (.018, .085, .30)), (1.135, 1.20, (.62, .64, .65))]),
    # summer 1944: dust instead of snow; lz = height of the ground
    'tsu44': dict(k='tank', c=(.052, .066, .030), r=.62, w=.7, ww=0, snow=.35, dust=1), 'tsu44_num': dict(k='tank', c=(.052, .066, .030), r=.62, w=.7, ww=0, snow=.35, dust=1), 'tfi44': dict(k='tank', c=(.055, .072, .038), r=.62, w=.7, ww=0, snow=.35, dust=1, camo=((.200, .140, .072), (.150, .160, .140))), 'gear44': dict(k='tank', c=(.050, .058, .034), r=.68, w=.9, ww=0, snow=0, low=.62, dust=1), 'track44': dict(k='tank', c=(.085, .076, .066), r=.55, w=1.1, ww=0, snow=0, low=.40, steel=1, dust=1), 'tyre44': dict(k='tank', c=(.017, .017, .018), r=.85, w=.1, ww=0, snow=0, low=.50, dust=1), 'lens': dict(k='flat', c=(.36, .38, .37), r=.14, w=0), 'boards': dict(k='wood', c=(.20, .165, .12), d=(.095, .072, .05), r=.92, w=.3), 'tsu44_t': dict(k='tank', c=(.052, .066, .030), r=.66, w=.6, ww=0, snow=.35, dust=1, low=.0, decal='num_t34', dy=.12, dz=1.06, dw=.92, dh=.36), 'tfi44_n': dict(k='tank', c=(.055, .072, .038), r=.62, w=.7, ww=0, snow=.35, dust=1, camo=((.200, .140, .072), (.150, .160, .140)), decal='num_stug', dy=-.28, dz=.98, dw=.74, dh=.17), 'concrete': dict(k='tank', c=(.150, .148, .125), r=.93, w=.2, ww=0, snow=.2, dust=1, camo=((.120, .095, .058), (.070, .082, .050))), 'cast44': dict(k='paint', c=(.052, .066, .030), r=.72, w=.5, cast=1), 'castfi44': dict(k='paint', c=(.055, .072, .038), r=.72, w=.5, cast=1),
    'tgear': dict(k='tank', c=(.050, .060, .034), r=.66, w=.9, ww=.12, snow=0, low=.55), 'track': dict(k='tank', c=(.085, .078, .070), r=.58, w=1.0, ww=0, snow=0, low=.42, steel=1), 'canvas': dict(k='cloth', c=(.15, .135, .085), r=.95, s=260, w=.2),
    'pgreen': dict(k='paint', c=(.052, .066, .034), r=.55, w=.7), 'pgrey': dict(k='paint', c=(.115, .125, .115), r=.5, w=.7), 'pgreen2': dict(k='paint', c=(.085, .10, .05), r=.5, w=.7), 'pwhite': dict(k='paint', c=(.62, .63, .62), r=.6, w=.8), 'pred': dict(k='paint', c=(.35, .03, .02), r=.5, w=.5), 'cast': dict(k='paint', c=(.05, .062, .036), r=.7, w=.5, cast=1), 'white': dict(k='flat', c=(.75, .74, .7), r=.6, w=0),
}
RELIEF = [None]  # a gun's own fine shapes: f(b, P) -> height in millimetres, dirt from 0 to 1
def pressed(b, nrm, col):
    """Lay the fine shapes of this gun under its paint."""
    if not RELIEF[0]: return nrm, col
    h, low = RELIEF[0](b, b.n('NewGeometry').outputs['Position']); return b.n('Bump', None, Strength=1.0, Distance=.001, Height=h, Normal=nrm), b.mix(low, col, (.012, .011, .010))
class NB:
    """Small node builder."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def n(s, kind, props=None, **inp):
        q = s.t.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(q, k, v)
        for k, v in inp.items(): s.set(q, int(k[1:]) if k[0] == 'i' and k[1:].isdigit() else k.replace('_', ' '), v)
        return q
    def set(s, q, k, v):
        i = q.inputs[k]
        if hasattr(v, 'outputs'): v = v.outputs[0]
        if hasattr(v, 'links'): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if hasattr(v, '__len__') and len(v) == 3 and len(getattr(i, 'default_value', (0,))) == 4 else v
    def m(s, op, a, b=0.0, c=0.0, clamp=False): return s.n('Math', {'operation': op, 'use_clamp': clamp}, i0=a, i1=b, i2=c)
    def mix(s, f, a, b, mode='MIX'): q = s.n('Mix', {'data_type': 'RGBA', 'blend_type': mode, 'clamp_factor': True}); s.set(q, 0, f); s.set(q, 6, a); s.set(q, 7, b); return q.outputs[2]
    def noise(s, p, sc, det=3, rough=.55, scale=(1, 1, 1), dist=0): mp = s.n('Mapping', None, Vector=p, Scale=scale); return s.n('TexNoise', None, Vector=mp, Scale=sc, Detail=det, Roughness=rough, Distortion=dist).outputs[0]
    def step(s, a, lo, hi): return s.n('MapRange', {'interpolation_type': 'SMOOTHSTEP'}, i0=a, i1=lo, i2=hi, i3=0.0, i4=1.0).outputs[0]
def paint(m, name, scale=1.0, local=False):
    """Fill material m with a recipe. Returns the three things that can be baked: colour, (shade, roughness, metal), normal."""
    d = PAINT[name]; b = NB(m); g = b.n('NewGeometry'); P = g.outputs['Position']; mp = b.n('Mapping', None, Vector=P, Scale=(1 / scale,) * 3).outputs[0]; ao = b.n('AmbientOcclusion', {'samples': 10, 'only_local': local}, Distance=.035 * scale).outputs[1]; bev = b.n('Bevel', {'samples': 6}, Radius=.0011 * scale)
    edge = b.m('SUBTRACT', 1.0, b.n('VectorMath', {'operation': 'DOT_PRODUCT'}, i0=bev, i1=g.outputs['Normal']).outputs[1]); edge = b.m('MULTIPLY', b.step(edge, .012, .16), b.step(ao, .45, .8)); n1 = b.noise(mp, 55, 4); n2 = b.noise(mp, 420, 3); n3 = b.noise(mp, 14, 3); wear = b.m('MULTIPLY', edge, b.step(b.m('ADD', b.m('MULTIPLY', n1, .7), b.m('MULTIPLY', n2, .5)), .72 - .3 * d['w'], .95 - .22 * d['w'])); occ = b.step(ao, 0.0, .9); dirt = b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(ao, .25, .85)), b.step(n1, .3, .6)); H = b.m('MULTIPLY', n2, .12); metal = 0.0; rough = d['r']; bump = .25; k = d['k']
    if k == 'metal':
        scr = b.step(b.noise(mp, 260, 2, scale=(1, .04, 1), dist=.4), .60, .72); scr2 = b.step(b.noise(mp, 190, 2, scale=(.05, 1, .3), dist=.6), .66, .76); patch = b.step(b.m('ADD', b.m('MULTIPLY', n3, .75), b.m('MULTIPLY', n1, .25)), .5, .72); col = b.mix(b.m('MULTIPLY', patch, .55), d['c'], tuple(x * 1.75 + .012 for x in d['c'])); col = b.mix(b.m('MULTIPLY', b.m('ADD', scr, scr2), .16 * d['w'] + .05), col, d['bare']); col = b.mix(wear, col, d['bare']); rust = b.m('MULTIPLY', dirt, b.step(n2, .52, .62)); col = b.mix(b.m('MULTIPLY', rust, .55), col, (.10, .045, .02)); metal = b.m('SUBTRACT', 1.0, b.m('MULTIPLY', rust, .7)); rough = b.m('ADD', b.m('ADD', d['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .28)), b.m('SUBTRACT', b.m('MULTIPLY', rust, .3), b.m('MULTIPLY', wear, .08))); H = b.m('ADD', b.m('MULTIPLY', n2, .10), b.m('MULTIPLY', b.m('ADD', scr, scr2), -.10)); bump = .16
    elif k == 'wood':
        w = b.noise(mp, 7, 2, scale=(1, .22, 1)); ring = b.m('PINGPONG', b.m('MULTIPLY', b.m('ADD', w, b.m('MULTIPLY', b.noise(mp, 60, 2, scale=(1, .05, 1)), .06)), 13), 1.0); fib = b.noise(mp, 900, 3, scale=(1, .018, 1)); pore = b.step(b.noise(mp, 620, 2, scale=(1, .035, 1)), .60, .70); t = b.m('ADD', b.m('MULTIPLY', b.step(ring, .1, 1.0), .62), b.m('MULTIPLY', fib, .42)); col = b.mix(t, d['c'], d['d']); col = b.mix(b.m('MULTIPLY', pore, .45), col, tuple(x * .45 for x in d['d'])); col = b.mix(b.m('MULTIPLY', b.step(n3, .45, .75), .35), col, tuple(x * .55 for x in d['d'])); dent = b.step(b.noise(mp, 38, 1), .70, .76); col = b.mix(b.m('MULTIPLY', wear, .75), col, tuple(min(.7, x * 1.9 + .06) for x in d['c'])); col = b.mix(b.m('MULTIPLY', dirt, .6), col, (.016, .010, .007)); rough = b.m('ADD', b.m('ADD', d['r'], b.m('MULTIPLY', pore, .25)), b.m('ADD', b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .30), b.m('MULTIPLY', wear, .2))); H = b.m('SUBTRACT', b.m('SUBTRACT', b.m('MULTIPLY', fib, .12), b.m('MULTIPLY', pore, .35)), b.m('MULTIPLY', dent, .6)); bump = .32
    elif k == 'paint':
        chip = b.step(b.m('ADD', wear, b.m('MULTIPLY', b.step(b.noise(mp, 90, 5, .7), .66, .70), .55)), .35, .5); col = b.mix(b.m('MULTIPLY', n3, .5), d['c'], tuple(x * .72 for x in d['c'])); col = b.mix(chip, col, (.17, .155, .14)); col = b.mix(b.m('MULTIPLY', dirt, .6), col, (.03, .024, .018)); metal = b.m('MULTIPLY', chip, .75); rough = b.m('ADD', d['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .3)); H = b.m('ADD', b.m('MULTIPLY', chip, -.4), b.m('MULTIPLY', b.noise(mp, 160, 4) if d.get('cast') else n2, 1.1 if d.get('cast') else .08)); bump = .5 if d.get('cast') else .3
    elif k == 'tank':
        z = b.n('SeparateXYZ', None, Vector=P).outputs[2]; nz = b.n('SeparateXYZ', None, Vector=bev).outputs[2]; streak = b.noise(mp, 75, 3, scale=(1, 1, .07)); dk = tuple(x * .66 for x in d['c']); col = b.mix(b.step(n3, .38, .66), d['c'], dk); col = b.mix(b.m('MULTIPLY', b.step(nz, .5, 1.0), .35), col, tuple(x * 1.5 + .008 for x in d['c'])); flat = b.m('SUBTRACT', 1.0, b.step(b.m('ABSOLUTE', nz), .35, .55))
        for ci, cc in enumerate(d.get('camo', ())): col = b.mix(b.step(b.noise(b.n('Mapping', None, Vector=mp, Location=(3.7 * ci + 1.3, 1.9 * ci, 5.1 * ci)).outputs[0], 6.2 - ci, 2, .45, dist=.5), .535 + .02 * ci, .555 + .02 * ci), col, b.mix(b.step(n3, .38, .66), cc, tuple(x * .72 for x in cc)))
        for z0, z1, bc in d.get('band', ()): col = b.mix(b.m('MULTIPLY', b.m('MULTIPLY', b.step(z, z0 - .003, z0 + .003), b.m('SUBTRACT', 1.0, b.step(z, z1 - .003, z1 + .003))), b.m('MULTIPLY', flat, b.m('SUBTRACT', 1.0, b.m('MULTIPLY', b.step(b.m('ADD', b.m('MULTIPLY', n1, .5), b.m('MULTIPLY', n2, .5)), .56, .64), .55)))), col, bc)
        white = 0.0
        if d['ww']: t = .63 - .27 * d['ww']; white = b.step(b.m('SUBTRACT', b.m('ADD', b.m('MULTIPLY', n3, .34), b.m('ADD', b.m('MULTIPLY', streak, .40), b.m('MULTIPLY', n1, .30))), b.m('MULTIPLY', edge, .22)), t, t + .11); col = b.mix(b.m('MULTIPLY', white, .88), col, b.mix(n1, (.44, .45, .44), (.60, .61, .61)))
        if d.get('decal'):
            ys = b.n('SeparateXYZ', None, Vector=P).outputs; img = b.n('TexImage', {'extension': 'CLIP', 'image': bpy.data.images.load(os.path.join(PREV, d['decal'] + '.png'), check_existing=True)}, Vector=b.n('CombineXYZ', None, i0=b.m('ADD', b.m('MULTIPLY', b.m('MULTIPLY', b.m('SUBTRACT', ys[1], d['dy']), b.m('SIGN', b.n('SeparateXYZ', None, Vector=bev).outputs[0])), 1 / d.get('dw', .30)), .5), i1=b.m('ADD', b.m('MULTIPLY', b.m('SUBTRACT', ys[2], d['dz']), 1 / d.get('dh', .30)), .5))); mask = b.m('MULTIPLY', b.m('MULTIPLY', img.outputs[1], b.step(b.m('ABSOLUTE', b.n('SeparateXYZ', None, Vector=bev).outputs[0]), .6, .7)), b.m('SUBTRACT', 1.0, b.m('MULTIPLY', b.step(b.m('ADD', b.m('MULTIPLY', n1, .5), b.m('MULTIPLY', n2, .5)), .55, .63), .7))); col = b.mix(mask, col, img.outputs[0])
        chip = b.step(b.m('ADD', wear, b.m('MULTIPLY', b.step(b.noise(mp, 110, 5, .7), .665, .70), .55)), .35, .5); col = b.mix(chip, col, (.20, .185, .165) if d.get('steel') else (.115, .085, .065)); rust = b.m('MULTIPLY', dirt, b.step(b.m('ADD', b.m('MULTIPLY', streak, .6), b.m('MULTIPLY', n2, .4)), .5, .62)); col = b.mix(b.m('MULTIPLY', dirt, .55), col, (.045, .036, .026)); col = b.mix(b.m('MULTIPLY', rust, .6), col, (.13, .048, .018))
        low = d.get('low'); low = low if low is not None else b.m('MULTIPLY', b.m('SUBTRACT', 1.0, b.step(z, d.get('lz', -.62), d.get('lz', -.62) + .74)), .85); mud = b.step(b.m('ADD', b.m('ADD', b.m('MULTIPLY', n1, .45), b.m('MULTIPLY', n3, .35)), b.m('MULTIPLY', low, .36)), .56, .72); mc = b.mix(b.step(b.m('ADD', b.m('MULTIPLY', n1, .6), b.m('MULTIPLY', n2, .3)), .42, .52), *d.get('mudc', ((.075, .058, .042), (.185, .150, .102) if d.get('dust') else (.50, .51, .54)))); col = b.mix(b.m('MULTIPLY', mud, .9), col, mc); sn = 0.0
        if d['snow']: sn = b.m('MULTIPLY', b.step(nz, .86, .98), b.step(b.m('ADD', b.m('ADD', b.m('MULTIPLY', n3, .5), b.m('MULTIPLY', n1, .4)), b.m('MULTIPLY', b.m('SUBTRACT', 1.0, ao), .45)), .72 - .28 * d['snow'], .80 - .28 * d['snow'])); col = b.mix(b.m('MULTIPLY', sn, .45) if d.get('dust') else sn, col, d.get('dustc', (.20, .165, .115)) if d.get('dust') else (.78, .81, .86))
        metal = b.m('MULTIPLY', b.m('MULTIPLY', chip, .85 if d.get('steel') else .5), b.m('SUBTRACT', 1.0, b.m('MAXIMUM', mud, sn))); rough = b.m('MAXIMUM', b.m('ADD', b.m('ADD', d['r'], b.m('MULTIPLY', white, .16)), b.m('SUBTRACT', b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .3), b.m('MULTIPLY', chip, .12))), b.m('MULTIPLY', b.m('MAXIMUM', mud, sn), .93)); H = b.m('ADD', b.m('ADD', b.m('MULTIPLY', n2, .16), b.m('MULTIPLY', b.m('ADD', mud, sn), .8)), b.m('SUBTRACT', b.m('MULTIPLY', white, .2), b.m('MULTIPLY', chip, .4))); bump = .42
    elif k == 'cloth':
        s1 = b.m('SINE', b.m('MULTIPLY', b.n('SeparateXYZ', None, Vector=mp).outputs[0], d['s'] * 6.28)); s2 = b.m('SINE', b.m('MULTIPLY', b.n('SeparateXYZ', None, Vector=mp).outputs[1], d['s'] * 6.28)); H = b.m('ADD', b.m('MULTIPLY', b.m('MULTIPLY', s1, s2), .4), b.m('MULTIPLY', n2, .5)); col = b.mix(b.m('ADD', b.m('MULTIPLY', n1, .5), b.m('MULTIPLY', n2, .4)), tuple(x * .62 for x in d['c']), tuple(min(1, x * 1.25) for x in d['c'])); col = b.mix(b.m('MULTIPLY', dirt, .5), col, (.04, .03, .02)); bump = .5
    elif k == 'knit':
        xyz = b.n('SeparateXYZ', None, Vector=mp).outputs; rib = b.m('ABSOLUTE', b.m('SINE', b.m('ADD', b.m('MULTIPLY', b.m('ADD', xyz[0], b.m('MULTIPLY', xyz[2], .6)), 1500), b.m('MULTIPLY', n1, .8)))); row = b.m('ABSOLUTE', b.m('SINE', b.m('ADD', b.m('MULTIPLY', xyz[1], 1150), b.m('MULTIPLY', rib, 1.1)))); fuzz = b.noise(mp, 1500, 3); H = b.m('ADD', b.m('MULTIPLY', b.m('MULTIPLY', rib, row), .8), b.m('MULTIPLY', fuzz, .45)); t = b.m('ADD', b.m('MULTIPLY', b.m('MULTIPLY', rib, row), .6), b.m('MULTIPLY', fuzz, .5)); col = b.mix(t, tuple(x * .38 for x in d['c']), tuple(min(1, x * 1.45) for x in d['c'])); col = b.mix(b.m('MULTIPLY', b.step(n3, .5, .7), .25), col, tuple(x * .7 for x in d['c'])); bump = .75
    elif k == 'leather':
        vo = b.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=mp, Scale=520).outputs[0]; cr = b.step(vo, .0, .12); col = b.mix(b.m('MULTIPLY', n3, .7), d['c'], tuple(x * .5 for x in d['c'])); col = b.mix(b.m('MULTIPLY', wear, .8), col, tuple(x * 2.4 + .02 for x in d['c'])); col = b.mix(b.m('MULTIPLY', dirt, .5), col, (.015, .01, .008)); H = b.m('ADD', b.m('MULTIPLY', cr, .5), b.m('MULTIPLY', n1, .5)); rough = b.m('ADD', d['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .35)); bump = .4
    else: col = b.mix(b.m('MULTIPLY', n1, .5), d['c'], tuple(x * .6 for x in d['c'])); col = b.mix(b.m('MULTIPLY', wear, .5), col, tuple(min(1, x * 2.2 + .03) for x in d['c'])); rough = b.m('ADD', d['r'], b.m('MULTIPLY', b.m('SUBTRACT', n1, .5), .2))
    col = b.mix(1.0, col, b.n('CombineColor', None, i0=(q := b.m('ADD', .55, b.m('MULTIPLY', occ, .45))), i1=q, i2=q), 'MULTIPLY'); bev, col = pressed(b, bev, col); nrm = b.n('Bump', None, Strength=bump, Distance=.0006 * scale, Height=H, Normal=bev); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=occ, i1=b.m('MAXIMUM', b.m('MINIMUM', rough, 1.0), .12), i2=metal); lk = b.t.links
    def use(what):
        if what == 'normal': p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
        elif what == 'preview': p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); b.set(p, 'Base Color', col); b.set(p, 'Roughness', rough); b.set(p, 'Metallic', metal); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    return use
# ------------------------------------------------------------------ shapes
def sect(y, zt, zb, w, top=2.3, bot=2.3, seg=22, x=0, groove=0):
    """Rounded cross-section at y: top and bottom heights, half width; larger numbers are squarer. groove = finger groove in the sides."""
    o = []; zc = (zt + zb) / 2; h = (zt - zb) / 2
    for i in range(seg): a = 2 * math.pi * (i + .5) / seg; c, s = math.cos(a), math.sin(a); n = top if s > 0 else bot; r = (abs(c) ** n + abs(s) ** n) ** (-1 / n); g = 1 - groove * math.exp(-((s * r - .15) / .28) ** 2); o.append((x + c * r * w * g, y, zc + s * r * h))
    return o
def smooth_rows(rows, step=.02):
    """Fill in between profile rows with soft curves."""
    K = max(len(r) for r in rows); rows = [list(r) + [0] * (K - len(r)) for r in rows]; ys = [r[0] for r in rows]; o = []; n = len(rows)
    for i in range(n - 1):
        m = max(1, int(abs(ys[i + 1] - ys[i]) / step)); p0, p1, p2, p3 = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(n - 1, i + 2)]
        for j in range(m):
            t = j / m; r = [ys[i] + (ys[i + 1] - ys[i]) * t]
            for k in range(1, len(p1)):
                d1 = (p2[k] - p0[k]) / max(1e-6, p2[0] - p0[0]) if i > 0 else (p2[k] - p1[k]) / (p2[0] - p1[0]); d2 = (p3[k] - p1[k]) / max(1e-6, p3[0] - p1[0]) if i < n - 2 else (p2[k] - p1[k]) / (p2[0] - p1[0]); L = p2[0] - p1[0]; s1 = (p2[k] - p1[k]) / L
                if s1 == 0: d1 = d2 = 0
                else: d1 = max(-3 * abs(s1), min(3 * abs(s1), d1)) if d1 * s1 > 0 else 0; d2 = max(-3 * abs(s1), min(3 * abs(s1), d2)) if d2 * s1 > 0 else 0
                r.append((2 * t ** 3 - 3 * t * t + 1) * p1[k] + (t ** 3 - 2 * t * t + t) * L * d1 + (3 * t * t - 2 * t ** 3) * p2[k] + (t ** 3 - t * t) * L * d2)
            o.append(r)
    return o + [list(rows[-1])]
def stock(b, rows, mat, step=.018, **k): b.loft([sect(*r[:4], groove=r[4] if len(r) > 4 else 0, **k) for r in smooth_rows(rows, step)][::1], mat)
def pipe(b, y0, y1, r, mat, x=0, z=0, seg=20, ri=0, r1=None):
    """Straight tube along the gun; ri = bore radius."""
    r1 = r1 or r; b.lathe([(ri, y0), (r, y0), (r1, y1), (ri, y1)] + ([(ri, y0)] if ri else []), mat, seg, T(x, 0, z), True, 'Y') if ri else b.lathe([(1e-5, y0), (r, y0), (r1, y1), (1e-5, y1)], mat, seg, T(x, 0, z), True, 'Y')
def turn(b, prof, mat, x=0, z=0, seg=20): b.lathe([(max(r, 1e-5), y) for y, r in prof], mat, seg, T(x, 0, z), True, 'Y')
def slab(b, poly, w, mat, x=0, ch=.0012): b.prism(poly, w, mat, T(x, 0, 0), ch)
def strap(b, pts, w, t, mat):
    """Flat band through (y, z) points, w wide and t thick."""
    P = [V((0, p[0], p[1])) for p in pts]; R = []
    for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = V((0, -d.z, d.y)); R.append([(sx * w / 2, (p + n * st * t / 2).y, (p + n * st * t / 2).z) for sx, st in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    b.loft(R, mat, False)
def curve(pts, n=6):
    """Soft line through points."""
    P = [V(p) for p in pts]; o = []
    for i in range(len(P) - 1):
        a, b_, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(n): t = j / n; o.append(tuple(.5 * ((2 * b_) + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-1])]
def screw(b, x, y, z, r=.003, mat='steel', side=1): b.tube([(x, y, z), (x + side * .0014, y, z)], r, mat, 12); b.box((x + side * .0013, y, z), (.0008, r * 1.7, .0007), 'black')
def rifle_round(b, M, tip='copper', s=1.0): b.lathe([(1e-5, -.0), (.0071 * s, 0), (.0071 * s, .0016 * s), (.0061 * s, .003 * s), (.0058 * s, .039 * s), (.0043 * s, .044 * s), (.0043 * s, .0535 * s)], 'brass', 10, M, True, 'Y'); b.lathe([(.0039 * s, .0535 * s), (.0038 * s, .062 * s), (.0024 * s, .072 * s), (1e-5, .077 * s)], tip, 10, M, True, 'Y')
def outward(me):
    """Turn every separate piece so that its surface faces out. Returns how many were inside out."""
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); seen = set(); n = 0
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); isl = []
        while st:
            q = st.pop(); isl.append(q)
            for e in q.edges:
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        c = sum((v.co for q in isl for v in q.verts), V((0, 0, 0))) / sum(len(q.verts) for q in isl)
        if sum((q.verts[0].co - c).dot((q.verts[i].co - c).cross(q.verts[i + 1].co - c)) for q in isl for i in range(1, len(q.verts) - 1)) < 0: bmesh.ops.reverse_faces(bm, faces=isl); n += 1
    bm.to_mesh(me); bm.free(); return n
class Gun:
    """A weapon made of moving parts, marks (muzzle, sights, hand holds) and one set of textures."""
    def __init__(s, name, size=2048, scale=1.0): reset(); s.name = name; s.size = size; s.scale = scale; s.obs = {}; s.at = {}; s.marks = []; s.weight = {}; s.info = {}; s.extra = []
    def part(s, name, b, at=(0, 0, 0), cuts=(), parent=None, sharp=40, weight=1.0, shift=None):
        """at = the point it moves and turns around. cuts = shapes to remove."""
        o = b.obj(name, None); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5 * s.scale); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if cuts else None; bm.to_mesh(me); bm.free(); outward(me)
        for i, c in enumerate(cuts):
            q = c.obj('cut', None); qb = bmesh.new(); qb.from_mesh(q.data); bmesh.ops.remove_doubles(qb, verts=qb.verts, dist=2e-5 * s.scale); bmesh.ops.recalc_face_normals(qb, faces=qb.faces); qb.to_mesh(q.data); qb.free(); m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = q; m.solver = 'EXACT'; m.use_self = True; n = len(o.data.polygons); only(o); bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(q)
            if len(o.data.polygons) == n or len(o.data.polygons) < 4: print('  CUT did nothing', s.name, name, i, n, len(o.data.polygons))
        outward(o.data)
        o.data.transform(Matrix.Translation(-V(at))) if not shift else None; o.location = at; o.data.set_sharp_from_angle(angle=rad(sharp)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); s.obs[name] = o; s.at[name] = V(at); s.weight[name] = weight
        if parent: o.parent = s.obs[parent]; o.location = V(at) - s.at[parent]
        return o
    def mark(s, name, at, rot=(0, 0, 0), parent=None, **extra):
        e = empty('m_' + name, at, rot)
        if parent: e.parent = s.obs[parent]; e.location = V(at) - s.at[parent]
        for k, v in extra.items(): e[k] = v
        s.marks.append(e); return e
    def glass(s, b, name='glass', parent=None):
        """See-through piece: no baked textures, the game gives it a glass material. Built around its parent's origin."""
        o = b.obj(name, None); s.extra.append(o)
        if parent: o.parent = s.obs[parent]
        return o
    only_ = None  # bake just these pictures
    def meshes(s): return list(s.obs.values())
    def unwrap(s, margin=.004):
        obs = s.meshes(); only(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(62), island_margin=0, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        L = .40 * s.scale
        for o in obs:
            me = o.data; u = me.uv_layers[0].data; a = np.zeros(len(u) * 2, np.float32); u.foreach_get('uv', a); a = a.reshape(-1, 2); c = np.zeros(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); ax = int(np.argmax(np.ptp(c, axis=0))) if len(c) else 1; span = np.ptp(c[:, ax])
            if span < L * 1.35: continue
            m = max(2, round(span / L)); g = np.minimum(m - 1, ((c[:, ax] - c[:, ax].min()) / (span + 1e-9) * m).astype(int)); ls = np.zeros(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt)
            for i in range(len(g)): a[ls[i]:ls[i] + lt[i], 0] += g[i] * 10
            u.foreach_set('uv', a.ravel())
        for n, o in s.obs.items():
            k = s.weight[n]
            if k != 1: u = o.data.uv_layers[0].data; a = np.zeros(len(u) * 2, np.float32); u.foreach_get('uv', a); u.foreach_set('uv', a * k)
        only(obs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE' if len(obs) < 40 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        A = sum(abs(np.sum((lambda p: p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))(np.array([o.data.uv_layers[0].data[i].uv[:] for i in q.loop_indices])))) / 2 for o in obs for q in o.data.polygons); print('  atlas filled', round(A * 100), '%')
    def bake(s, local=(), threads=5):
        t0 = time.time(); obs = s.meshes(); use = []; s.unwrap(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = threads; sc.render.bake.margin = 10; sc.render.bake.margin_type = 'EXTEND'; sc.render.bake.use_clear = True
        for o in obs:
            for sl in o.material_slots:
                loc = o.name in local; nm = sl.material.name.split('.')[0]; key = nm + ('_loc' if loc else ''); m = bpy.data.materials.get(key)
                if not m or not m.get('done'): m = m or bpy.data.materials.new(key); use.append((m, paint(m, nm, s.scale, loc))); m['done'] = 1
                sl.material = m
        for what, size, cs, samples in (('color', s.size, 'sRGB', 6), ('orm', s.size // 2, 'Non-Color', 6), ('normal', s.size, 'Non-Color', 5)):
            if s.only_ and what not in s.only_: continue
            im = bpy.data.images.new(what, size, size, alpha=False, float_buffer=False); im.colorspace_settings.name = cs; sc.cycles.samples = samples
            for m, u in use: u(what); q = m.node_tree.nodes.get('target') or m.node_tree.nodes.new('ShaderNodeTexImage'); q.name = 'target'; q.image = im; m.node_tree.nodes.active = q
            only(obs); bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', use_clear=True, margin=max(2, int(size * .004) - 1)); im.filepath_raw = os.path.join(PREV, f'{s.name}_{what}.png'); im.file_format = 'PNG'; im.save(); s.info[what] = im
        print('  baked', s.name, round(time.time() - t0), 's')
    def finish(s, local=(), hands=None, tp=1500, light=False):
        """Bake, write the model for the player's hands and a light one for soldiers further away."""
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.meshes()); print('GUN', s.name, 'tris', tris)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PREV, s.name + '.blend'))
        if 'shape' in sys.argv: return
        if FAST: s.preview(getattr(s, 'views', None)); return
        s.bake(local); s.preview(getattr(s, 'views', None)); only(s.meshes() + s.marks + s.extra); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, s.name + '.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_materials='NONE', export_extras=True, export_vertex_color='NONE', export_tangents=False)
        if tp: s.far(tp)
    def far(s, tris, skip=('clip', 'round', 'spare')):
        """One light mesh with colours in its corners."""
        bpy.context.view_layer.update(); im = s.info['color']; N = im.size[0]; px = np.zeros(N * N * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(N, N, 4)[:, :, :3]; k = 16; sm = px[:N // k * k, :N // k * k].reshape(N // k, k, N // k, k, 3).mean((1, 3)); c = []
        for n, o in s.obs.items():
            if n in skip: continue
            q = o.copy(); q.data = o.data.copy(); q.parent = None; q.matrix_world = o.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); c.append(q)
        only(c); bpy.context.view_layer.objects.active = c[0]; bpy.ops.object.join(); o = c[0]; bpy.ops.object.transform_apply(); n = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; me.validate(); me.materials.clear(); L = len(me.loops); uv = np.zeros(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = np.clip(uv.reshape(-1, 2), 0, .999); M = sm.shape[0]; col = np.ones((L, 4), np.float32); ij = (uv * M).astype(int); col[:, :3] = sm[ij[:, 1], ij[:, 0]] ** 1; at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', col.ravel()); me.uv_layers.remove(me.uv_layers[0]); me.set_sharp_from_angle(angle=rad(50)); o.name = 'far'; only(o); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, s.name + '_far.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); print('  far', len(me.loop_triangles) or sum(len(p.vertices) - 2 for p in me.polygons)); bpy.data.objects.remove(o)
    def preview(s, views=None):
        bpy.context.view_layer.update()
        for m in bpy.data.materials:
            nm = m.name.split('_loc')[0].split('.')[0]
            if nm in PAINT: u = paint(m, nm, s.scale) if not m.get('done') else None; (u or (lambda w: None))('preview')
        if not FAST:  # show the finished textures instead of the recipe
            m = bpy.data.materials.new('baked'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; f = lambda k: (lambda q: (setattr(q, 'image', s.info[k]), q)[1])(nt.nodes.new('ShaderNodeTexImage')); nt.links.new(f('color').outputs[0], p.inputs['Base Color']); q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(f('orm').outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], p.inputs['Roughness']); nt.links.new(q.outputs[2], p.inputs['Metallic']); n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(f('normal').outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], p.inputs['Normal']); s.keep = {o.name: [x.material for x in o.material_slots] for o in s.meshes()}
            for o in s.meshes():
                for sl in o.material_slots: sl.material = m
        bb = [o.matrix_world @ V(c) for o in s.meshes() for c in o.bound_box]; lo = V([min(p[i] for p in bb) for i in range(3)]); hi = V([max(p[i] for p in bb) for i in range(3)]); c = (lo + hi) / 2; L = max(hi - lo)
        for i, (loc, tgt, lens, res) in enumerate(views or [((c.x + L * 1.9, c.y, c.z + L * .12), c, 62, (1500, int(min(1300, max(520, 1500 * (hi.z - lo.z) / L * 1.12))))), ((-L * .75, c.y - L * .85, c.z + L * .62), c, 48, (1300, 620))]): shot(os.path.join(PREV, f'{s.name}_{i}.png'), loc, tgt, tuple(int(q * .62) for q in res) if FAST else res, lens, samples=5 if FAST else 16, sky=.9, sun=3.5, sunrot=(50, 0, 60 if not i else -50))
