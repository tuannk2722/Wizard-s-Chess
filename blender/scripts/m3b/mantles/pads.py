"""Collect sub-tolerance points on both sides of the contact, in mm."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from validate import tree
from capture import pairs
out=Path(sys.argv[-1])
for n,b in pairs.items():
    h=90 if n=='king_cloak' else 66
    a=np.load(out/(b+'.figure.npz'))
    c=np.load(out/(n+'-rest.npz'))
    v=np.load(out/(n+'-seat.npz'))['v']
    w=a['v']
    samples=[]
    for surface,vertices,faces,sign in [(v,w,c['f'],1),(w,v,a['f'],-1)]:
        subset=faces[surface[faces,2].max(1)>h-23]
        obj=tree(surface,subset)
        for p in vertices[(vertices[:,2]>h-21)&(vertices[:,2]<h+8)]:
            q,_,_,d=obj.find_nearest(p,.078)
            if q is not None:
                samples.append([*p,*((np.asarray(q)-p)*sign/d),d])
        del obj
    print(n,len(samples),flush=True)
    np.save(out/(n+'-pads.npy'),np.array(samples))
