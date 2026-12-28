"""The second finish of the weapons: same shapes, same marks, better steel and wood, stamped letters.
Run: blender -b --factory-startup -P tools/blender/finish2.py -- m1903 [look]   Needs the shape that guns*.py saved (…/fh/guns/<name>.blend) and stamps.py."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__))
import gunkit; from gunkit import *
NEW = os.path.join(ROOT, 'public', 'assets', 'guns_new'); LOOK = 'look' in sys.argv; first = gunkit.paint
M2 = {  # colour (what steel mirrors), bare steel, roughness, wear, brown age
    'blued': dict(c=(.110, .116, .129), bare=(.50, .49, .47), r=.36, w=.8, age=.25), 'blued_old': dict(c=(.140, .138, .140), bare=(.50, .48, .45), r=.41, w=1.1, age=.55), 'steel': dict(c=(.44, .435, .425), bare=(.64, .63, .61), r=.34, w=.5, age=.15), 'bright': dict(c=(.56, .555, .54), bare=(.70, .69, .67), r=.25, w=.3, age=.08), 'iron': dict(c=(.165, .158, .150), bare=(.42, .40, .37), r=.54, w=.8, age=.6),
    'pan': dict(c=(.118, .122, .131), bare=(.50, .49, .47), r=.37, w=1.15, age=.35, patch=.16, smear=.16),
    'park': dict(c=(.150, .157, .146), bare=(.46, .455, .43), r=.56, w=.8, age=.2), 'ptrdgrey': dict(c=(.135, .138, .142), bare=(.5, .49, .47), r=.44, w=1.0, age=.4), 'brass': dict(c=(.62, .42, .17), bare=(.78, .60, .30), r=.30, w=.5, age=.3), 'copper': dict(c=(.54, .27, .14), bare=(.70, .40, .23), r=.30, w=.4, age=.3), 'lead': dict(c=(.20, .20, .21), bare=(.34, .34, .34), r=.5, w=.2, age=.1),
}
W2 = {  # light and dark of the grain
    'wood_de': dict(c=(.205, .092, .041), d=(.112, .046, .020), r=.40, w=.5), 'wood_cn': dict(c=(.260, .122, .046), d=(.118, .046, .016), r=.40, w=.75), 'wood_uk': dict(c=(.235, .108, .044), d=(.105, .042, .016), r=.44, w=.65), 'wood_it': dict(c=(.225, .115, .052), d=(.100, .045, .018), r=.44, w=.6),
    'wood_us': dict(c=(.185, .086, .036), d=(.074, .030, .012), r=.40, w=.6), 'wood_jp': dict(c=(.300, .148, .054), d=(.150, .062, .021), r=.34, w=.6), 'wood_fi': dict(c=(.275, .134, .054), d=(.136, .056, .020), r=.38, w=.55), 'wood_su': dict(c=(.225, .082, .029), d=(.108, .034, .012), r=.33, w=.65), 'wood_dp': dict(c=(.205, .083, .032), d=(.092, .034, .013), r=.40, w=1.0), 'wood_dark': dict(c=(.120, .056, .026), d=(.050, .021, .010), r=.42, w=.6), 'wood_raw': dict(c=(.42, .28, .155), d=(.28, .165, .080), r=.68, w=.2),
}
STAMP = {}; SEED = [0, 0, 0]; SIZE = dict.fromkeys(('l35', 'tt33', 'm1911', 'nambu', 'faust', 'mines', 'throwables', 'throws45', 'throws46', 'throws47', 'throws48', 'p38', 'p35', 'm34', 'c96', 'enfield2'), 1024); SCALE = {}
def paint(m, name, scale=1.0, local=False):
    up = name.endswith('_v'); name = name[:-2] if up else name  # _v: a pistol grip, its grain runs down the grip and not across it
    metal_, wood_ = name in M2, name in W2
    if not (metal_ or wood_): return first(m, name, scale, local)
    d = (M2 if metal_ else W2)[name]; b = NB(m); g = b.n('NewGeometry'); P = g.outputs['Position']; N = g.outputs['Normal']; true = b.n('Mapping', None, Vector=P, Scale=(1 / scale,) * 3, Rotation=(1.93 if up else 0, 0, 0)).outputs[0]; mp = b.n('Mapping', None, Vector=true, Location=SEED).outputs[0]; sub = lambda a, c: b.m('SUBTRACT', a, c); mul = lambda a, c: b.m('MULTIPLY', a, c); add = lambda a, c: b.m('ADD', a, c); inv = lambda a: sub(1.0, a)
    ao = b.n('AmbientOcclusion', {'samples': 12, 'only_local': local}, Distance=.030 * scale).outputs[1]; near = b.n('AmbientOcclusion', {'samples': 10, 'only_local': local}, Distance=.0055 * scale).outputs[1]; fine = b.n('Bevel', {'samples': 6}, Radius=.0008 * scale); wide = b.n('Bevel', {'samples': 8}, Radius=.0030 * scale); dot = lambda q: b.n('VectorMath', {'operation': 'DOT_PRODUCT'}, i0=q, i1=N).outputs[1]
    n1 = b.noise(mp, 55, 4); n2 = b.noise(mp, 420, 3); n3 = b.noise(mp, 13, 3); smear = b.noise(mp, 42, 3, dist=1.6); out = b.step(near, .60, .86); e1 = mul(b.step(inv(dot(fine)), .010, .12), out); e2 = mul(b.step(inv(dot(wide)), .004, .09), b.step(ao, .40, .75)); grime = mul(inv(b.step(near, .25, .80)), b.step(add(mul(n1, .6), mul(n2, .4)), .38, .58)); occ = b.step(ao, 0.0, .9); H = 0.0
    def lines(turn, freq, lo, hi, long=.022): q = b.n('Mapping', None, Vector=mp, Rotation=(0, 0, turn)).outputs[0]; return b.step(b.noise(q, freq, 2, scale=(1, long, 1), dist=.35), lo, hi)
    if metal_:
        scr = add(mul(lines(0, 330, .665, .70), .7), add(mul(lines(.65, 260, .69, .72), .8), mul(lines(-1.1, 240, .70, .73), .7))); turned = b.noise(mp, 1500, 2, scale=(.02, 1, .02)); worn = mul(e1, b.step(add(mul(n1, .7), mul(n2, .45)), .60 - .28 * d['w'], .86 - .24 * d['w'])); rub = mul(e2, b.step(n3, .40, .62)); patch = b.step(add(mul(n3, .7), mul(n1, .3)), .46, .66)
        c = d['c']; col = b.mix(mul(patch, d.get('patch', .55)), c, tuple(x * 1.38 + .008 for x in c)); col = b.mix(mul(b.step(smear, .40, .72), d.get('smear', .35)), col, tuple(x * .74 for x in c)); col = b.mix(mul(b.step(add(mul(n3, .55), mul(n1, .45)), .50, .66), .55 * d['age']), col, tuple(p * .45 + q for p, q in zip(c, (.075, .044, .026)))); col = b.mix(mul(rub, .34 * d['w']), col, d['bare']); col = b.mix(mul(scr, .20 * d['w'] + .05), col, d['bare']); col = b.mix(mul(worn, .92), col, d['bare']); rust = mul(grime, b.step(n2, .50, .60)); col = b.mix(mul(grime, .72), col, (.030, .023, .017)); col = b.mix(mul(rust, .40), col, (.105, .048, .022))
        metal = inv(mul(grime, .72)); rough = add(d['r'], add(add(mul(sub(n1, .5), .26), mul(sub(b.step(smear, .35, .70), .5), .17)), add(mul(sub(turned, .5), .10), sub(mul(grime, .42), add(mul(rub, .10), mul(worn, .10)))))); H = add(add(mul(n2, .07), mul(turned, .07)), add(mul(scr, -.16), mul(grime, .10))); bump = .20
    else:
        # year rings of a real plank: thin shells round a heart that lies outside the stock, bent a little by the growth
        xyz = b.n('SeparateXYZ', None, Vector=true).outputs; w1 = b.noise(mp, 6, 2, scale=(1, .30, 1)); w2 = b.noise(mp, 21, 2, scale=(1, .22, 1)); X = add(add(xyz[0], .058), mul(sub(w1, .5), .050)); Z = add(add(xyz[2], .034), mul(sub(w2, .5), .012)); rr = b.m('SQRT', add(mul(X, X), mul(Z, Z))); t = b.m('FRACT', mul(rr, 210)); late = mul(b.step(t, .25, .86), inv(b.step(t, .90, 1.0)))
        fib = b.noise(mp, 1000, 3, scale=(1, .012, 1)); streak = b.noise(mp, 150, 3, scale=(1, .020, 1)); pore = mul(b.step(b.noise(mp, 760, 2, scale=(1, .030, 1)), .60, .68), add(.45, mul(late, .55))); flame = b.noise(mp, 34, 2, scale=(.6, 1, .6)); worn = mul(e1, b.step(n1, .40, .62)); rub = mul(e2, b.step(n3, .42, .62)); dent = b.step(b.noise(mp, 33, 2, .7), .655, .70); scr = add(lines(.5, 210, .705, .73), lines(-.8, 190, .71, .735))
        c, k = d['c'], d['d']; col = b.mix(add(mul(late, .30), add(mul(fib, .30), mul(streak, .32))), c, k); col = b.mix(1.0, col, b.mix(flame, (.93, .92, .91), (1.07, 1.08, 1.09)), 'MULTIPLY'); col = b.mix(mul(b.step(n3, .45, .75), .32), col, tuple(x * .62 for x in k)); col = b.mix(mul(pore, .62), col, tuple(x * .34 for x in k)); col = b.mix(mul(dent, .35), col, tuple(x * .55 for x in k)); col = b.mix(mul(rub, .30), col, tuple(min(.6, x * 1.55 + .03) for x in c)); col = b.mix(mul(scr, .22), col, tuple(min(.6, x * 1.5 + .03) for x in c)); col = b.mix(mul(worn, .55), col, tuple(min(.7, x * 1.75 + .05) for x in c)); col = b.mix(mul(inv(b.step(near, .30, .92)), .72), col, (.014, .009, .006))
        metal = 0.0; rough = add(add(d['r'], mul(pore, .26)), add(add(mul(sub(n1, .5), .24), mul(sub(b.step(smear, .35, .70), .5), .14)), add(mul(worn, .20), sub(mul(dent, .10), mul(rub, .07))))); H = sub(sub(mul(fib, .10), mul(pore, .42)), add(mul(dent, .75), mul(scr, .25))); bump = .34
    for s in STAMP.get('all', []) if metal_ else []:
        rel = b.n('VectorMath', {'operation': 'SUBTRACT'}, i0=P, i1=s['c']).outputs[0]; dt = lambda v: b.n('VectorMath', {'operation': 'DOT_PRODUCT'}, i0=rel, i1=tuple(v)).outputs[1]; img = b.n('TexImage', {'extension': 'CLIP', 'image': bpy.data.images.load(s['file'], check_existing=True)}, Vector=b.n('CombineXYZ', None, i0=add(mul(dt(s['u']), 1000 / s['w']), .5), i1=add(mul(dt(s['v']), 1000 / s['h']), .5))); face = b.step(b.n('VectorMath', {'operation': 'DOT_PRODUCT'}, i0=N, i1=tuple(s['n'])).outputs[1], .55, .75); depth = inv(b.step(b.m('ABSOLUTE', dt(s['n'])), .008, .010)); k = mul(mul(b.n('SeparateColor', None, i0=img.outputs[0]).outputs[0], mul(face, depth)), s['deep']); H = add(H, mul(k, -4.0)); col = b.mix(b.m('MULTIPLY', k, 1.5, 0, True), col, (.012, .010, .009)); rough = add(rough, mul(k, .30)); metal = b.m('SUBTRACT', metal, mul(k, .6), 0, True)
    q = add(.62, mul(occ, .38)); col = b.mix(1.0, col, b.n('CombineColor', None, i0=q, i1=q, i2=q), 'MULTIPLY'); fine, col = pressed(b, fine, col); nrm = b.n('Bump', None, Strength=bump, Distance=.0006 * scale, Height=H, Normal=fine); em = b.n('Emission'); b.n('OutputMaterial', None, Surface=em); orm = b.n('CombineColor', None, i0=occ, i1=b.m('MAXIMUM', b.m('MINIMUM', rough, 1.0), .16), i2=metal); lk = b.t.links
    def use(what):
        if what in ('normal', 'preview'):
            p = b.t.nodes.get('pp') or b.n('BsdfPrincipled', {'name': 'pp'}); lk.new(nrm.outputs[0], p.inputs['Normal']); lk.new(p.outputs[0], b.t.nodes['Material Output'].inputs[0])
            if what == 'preview': b.set(p, 'Base Color', col); b.set(p, 'Roughness', rough); b.set(p, 'Metallic', metal)
        else: lk.new(col if what == 'color' else orm.outputs[0], em.inputs[0]); lk.new(em.outputs[0], b.t.nodes['Material Output'].inputs[0])
    return use
gunkit.paint = paint
def place(obs, l):
    """Find the steel the letters stand on: the free place nearest to the wanted one that is flat enough for all of them."""
    sc = bpy.context.scene; hid = [o for n, o in obs.items() if n in ('clip', 'round', 'mag', 'bolt', 'sling')]
    for o in hid: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); taken = []
    for s in l:
        top = s['where'] == 'top'; n = {'top': V((0, 0, 1)), 'left': V((-1, 0, 0)), 'right': V((1, 0, 0))}[s['where']]; u = V((1, 0, 0)) if top else V((0, n.x, 0)); v = n.cross(u); W, H = s['w'] / 1000, s['h'] / 1000; best = None; memo = {}
        def hit(a, c):
            q = (round(a * 1000), round(c * 1000))
            if q not in memo:
                o = V((q[0] / 1000, q[1] / 1000, .5)) if top else V((n.x * .5, q[0] / 1000, q[1] / 1000)); ok, at, nn, i, ob, _ = sc.ray_cast(dg, o, -n); m = ob.material_slots[ob.data.polygons[i].material_index].material.name.split('.')[0].split('_loc')[0] if ok and ob.name in obs and i < len(ob.data.polygons) else ''; memo[q] = (at.dot(n), nn.dot(n), ob.name, at[:]) if m in M2 else None
            return memo[q]
        tol, slope = (.0042, .55) if top else (.0007, .97)
        for size in (1, .8, .62):
            w, h = W * size + .001, H * size + .001; mid = [(0, y / 1000) for y in range(-60, 321, 2)] if top else [(y / 1000, z / 1000) for y in range(-240, 321, 4) for z in range(-90, 131, 2)]
            for a, c in sorted(mid, key=lambda q: abs(q[1] - s['y']) if top else math.hypot(q[0] - s['y'], 2 * (q[1] - s['z']))):
                if any(abs(a - t[0]) < (w + t[2]) / 2 and abs(c - t[1]) < (h + t[3]) / 2 for t in taken if t[4] == s['where']): continue
                m = hit(a, c)
                if not m or m[1] < slope: continue
                ks = [hit(a + i * w / 2, c + j * h / 2) for i in (-1, -.66, -.33, 0, .33, .66, 1) for j in (-1, -.5, 0, .5, 1)]
                if all(k and k[2] == m[2] and abs(k[0] - m[0]) < tol and k[1] > slope for k in ks): best = m; break
            if best: break
        if not best: print('  STAMP finds no place', s['lines']); continue
        taken.append((a, c, w, h, s['where'])); s.update(c=best[3], u=u[:], v=v[:], n=n[:], w=s['w'] * size, h=s['h'] * size); STAMP.setdefault('all', []).append(s); print('  stamp', s['lines'][0], 'on', best[2], [round(q, 3) for q in best[3]], size)
    for o in hid: o.hide_viewport = False
    bpy.context.view_layer.update()
if __name__ == '__main__':
    k = sys.argv[sys.argv.index('--') + 1]; import guns44, guns47, guns48, guns  # their own paints
    gunkit.RELIEF[0] = guns.RELIEFS.get(k)
    import zlib; q = zlib.crc32(k.encode()); SEED[:] = [(q >> i & 255) * .013 for i in (0, 8, 16)]; g = Gun(k, SIZE.get(k, 2048), scale=SCALE.get(k, 1.0)); bpy.ops.wm.open_mainfile(filepath=os.path.join(PREV, k + '.blend')); g.obs = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and not re.search('glass|liquid', o.name) and o.material_slots}; g.weight = {n: 1.0 for n in g.obs}; g.marks = [o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.startswith('m_')]; g.extra = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in g.obs]; print(k, list(g.obs), [e.name for e in g.extra], len(g.marks))
    bpy.context.view_layer.update(); f = os.path.join(PREV, 'stamps.json'); place(g.obs, json.load(open(f)).get(k, []) if os.path.exists(f) else [])
    for m in list(bpy.data.materials): m.name = m.name  # recipes are filled in again under the same names
    if LOOK:
        for o in g.meshes():
            for sl in o.material_slots:
                nm = sl.material.name.split('.')[0]; m = bpy.data.materials.get('L_' + nm) or bpy.data.materials.new('L_' + nm)
                if not m.get('done'): paint(m, nm)('preview'); m['done'] = 1
                sl.material = m
        for o in g.meshes(): o.hide_render = o.name in ('clip', 'round')
        for i, q in enumerate(STAMP.get('all', [])): c, n = V(q['c']), V(q['n']); shot(os.path.join(PREV, f'f2_{k}_s{i}.png'), c + n * .16 - V(q['v']) * .05, c, (640, 420), 50, samples=12, sky=.9, sun=3.5, sunrot=(50, 0, -50))
        if 'stamps' in sys.argv: sys.exit()
        sc = bpy.context.scene; bb = [o.matrix_world @ V(c) for o in g.meshes() for c in o.bound_box]; y1 = max(p.y for p in bb)
        for i, (loc, to, lens, res) in enumerate([((-.22, -.16, .20), (0, .06, 0), 40, (1400, 800)), ((-.42, .02, .10), (0, .05, -.02), 50, (1400, 800))]): shot(os.path.join(PREV, f'f2_{k}_{i}.png'), loc, to, res, lens, samples=40, sky=.9, sun=3.5, sunrot=(50, 0, -50))
        sys.exit()
    g.name = 'new_' + k; g.only_ = ('orm',) if 'orm' in sys.argv else None; g.bake(local=tuple(n for n in g.obs if n in ('bolt', 'clip', 'round', 'mag'))); only(g.meshes() + g.marks + g.extra); bpy.ops.export_scene.gltf(filepath=os.path.join(PREV if g.only_ else NEW, k + '.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_materials='NONE', export_extras=True, export_vertex_color='NONE'); print('wrote', k)
