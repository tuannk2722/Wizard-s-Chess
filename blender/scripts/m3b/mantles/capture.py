"""Read M3B rest cloth and all four R4 body surfaces in shared millimetres."""
from pathlib import Path
import sys
import numpy as np
import bpy,bmesh
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'garments'))
from source import open_blend,triangles,world_vertices,read_json,write_json
pairs={'king_cloak':'king_body','bishop_cope':'bishop_body'}


def mesh_data(obj):
    mesh=obj.data
    uv=np.empty((len(mesh.loops),2),'f') if mesh.uv_layers else np.empty(0)
    if uv.size:
        mesh.uv_layers.active.uv.foreach_get('vector',uv.ravel())
    return dict(v=world_vertices(obj)*1000,f=triangles(mesh),uv=uv)


def inspect_mesh(mesh):
    bm=bmesh.new()
    bm.from_mesh(mesh)
    stats=dict(vertices=len(bm.verts),faces=len(bm.faces),boundary=sum(e.is_boundary for e in bm.edges),
               invalid=sum(not e.is_manifold and not e.is_boundary for e in bm.edges),
               winding=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
               uv_layers=len(mesh.uv_layers),materials=[m.name for m in mesh.materials])
    bm.free()
    return stats


if __name__=='__main__':
    out=Path(sys.argv[-1])
    report={}
    for n,body in pairs.items():
        obj,=open_blend(out.parent/'m3b'/'rest'/(n+'.blend'))
        data=mesh_data(obj)
        report[n]=inspect_mesh(obj.data)
        print(n,obj.name,report[n],data['v'].min(0),data['v'].max(0),flush=True)
        np.savez(out/(n+'-rest.npz'),**data)
        parts=open_blend(out.parent/'m3b-r4'/(body+'.blend'))
        assert len(parts)==4
        for part in parts:
            data=mesh_data(part)
            np.savez(out/(part.name+'.npz'),**data)
    write_json(out/'rest.json',report)
