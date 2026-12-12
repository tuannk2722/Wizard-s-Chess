"""Freeze geometry for the two ornamental chess props in world millimetres."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,mesh_data,inspect_mesh,write_json,read_json
pairs={'rook_shield':'rook_body','knight_shield':'knight_rider'}

if __name__=='__main__':
    out=Path(sys.argv[-1])
    result={}
    for name in pairs:
        obj,=open_blend(out.parent/'m3b'/'rest'/(name+'.blend'))
        data=mesh_data(obj)
        v=data['v']
        result[name]=inspect_mesh(obj.data)
        print(name,result[name],v.min(0),v.max(0),flush=True)
        np.savez(out/(name+'.npz'),**data)
    write_json(out/'before.json',result)
