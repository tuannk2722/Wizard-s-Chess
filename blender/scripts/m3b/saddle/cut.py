"""Split a working copy at an inferred seat/withers seam. Units mm."""
from pathlib import Path
import sys
import numpy as np

def bed(x,y):
    return (37.26 + .019*(y-3)**2 - .044*x*x + .105*np.maximum(y-8,0)**2
            + .218*np.maximum(-y-.3,0)**2 + .88*np.maximum(abs(x)-8.45,0)**2)

def split(v,f,bed=bed):
    d=v[:,2]-bed(*v[:,:2].T)
    flag=d[f]>0
    cross=f[flag.any(1)&~flag.all(1)]
    extra=[]
    lut={}
    parts=[[],[]]
    edges={}
    for tri in cross.tolist():
        face=[[],[]]
        for a,b in zip(tri,tri[1:]+tri[:1]):
            side=int(d[a]>0)
            face[side].append(a)
            if side!=int(d[b]>0):
                k=min(a,b),max(a,b)
                if k not in lut:
                    lut[k]=len(v)+len(extra)
                    lo,hi=(a,b) if d[a]<0 else (b,a)
                    p,q=v[lo],v[hi]
                    for _ in range(22):
                        mid=(p+q)*.5
                        if mid[2]>bed(*mid[:2]):
                            q=mid
                        else:
                            p=mid
                    extra.append((p+q)*.5)
                for patch in face:
                    patch.append(lut[k])
        for i,p in enumerate(face):
            parts[i].extend((p[0],p[j],p[j+1]) for j in range(1,len(p)-1))
        for a,b in zip(face[0],face[0][1:]+face[0][:1]):
            if min(a,b)>=len(v):edges[a]=b
    ring=[next(iter(edges))]
    while edges[ring[-1]]!=ring[0]:
        ring.append(edges[ring[-1]])
        assert len(ring)<=len(extra)
    print('seam',len(ring),len(extra),flush=True)
    assert len(ring)==len(extra)
    vv=np.vstack((v,extra))
    ff=[np.vstack((f[(flag==i).all(1)],parts[i])) for i in range(2)]
    return vv,ff,np.array(ring)

if __name__=='__main__':
    out=Path(sys.argv[-1])
    raw=np.load(out/'horse.npz')
    v,f,ring=split(raw['v'].astype(float),raw['f'])
    print(v[ring].min(0),v[ring].max(0))
    np.savez(out/'cut.npz',v=v,horse=f[0],seat=f[1],ring=ring)
