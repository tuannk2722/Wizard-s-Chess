"""Triangulate the inferred underside, pair two surfaces with a small bedding gap."""
import sys
from pathlib import Path
import numpy as np
from mathutils import Vector,geometry
sys.path.insert(0,str(Path(__file__).parent))
from cut import bed
out=Path(sys.argv[-1])
d=np.load(out/'cut.npz')
v=d['v']
ring=d['ring']
edge=v[ring,:2]
if '--drape' in sys.argv:
    import blanket
    table=np.load(out/'chart.npz')
    blanket.angles=table['angles']
    blanket.radii=table['radii']
    bed=blanket.bed
    grid=np.mgrid[-26:26:.185,-16:17:.185].reshape(2,-1).T
else:
    grid=np.mgrid[-10:10:.265,-6:12:.265].reshape(2,-1).T
xy=np.vstack([edge,grid])
points,_,triangles,mapping,_,_=geometry.delaunay_2d_cdt(
    [Vector(q) for q in xy],[],[list(range(len(edge)))],1,1.e-7,True)
print('boundary',len(edge),'total',len(points),'triangles',len(triangles),flush=True)
assert all(len(m)==1 for m in mapping)
ids=np.array([m[0] for m in mapping])
f=ids[np.asarray(triangles)]
print('index',f.min(),f.max(),flush=True)
from mathutils.kdtree import KDTree
tree=KDTree(len(edge))
for i,(x,y) in enumerate(edge):tree.insert((x,y,0),i)
tree.balance()
gap=np.array([tree.find((x,y,0))[2] for x,y in grid])
gap=.05*np.minimum(1,gap/1.2)
indices=np.r_[ring,len(v)+np.arange(len(grid))]
for name,sign in [('horse',1),('seat',-1)]:
    xyz=np.vstack([v,np.c_[grid,bed(*grid.T)-sign*gap]])
    if '--drape' in sys.argv:
        xyz=blanket.wrap(xyz)
    faces=np.vstack([d[name],indices[f[:,::sign]]])
    keep,inv=np.unique(faces.ravel(),return_inverse=True)
    ff=inv.reshape(-1,3)
    i=ff.ravel();j=ff[:,[1,2,0]].ravel()
    key=np.sort(i*len(keep)+j)
    print(name,len(keep),len(ff),np.sum(key!=np.sort(j*len(keep)+i)),flush=True)
    assert np.array_equal(key,np.sort(j*len(keep)+i))
    np.savez(out/(name+'-closed.npz'),v=xyz[keep],f=ff,cap=len(f),source=keep)
