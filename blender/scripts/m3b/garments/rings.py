"""Trace the actual intersection loops of neutral triangle meshes."""
import sys
from pathlib import Path

import numpy as np


def cuts(v,f,z):
    p = v[:,2] < z
    a,b,c = p[f].T
    t = f[(a!=b)|(b!=c)]
    i,j = np.where(p[t]!=p[np.roll(t,-1,axis=1)])
    u,w = t[i,j],t[i,(j+1)%3]
    u,w = np.minimum(u,w),np.maximum(u,w)
    part = ((z-v[u,2].astype(float))/(v[w,2]-v[u,2]))[:,None]
    xy = v[u,:2] + part*(v[w,:2]-v[u,:2])
    key = u.astype(np.int64)*len(v)+w
    pair = np.argsort(key)
    twins = np.empty_like(pair)
    twins[pair] = pair[np.arange(len(key))^1]
    assert (key==key[twins]).all()
    used = set()
    rings = []
    for n in range(0,len(key),2):
        if n in used:
            continue
        seq = []
        while n not in used:
            used.update((n,n^1))
            seq.append(n)
            n = twins[n^1]
        rings.append(xy[seq])
    return sorted(rings,key=lambda p: -np.ptp(p,axis=0).prod())


def weld(v,f):
    _,idx,inv = np.unique(v,axis=0,return_index=True,return_inverse=True)
    return v[idx],inv.reshape(-1)[f].astype(np.int32)


if __name__ == "__main__":
    out = Path(sys.argv[-1])
    for name,heights in dict(queen_body=[4,5,6,7,10,26,45,52,56,60,63],
                            king_body=[4,6,7,8,9,10,12,15,30,50,55,60,65,67,69],
                            bishop_body=[3,4,5,6,7,8,9,10,15,24,35,40,43,45,47],
                            rook_body=[5,6,7,8,9,10,11,12,13,16,24,36,46,53,55],
                            knight_rider=[4,7,10,11,12,13,14,15,16,17,20,25,33,39,41,43]).items():
        data = np.load(out/(name+"-raw.npz"))
        v,f = weld(data["v"],data["f"])
        print(name,len(v),flush=True)
        lo,hi = v[f,2].min(1),v[f,2].max(1)
        for z in heights:
            rings = cuts(v,f[(lo<z+.001)&(hi>=z+.001)],z+.001)
            print(z,len(rings),' '.join(str(np.round(np.r_[p.min(0),p.max(0)],1).tolist()) for p in rings[:3]))
