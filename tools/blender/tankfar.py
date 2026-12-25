"""Light versions of the tanks for a distance: blender -b --factory-startup -P tools/blender/tankfar.py"""
import bpy, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'assets', 'tanks'); GOAL = {'hull': 4200, 'turret': 1500}
GOAL.update(body=4600, wheel=260, dual=420, steer=60, glass=99)
for k in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ('t26', 't26_top', 'vickers', 'vickers_top')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(D, k + '.glb'))
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); goal = GOAL.get(o.name, max(60, n * .4)); bpy.context.view_layer.objects.active = o; o.data.materials.clear()
        import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(o.data); b.free()
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, goal / n); bpy.ops.object.modifier_apply(modifier='d'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); w = o.modifiers.new('e', 'EDGE_SPLIT'); w.split_angle = .6; bpy.ops.object.modifier_apply(modifier='e'); print('FAR', k, o.name, n, '->', sum(len(p.vertices) - 2 for p in o.data.polygons))
    bpy.ops.export_scene.gltf(filepath=os.path.join(D, k + '_far.glb'), export_format='GLB', export_materials='NONE', export_yup=True, export_normals=True)
