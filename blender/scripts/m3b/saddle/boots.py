"""Test the actual lower R4 footwear mesh without modifying or posing the rider."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from fit import tree,write_json,assets,CENTRE,RAISE
out=Path(sys.argv[-1])
data=np.load(out.parent/'m3b-r4'/'knight_rider-figure.npz')
meshes=dict(assets(out))
trees={k:tree(v,f) for k,(v,f) in meshes.items()}
report={}
for side,sign in [('L',1),('R',-1)]:
    v,f=data['v'].astype(float),data['f']
    f=f[((v[:,2]<11)&(v[:,0]*sign>0))[f].all(1)]
    ids,idx=np.unique(f.ravel(),return_inverse=True)
    pts=v[ids]
    pts[:,0]+=sign*(CENTRE-5.55)
    pts[:,2]+=12.85+RAISE
    parts=['horse','seat','frame'+side,'strap'+side]
    history=[]
    for y in np.linspace(6,-3.45,22):
        sample=pts+[0,y,0]
        boot=tree(sample,idx.reshape(-1,3))
        hits=[len(boot.overlap(trees[key])) for key in parts]
        history.append([float(y),*hits])
    foot=trees['frame'+side]
    gaps=[foot.find_nearest(p)[3] for p in sample]
    report[side]=dict(sweep=history,minimum=min(gaps),near=sum(d<.12 for d in gaps),samples=len(ids))
    print(side,np.max(history,axis=0),history[-1],min(gaps),report[side]['near'],flush=True)
    np.savez(out/('boot'+side+'.npz'),v=sample,f=idx.reshape(-1,3))
horse=meshes['horse'][0]
low=horse[horse[:,2]<.15]
report['hooves']=[int(np.sum((low[:,0]*i>0)&(low[:,1]*j>0))) for i in (-1,1) for j in (-1,1)]
print(report['hooves'])
write_json(out/'boots.json',report)
