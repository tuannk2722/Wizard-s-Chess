"""Check cloth in world millimetres, using welded indices only for diagnostics."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector



def bvh(v,f):
    ids,idx=np.unique(f.ravel(),return_inverse=True)
    return BVHTree.FromPolygons(v[ids].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)


def intersect(v,f):
    # Partition a large self-overlap query to avoid materialising millions of
    # adjacent pairs. Count each non-adjacent pair once at its first common slab.
    h=v[f,2]
    lo=h.min(1)
    hi=h.max(1)
    hits=[]
    breaks=np.linspace(lo.min()-.01,hi.max()+.01,46)
    for a,b in zip(breaks,breaks[1:]):
        ids=np.flatnonzero((lo<b)&(hi>=a))
        if not len(ids):
            continue
        t=f[ids]
        tree=bvh(v,t)
        collisions=tree.overlap(tree)
        if not collisions:
            continue
        ij=np.asarray(collisions,dtype=np.int32)
        del collisions,tree
        p,q=ij[ij[:,0]<ij[:,1]].T
        use=np.maximum(lo[ids[p]],lo[ids[q]])>=a
        for j in range(3):
            use&=np.all(t[p,j,None]!=t[q],axis=1)
        hits.extend(zip(ids[p[use]].tolist(),ids[q[use]].tolist()))
    return hits


def paired(tree,point,direction):
    axis=Vector(direction).normalized()
    first=tree.ray_cast(point,axis)
    if first[0] is None:
        return None
    second=tree.ray_cast(first[0]+axis*.002,axis)
    if second[0] is not None and first[1].dot(second[1])<-.12:
        return (first[0]-second[0]).length


def thickness(tree,v):
    low,high=v.min(0),v.max(0)
    rays=[]
    for x in np.linspace(low[0]*.6,high[0]*.6,39):
        for z in np.linspace(*[low[2]+d*(high[2]-low[2]) for d in (.15,.90)],39):
            h=paired(tree,(x,high[1]+3,z),(0,-1,0))
            if h and h<5:
                rays.append(h)
    return dict(samples=len(rays),y_p10_p50=np.percentile(rays,[10,50]).tolist())
