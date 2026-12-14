"""Compare the local surface changes and check for folds on each moved patch."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out,bvh
from surface import intersect
prior=out.parent/'m3b-r9c'
report={}
for n in (['rook','knight','king'] if sys.argv[-1]=='all' else [sys.argv[-1]]):
    k=n+('_sword' if n=='king' else '_shield')
    d=np.load(out/'masters'/(k+'.npz'))
    v,f=d['v'],d['f']
    raw=np.load(prior/'masters'/(k+'.npz'))['v']
    changed=(raw!=v).any(1)
    patch=changed.copy()
    for _ in range(2):patch[f[patch[f].any(1)]]=True
    tri=f[patch[f].any(1)]
    hits=intersect(v,tri)
    row=report[n]=dict(moved=int(changed.sum()),self=len(hits))
    if hits:
        print('prior',len(intersect(raw,tri)),flush=True)
        q=v[tri[np.array(hits)[:,0]]].reshape(-1,3)
        print(n,'self',q.min(0),q.max(0),flush=True)
        np.save(out/'logs'/(n+'-hits.npy'),tri[np.array(hits)])
    if n!='king':
        data=np.load(out/(n+'_figure.npz'))
        obj=np.load(out/(n+'_'+k+'.npz'))
        q=(data['v'][data['Lhand']]-obj['offset'])@obj['rotation']
        for key,a in [('old',raw),('new',v)]:
            tree=bvh(a,f[(abs(a[f,2])<8).all(1)])
            low,high=(3.7,4.8) if n=='rook' else (2.25,3.0)
            row[key]=[round(min(tree.find_nearest(p)[3] for p in q[use]),4)
                for use in [q[:,2]<-low+.17,q[:,2]>high,abs(q[:,2])<low]]
    print(n,row,flush=True)
    (out/'fit.json').write_text(json.dumps(report,indent=2))
