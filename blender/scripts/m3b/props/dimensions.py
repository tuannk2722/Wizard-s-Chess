"""Visual scale of the piece ornaments against their own neutral figure."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,mesh_data,write_json,inspect_mesh
from scene import shot
out=Path(sys.argv[-1])
(out/'views').mkdir(exist_ok=True)
report={}
for piece in ['bishop','king','rook','knight']:
    body=piece+('_rider' if piece=='knight' else '_body')
    v=np.load(out.parent/'m3b-r4'/(body+'-figure.npz'))['v']
    height=float(np.ptp(v[:,2]))
    items=dict(bishop=['book','crozier'],king=['scabbard','sheathed','sword'],
               rook=['shield','sword'],knight=['shield','spear'])
    for item in items[piece]:
        key=piece+'_'+item
        folder=out.parent/({'shield':'m3b-r7','scabbard':'m3b-r2'}.get(item,'m3b/rest'))
        obs=open_blend(folder/(key+'.blend'))
        v=np.vstack([mesh_data(obj)['v'] for obj in obs])
        span=np.ptp(v,axis=0)
        report[key]=dict(body_mm=height,extent=span.tolist(),ratio=float(max(span)/height),
            file=(folder/(key+'.blend')).relative_to(out.parent).as_posix())
        print(key,report[key],flush=True)
        if piece=='bishop':
            obj,=obs
            data=mesh_data(obj)
            np.savez(out/(key+'.npz'),**data)
            report[key]['mesh']=inspect_mesh(obj.data)
            shot(out,key,(v.min(0)+v.max(0))*.5,(.4,-1,.28),float(max(span)*1.22),neutral=True)
        write_json(out/'dimensions.json',report)
