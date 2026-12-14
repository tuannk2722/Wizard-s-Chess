"""Check the end surfaces of the suspended leather copies."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out,bvh,pair

def part(n):
    a=np.load(out/'masters'/(n+'.npz'))
    return a['v'],a['f']

seat=part('seat')
st=bvh(*seat)
result={}
for side in 'LR':
    strap=part('strap'+side)
    frame=part('frame'+side)
    rows=strap[0].reshape(-1,8,3)
    def gap(r,tree):
        q=r.mean(0)
        return round(min(tree.find_nearest(q+t*(p-q))[3] for p in r for t in np.linspace(0,1,17)),5)
    row=dict(top_mm=gap(rows[-1],st),foot_mm=gap(rows[0],bvh(*frame)),join=pair(strap,frame))
    for n,path in [('before',out.parent/'m3b-r9d'),('after',out)]:
        c=np.load(path/'masters'/('strap'+side+'.npz'))['v'].reshape(-1,8,3).mean(1)
        d=np.diff(c,axis=0)
        axis=d/np.linalg.norm(d,axis=1)[:,None]
        row[n]=dict(turn=float(np.degrees(np.arccos((axis[1:]*axis[:-1]).sum(1))).max()),
                    ratio=float(np.linalg.norm(d,axis=1).sum()/np.linalg.norm(c[-1]-c[0])))
    if '--fit' in sys.argv:
        low,high=0.,.3
        ref=rows.copy()
        for _ in range(14):
            trial=(low+high)*.5
            rows[-1,:,0]=ref[-1,:,0]-np.sign(ref[-1,:,0])*trial
            if pair(strap,seat):high=trial
            else:low=trial
        print(side,'limit',low,flush=True)
    result[side]=row
    print(side,row,flush=True)
(out/'tension.json').write_text(json.dumps(result,indent=2))
