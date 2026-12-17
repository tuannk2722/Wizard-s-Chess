"""R12. Read-only capture of approved world geometry in millimetres."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,world_vertices,triangles
out=Path(sys.argv[sys.argv.index('--')+1])
import bpy
from mathutils import Vector

source = Path(__file__).resolve().parents[4] / 'assets/processed/m3b-final'
targets = out.parent / 'centered'
targets.mkdir(exist_ok=True)
(out/'logs').mkdir(exist_ok=True)
(out/'views').mkdir(exist_ok=True)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


for name in 'king queen bishop rook knight pawn'.split():
    relative = 'rest-masters/pawn_body.blend' if name == 'pawn' else f'posed-targets/{name}.blend'
    src = source / relative
    record = dict(file=relative, before=digest(src), parts={})
    objects = open_blend(src)
    for ob in objects:
        v=world_vertices(ob)*1000
        f=triangles(ob.data)
        key=ob.name.split('.')[-1]
        assert key not in record['parts']
        np.savez(out/'logs'/f'{name}-{key}.npz',v=v,f=f)
        row=dict(name=ob.name,vertices=len(v),triangles=len(f),uv=len(ob.data.uv_layers),
                 lo=v.min(0).tolist(),hi=v.max(0).tolist(),groups=len(ob.vertex_groups))
        record['parts'][key]=row
        print(name,key,len(f),v.min(0),v.max(0),flush=True)
    parts = record['parts']
    lo = np.min([x['lo'] for x in parts.values()], axis=0)
    hi = np.max([x['hi'] for x in parts.values()], axis=0)
    shift = -(hi+lo)/2
    shift[2] = -lo[2]
    record['shift_mm'] = shift.tolist()
    root = bpy.data.objects.new(name.title()+'Root', None)
    bpy.context.scene.collection.objects.link(root)
    root.empty_display_size = .006
    for ob in objects:
        assert ob.parent is None and not ob.constraints and not ob.modifiers
        ob.parent = root
        ob.location += Vector(shift*.001)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    target = targets / (name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    saved = open_blend(target)
    assert len(saved) == len(parts)
    errors = []
    for ob in saved:
        assert ob.parent.name == name.title()+'Root'
        key = ob.name.split('.')[-1]
        with np.load(out/'logs'/f'{name}-{key}.npz') as original:
            errors.append(float(np.max(abs(world_vertices(ob)*1000-original['v']-shift))))
            assert np.array_equal(triangles(ob.data), original['f'])
        assert len(ob.data.uv_layers) == parts[key]['uv']
        assert len(ob.vertex_groups) == parts[key]['groups']
    record['error_mm'] = max(errors)
    assert max(errors) < .0001
    record['centered_sha256'] = digest(target)
    record['after'] = digest(src)
    assert record['before'] == record['after']
    (out/(name+'.json')).write_text(json.dumps(record,indent=2))
