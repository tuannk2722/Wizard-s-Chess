"""Fair the flanks under the detachable textile, preserving unaffected landmarks."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from blanket import ease
from proportions import shape
from tack import recess

def finish(out):
    data=np.load(out/'horse-closed.npz')
    v=shape(recess(data['v']))
    f=data['f']
    rim=np.isin(data['source'],np.load(out/'cut.npz')['ring'])
    x,y,z=v.T
    dist=cKDTree(v[rim]).query(v,distance_upper_bound=6)[0]
    weight=ease((6-dist)/4)*ease((z-11)/4)*ease((43-z)/5)
    # Do not detach the support point at the withers.
    weight*=ease((abs(x)-2)/3)
    support=1-ease((z-33)/3)*ease((8-abs(x))/2.4)*ease((11-abs(y-3))/4)
    weight*=support
    ids=np.flatnonzero(weight>0)
    keep=np.unique(f[(weight[f]>0).any(1)])
    t=f[(weight[f]>0).any(1)]
    a,b=t.ravel(),t[:,[1,2,0]].ravel()
    mat=coo_matrix((np.ones(len(a)),(np.searchsorted(keep,a),np.searchsorted(keep,b))),
                   shape=(len(keep),len(keep))).tocsr()
    mat=diags(1/np.asarray(mat.sum(1)).ravel())@mat
    p=v[keep].copy()
    # Smooth beyond the fade first to avoid pinching at the border.
    alpha=.45
    for _ in range(310):
        p+=alpha*(mat@p-p)
    # Roll in the covered side, tapering into the chest and haunch.
    v[keep]+=weight[keep,None]*(p-v[keep])
    x,y,z=v.T
    x*=1-.064*support*ease((39-z)/6)*ease((z-10)/6)*ease((y+18)/6)*ease((16-y)/4)*ease(abs(x)/5)
    for _ in range(28):
        p=v[keep]
        v[keep]+=.44*weight[keep,None]*(mat@p-p)
    # Relax the small raised remnants where the heavy hem used to join the thigh.
    side=ease((abs(x)-2.2)/2.1)
    region=side*ease((z-11)/4)*ease((38-z)/4)*ease((16-abs(y))/2)
    region*=np.maximum(ease((y-4.5)/4),ease((-y-4)/3)*ease((26-z)/5))
    region*=ease((5-dist)/3)
    active=region[keep]>0
    sub=mat[active]
    p=v[keep].copy()
    idx=np.flatnonzero(active)
    beta=.6*region[keep[idx],None]
    for _ in range(1200):
        p[idx]+=beta*(sub@p-p[idx])
    v[keep]=p
    print('local vertices',len(ids))
    haunch=ease((v[keep,1]-5)/4)*weight[keep]
    for _ in range(330):
        p=v[keep]
        v[keep]+=.48*haunch[:,None]*(mat@p-p)
    np.save(out/'flanks.npy',v)

if __name__=='__main__':
    finish(Path(sys.argv[-1]))
