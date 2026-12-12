"""Read rest copies without placing a character on either chair."""
import sys
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,mesh_data,inspect_mesh,write_json,read_json
from surface import bvh
names=['king','queen']

if __name__=='__main__':
    out=Path(sys.argv[-1])
    stats={}
    for name in names:
        chair=name+'_throne'
        objects=open_blend(out.parent/'m3b/rest'/(chair+'.blend'))
        print(chair,[(o.name,len(o.data.polygons)) for o in objects],flush=True)
        obj,=objects
        data=mesh_data(obj)
        v=data['v']
        stats[chair]=inspect_mesh(obj.data)
        print(stats[chair],v.min(0),v.max(0),flush=True)
        print([(i.name,bool(i.packed_file),i.filepath) for i in bpy.data.images][:10],flush=True)
        np.savez(out/(chair+'.npz'),**data)
        tree=bvh(v,data['f'])
        for y in range(-22,22,2):
            print(y,[round(tree.ray_cast((x,y,100),(0,0,-1))[0].z,2) if tree.ray_cast((x,y,100),(0,0,-1))[0] else None for x in [0,8,11,12,13,14,15,16]],flush=True)
        del tree
        for obj in open_blend(out.parent/'m3b-r4'/(name+'_body.blend')):
            if obj.name.endswith('.fabric'):
                print(obj.name,flush=True)
                np.savez(out/(name+'-fabric.npz'),**mesh_data(obj))
    write_json(out/'before.json',stats)
