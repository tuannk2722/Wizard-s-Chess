"""R12. Read-only capture of approved world geometry in millimetres."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,world_vertices,triangles
out=Path(sys.argv[-1])
sources=dict(king='r11c',queen='r11c',bishop='r9c',rook='r9e',knight='r9e',pawn='rest')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name,version in sources.items():
    src=out.parent/('m3b-'+version)/(name+'.blend') if version!='rest' else out.parent/'m3b/rest/pawn_body.blend'
    if name == 'pawn':
        repaired = out.parent / 'm3b-pawn/pawn_body.blend'
        if repaired.exists():
            src = repaired
    record=dict(file=src.relative_to(out.parent).as_posix(),before=digest(src),parts={})
    for ob in open_blend(src):
        v=world_vertices(ob)*1000
        f=triangles(ob.data)
        key=ob.name.split('.')[-1]
        assert key not in record['parts']
        np.savez(out/'logs'/f'{name}-{key}.npz',v=v,f=f)
        row=dict(name=ob.name,vertices=len(v),triangles=len(f),uv=len(ob.data.uv_layers),
                 lo=v.min(0).tolist(),hi=v.max(0).tolist(),groups=len(ob.vertex_groups))
        record['parts'][key]=row
        print(name,key,len(f),v.min(0),v.max(0),flush=True)
    record['after']=digest(src)
    assert record['before']==record['after']
    (out/(name+'.json')).write_text(json.dumps(record,indent=2))
