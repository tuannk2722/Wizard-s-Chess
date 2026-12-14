"""Quantify the pose against the R9c saddle without changing the saddle."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out,bvh
prior=out.parent/'m3b-r9c'
a=np.load(out/'masters/seat.npz')
tree=bvh(a['v'],a['f'])
original=np.load(prior/'knight_rider-figure.npz')['v']
report={}
for label,base in [('before',prior),('after',out)]:
    v=np.load(base/'knight_figure.npz')['v']
    row={}
    for key,z0,z1 in [('thigh',21.5,29),('knee',16,21.5),('calf',8,16),('pelvis',29,36)]:
        q=v[(original[:,2]>=z0)&(original[:,2]<z1)]
        row[key]=[round(min(tree.find_nearest(p)[3] for p in q[sg*q[:,0]>0]),4) for sg in [-1,1]]
    report[label]=row
    print(label,row,flush=True)
d=json.loads((out/'leg.json').read_text())
for key,sg in [('frameL',1),('frameR',-1)]:
    p='masters/'+key+'.npz'
    delta=np.array(d['translation'])*[sg,1,1]
    assert np.max(abs(np.load(out/p)['v']-np.load(prior/p)['v']-delta))<1e-6
    sel=(original[:,2]<4.4)&(sg*original[:,0]>0)
    assert np.max(abs(v[sel]-np.load(prior/'knight_figure.npz')['v'][sel]-delta))<1e-6
(out/'seat-gap.json').write_text(json.dumps(report,indent=2))
