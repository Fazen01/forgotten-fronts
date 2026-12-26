# Light copies (<name>_far.glb, colours in the corners) of weapons that only exist in guns_new: blender -b -P far.py -- k98k mp40 …
import bpy, sys, os, numpy as np
from math import radians as rad
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = os.path.join(os.environ['TEMP'], 'fh', 'guns')
for k in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R, 'public/assets/guns_new', k + '.glb')); p = next(q for q in (os.path.join(T, f'{a}{k}_color.png') for a in ('new_', '')) if os.path.exists(q)); im = bpy.data.images.load(p); N = im.size[0]; px = np.zeros(N * N * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(N, N, 4)[:, :, :3]; K = 16; sm = px[:N // K * K, :N // K * K].reshape(N // K, K, N // K, K, 3).mean((1, 3))
    c = [o for o in bpy.data.objects if o.type == 'MESH' and not any(o.name.startswith(q) for q in ('clip', 'round', 'spare', 'glass'))]
    for o in c: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m
    for o in bpy.data.objects: o.select_set(o in c)
    bpy.context.view_layer.objects.active = c[0]; bpy.ops.object.join(); o = c[0]; bpy.ops.object.transform_apply(); me = o.data
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); n = sum(len(q.vertices) - 2 for q in me.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 1500 / n); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; me.validate(); me.materials.clear(); L = len(me.loops)
    uv = np.zeros(L * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = np.clip(uv.reshape(-1, 2), 0, .999); M = sm.shape[0]; ij = (uv * M).astype(int); col = np.ones((L, 4), np.float32); col[:, :3] = sm[ij[:, 1], ij[:, 0]]
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', col.ravel())
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.set_sharp_from_angle(angle=rad(50)); o.name = 'far'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(R, 'public/assets/guns', k + '_far.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True)
    print('FAR', k, n, '->', sum(len(q.vertices) - 2 for q in me.polygons), 'mean', col[:, :3].mean(0).round(3))
