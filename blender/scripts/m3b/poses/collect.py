from pathlib import Path
import sys,numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,mesh_data
out=Path(sys.argv[-1])
for name in ['king_sword','rook_sword','knight_spear']:
    obj,=open_blend(out.parent/'m3b/rest'/(name+'.blend'))
    data=mesh_data(obj)
    np.savez(out/(name+'.npz'),**data)
    print(name,data['v'].min(0),data['v'].max(0),flush=True)
