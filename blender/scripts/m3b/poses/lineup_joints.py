"""Sample small relative joint offsets against stationary textile surfaces."""
import sys,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).parent))
from test import out,bvh
base=out.parent
report={}
for n in 'king queen bishop rook knight'.split():
    folder=base/('m3b-r4' if n in ('king','queen') else 'm3b-r9c')
    name=n+('_rider' if n=='knight' else '_body')
    data=np.load(folder/(name+'-figure.npz'))
    v=data['v']
    scale=.82 if n=='knight' else 1.
    rest=np.load(out/'logs'/(n+'-rest.npy'))/scale
    knees=json.loads((base/'m3b-r2'/(name+'-stance.json')).read_text())
    arms=json.loads((folder/(name+'-joints.json')).read_text())
    row=report[n]={}
    def sweep(label,points,origin,axis,mesh):
        tree=bvh(mesh['v'],mesh['f'])
        q=points[::max(1,len(points)//800)]
        hits=[]
        for deg in [5,10,15]:
            mat=np.array(Matrix.Rotation(np.deg2rad(deg),3,Vector(axis)))
            delta=(q-origin)@(mat-np.eye(3)).T
            hits.append(sum(tree.ray_cast(p,d,float(np.linalg.norm(d)))[0] is not None for p,d in zip(q,delta)))
        row[label]=[len(q),*hits]
    for side,sg in [('L',1),('R',-1)]:
        knee=np.array(knees[str(sg)]['knee'])
        leg=rest[(rest[:,2]<knee[2]-2)&(rest[:,0]*sg>0)]
        sweep(side+'knee',leg,knee,[1,0,0],np.load(base/'m3b-r2'/(name+'-fabric.npz')))
        elbow=np.array(arms[side]['elbow'])
        direction=v[data[side+'wrist']].mean(0)-elbow
        from mathutils.kdtree import KDTree
        fore=v[data[side+'arm']]
        t=(fore-elbow)@direction/(direction@direction)
        region=fore[(t>.15)&(t<.95)]
        roi=rest[((rest>=region.min(0)-.01)&(rest<=region.max(0)+.01)).all(1)]
        tree=KDTree(len(roi))
        for i,pt in enumerate(roi):tree.insert(pt,i)
        tree.balance()
        mapped=[tree.find(pt) for pt in region]
        arm=roi[[j for _,j,d in mapped if d<.001]]
        assert len(arm)>100
        sweep(side+'elbow',arm,elbow,np.cross(direction,[0,-1,0]),np.load(folder/(name+'-sleeve'+side+'.npz')))
    print(n,row,flush=True)
    (out/'joints.json').write_text(json.dumps(report,indent=2))
