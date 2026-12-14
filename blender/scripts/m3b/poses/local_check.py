from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import pair,out
from riding import assets
from surface import intersect
report={}
def self_check(name,v,f):
    hits=intersect(v,f)
    report[name]=len(hits)
    if hits:
        p=v[f[np.array(hits)[:,0]]].reshape(-1,3)
        print(name,len(hits),p.min(0),p.max(0),flush=True)
data=np.load(out/'knight_figure.npz')
v,f=data['v'],data['f']
self_check('legs',v,f[(v[f,2]<48.5).all(1)])
self_check('skirt',np.load(out/'knight_fabric.npz')['v'],np.load(out.parent/'m3b-r2/knight_rider-fabric.npz')['f'])
parts=dict(assets(out))
for k in ['frameL','frameR']:
    for n in ['horse','seat']:
        report[k+'-'+n]=pair(parts[k],parts[n])
report['horse-seat']=pair(parts['horse'],parts['seat'])
print(report,flush=True)
(out/'local.json').write_text(json.dumps(report,indent=2))
