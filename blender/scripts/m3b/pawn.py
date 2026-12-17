"""Repair the R12 pawn from the consolidated master. Run with Blender CLI."""
import hashlib
import json
from pathlib import Path

import bmesh
import bpy
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[3]
folder = root / 'assets/processed/m3b-final'
out = root / 'validation/latest/m3b-pawn'
out.mkdir(parents=True, exist_ok=True)
original = folder / 'originals/pawn_body.blend'
source = original if original.exists() else folder / 'rest-masters/pawn_body.blend'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(bm):
    bm.normal_update()
    assert all(v.is_manifold for v in bm.verts)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert len(bm.verts) == 90002 and len(bm.faces) == 180000
    assert all(f.calc_area() > 0 for f in bm.faces)
    bm.verts.ensure_lookup_table()
    seen = {bm.verts[0]}
    stack = list(seen)
    while stack:
        v = stack.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in seen:
                seen.add(w)
                stack.append(w)
    assert len(seen) == len(bm.verts)
    assert bm.calc_volume(signed=True) > 0
    tree = BVHTree.FromBMesh(bm)
    hits = [tree.ray_cast((x/1000, y/1000, -.001), (0, 0, 1))[0]
            for x in range(-17, 18) for y in range(-13, 14)]
    heights = [p.z * 1000 for p in hits if p is not None]
    return dict(rays=len(heights), contact=sum(z < .0001 for z in heights),
                near=sum(z <= .2 for z in heights), intersections=len(tree.overlap(tree)),
                area_mm2=sum(f.calc_area() for f in bm.faces if all(v.co.z == 0 for v in f.verts))*1e6)


raw = digest(source)
assert raw == 'b4b3c1cf8825dc3e8a04e51277f83374d10218c5ca07ad35a35cc9c7b84384e1'
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
obj = bpy.data.objects['pawn_body_01']
bpy.ops.object.select_all(action='DESELECT')
for name in ('pawn_body_01', 'pawn_body_02'):
    bpy.data.objects[name].select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.object.join()
bm = bmesh.new()
bm.from_mesh(obj.data)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0)
before = inspect(bm)
# Keep the rounded rim and blend the contact patch into the original scan.
for v in bm.verts:
    t = min(1, max(0, (v.co.z * 1000 - .42) / .45))
    v.co.z *= t*t*(3-2*t)
# Relax only the faces involved in local scan folds.
bm.faces.ensure_lookup_table()
for _ in range(8):
    tree = BVHTree.FromBMesh(bm)
    folded = {v for pair in tree.overlap(tree) for i in pair for v in bm.faces[i].verts}
    bm.normal_update()
    folded.update(v for f in bm.faces if f.normal.z >= 0 and
                  all(p.co.z == 0 for p in f.verts) for v in f.verts)
    if not folded:
        break
    bmesh.ops.smooth_vert(bm, verts=list(folded), factor=.55, use_axis_x=True,
                          use_axis_y=True, use_axis_z=True)
after = inspect(bm)
print(before, after)
assert all(f.normal.z < 0 for f in bm.faces if all(v.co.z == 0 for v in f.verts))
assert not after['intersections'] and after['area_mm2'] > 300
bm.to_mesh(obj.data)
bm.free()
obj.data.update()
assert len(obj.data.uv_layers) == 1
bpy.context.preferences.filepaths.save_version = 0
blend = out / 'pawn_body.blend'
glb = out / 'pawn.glb'
bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False)
obj = bpy.data.objects['pawn_body_01']
bm = bmesh.new()
bm.from_mesh(obj.data)
assert inspect(bm) == after
bm.free()
assert abs(obj.dimensions.z - .059) < 1e-7
bpy.ops.export_scene.gltf(filepath=str(glb), use_selection=True, export_format='GLB')
dimensions = list(obj.dimensions)
counts = {obj.name: len(obj.data.polygons)}
# glTF duplicates vertices at UV seams. Rejoin exact positions for topology QA.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
mesh, = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bm = bmesh.new()
bm.from_mesh(mesh.data)
bm.transform(mesh.matrix_world)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0)
check = inspect(bm)
bm.free()
print('GLB', check)
assert check == after
assert digest(source) == raw
(out / 'mesh-counts.json').write_text(json.dumps({'pawn': counts}))
(out / 'report.json').write_text(json.dumps(dict(source=raw, blend=digest(blend), glb=digest(glb),
    before=before, after=after, reloaded=check, dimensions=dimensions), indent=2))
