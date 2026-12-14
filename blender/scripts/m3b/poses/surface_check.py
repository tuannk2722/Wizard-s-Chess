"""Inspect changed surfaces, rigid registration and fit. Inputs and output in mm."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import bvh,out
from surface import intersect
prior=out.parent/'m3b-r9d'

def check(k):
    p='masters/'+k+'.npz'
    a=np.load(out/p)
    ref=np.load(prior/p)
    v,f=a['v'],a['f']
    old=ref['v']
    assert np.array_equal(f,ref['f'])
    changed=(abs(v-old)>1e-8).any(1)
    roi=changed.copy()
    for i in range(2):roi[f[roi[f].any(1)]]=True
    tri=f[roi[f].any(1)]
    hit=intersect(v,tri)
    row=dict(self_pairs=len(hit),changed=int(changed.sum()))
    if len(hit):
        q=v[tri[np.array(hit)[:,0]]].mean(1)
        print(k,len(hit),q.min(0),q.max(0),flush=True)
        np.save(out/'logs'/(k+'-hit.npy'),tri[np.array(hit)])
    if '_' in k:
        n=k.split('_')[0]
        obj=np.load(out/(n+'_'+k+'.npz'))
        basis=obj['rotation']
        delta=obj['offset']
        assert np.max(abs(v@basis.T+delta-obj['v']))<1e-6
        assert abs(np.linalg.det(basis)-1)<1e-7
        if k.endswith('shield'):
            s=np.load(out/(n+'_sleeveL.npz'))
            w=(s['v']-delta)@basis
            cloth=bvh(w,s['f'])
            rook=n=='rook'
            for phase,pts in [('before',old),('after',v)]:
                mask=(pts[:,0]>1)&(abs(pts[:,2])<6)
                panel=bvh(pts,f[mask[f].any(1)])
                gaps=[]
                for y in np.linspace(2.1 if rook else 2.3,8.7 if rook else 6.3,36):
                    q=w[abs(w[:,1]-y)<.25]
                    z=(q[:,2].min()+q[:,2].max())*.5
                    scan=[]
                    for level in z+np.linspace(-1.3,1.3,43):
                        start=(0,y,level)
                        skin=cloth.ray_cast(start,(1,0,0))[3]
                        back=panel.ray_cast(start,(1,0,0))[3]
                        if skin and back:scan.append(back-skin)
                    gaps.append(min(scan))
                row[phase]=np.round(np.percentile(gaps,[0,50,95,100]),4).tolist()
    print(k,row,flush=True)
    (out/(k+'-validation.json')).write_text(json.dumps(row,indent=2))

for key in sys.argv[sys.argv.index('--')+2:]:check(key)
