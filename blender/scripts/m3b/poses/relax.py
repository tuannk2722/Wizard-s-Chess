"""Resolve tiny folds from long, thin triangles in the transferred relief."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out
from surface import intersect

for n in sys.argv[sys.argv.index('--')+2:]:
    key=n+'_shield'
    path=out/'masters'/(key+'.npz')
    d=np.load(path)
    v,f=d['v'],d['f']
    template=v.copy()
    # Restrict relaxation to the strap margins. Never smooth fingers or the sculpted hands.
    q=(abs(v[:,1])<10)&(abs(v[:,2])<10.5)&(v[:,0]<6)
    tri=f[q[f].any(1)]
    edges=np.column_stack([tri.ravel(),tri[:,[1,2,0]].ravel()])
    focus=tri
    for i in range(10):
        hits=intersect(v,focus)
        print(n,i,len(hits),flush=True)
        if not hits:break
        moving=np.zeros(len(v),bool)
        moving[focus[np.asarray(hits)]]=True
        for j in range(3):
            links=edges[moving[edges[:,0]]]
            ids,inv=np.unique(links[:,0],return_inverse=True)
            centroids=np.column_stack([np.bincount(inv,weights=c) for c in v[links[:,1]].T])/np.bincount(inv)[:,None]
            v[ids]+=.34*(centroids-v[ids])
        changed=np.any(v!=template,axis=1)
        for j in range(3):changed[tri[changed[tri].any(1)]]=True
        focus=tri[changed[tri].any(1)]
    assert not hits
    print(n,'changed',np.any(v!=template,axis=1).sum(),np.linalg.norm(v-template,axis=1).max(),flush=True)
    np.savez(path,v=v,f=f)
    path=out/(n+'_'+key+'.npz')
    posed=dict(np.load(path))
    posed['v']=v@posed['rotation'].T+posed['offset']
    np.savez(path,**posed)
