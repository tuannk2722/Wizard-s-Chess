"""Independent placement envelopes for the approved decorative shields and clothing."""
import sys
from pathlib import Path
import numpy as np
sys.path[:0]=[str(Path(__file__).parent.parent/k) for k in ['mantles','saddle']]
from capture import read_json,write_json,mesh_data,open_blend
from surface import bvh
from proportions import assets

out=Path(sys.argv[-1])
r7=out.parent/'m3b-r7'
report={}
for piece in ['rook','knight']:
    key=piece+'_shield'
    a=np.load(r7/(key+'.npz'))
    v=np.load(r7/(key+'-saved.npy')).astype(float)
    data=np.load(r7/(key+'-gauge.npz'))
    f=a['f']
    # Move the entire R7 test fixture as a rigid unit, without positioning a rider.
    wrist=np.array([-6.3,.74,1.55] if piece=='rook' else [-5.65,.73,-.16])
    anchor=np.array([25.,-5.,41.] if piece=='rook' else [19.,-6.,40.])
    def place(q):
        x,y,z=(q-wrist).T
        return np.c_[-y,x,z]+anchor
    q=place(v)
    hand=place(data['v'])
    if piece=='knight':
        obstacles=dict(assets(out.parent/'m3b-r6d'))
    else:
        obstacles={}
        for obj in open_blend(out.parent/'m3b-r4/rook_body.blend'):
            if obj.name.endswith('.fabric'):
                cloth=mesh_data(obj)
                obstacles['fabric']=cloth['v'],cloth['f']
    checks={}
    for n,(w,t) in obstacles.items():
        if w[:,0].max()<0:
            continue
        tree=bvh(w,t)
        for label,points,faces in [('ornament',q,f),('sleeve',hand,data['f'])]:
            counts=[]
            for d in range(-4,13):
                low=float(w[:,0].max())-d
                ids=np.flatnonzero(points[:,0]<low+.001)
                if not len(ids):
                    counts.append(0)
                    continue
                tri=faces[(points[:,0]<low+.001)[faces].any(1)]
                counts.append(len(tree.overlap(bvh(points+[d,0,0],tri))))
            checks[n+'-'+label]=counts
        del tree
    report[piece]=dict(anchor=anchor.tolist(),offset=list(range(-4,13)),hits=checks,
                       clear=[d-4 for d in range(17) if all(row[d]==0 for row in checks.values())])
    print(piece,report[piece],flush=True)
    write_json(out/'clearance.json',report)
v=np.load(out.parent/'m3b-r5c/king_cloak-clean.npz')['v']
span=read_json(out/'dimensions.json')['king_scabbard']['extent']
# Conservative projected silhouette only. No attachment or pose inferred.
z=read_json(out.parent/'m3b-r3/king_body-profile.json')['seam']
p=v[(v[:,2]>=z-span[2])&(v[:,2]<=z)]
report['king']=dict(center_height=z-span[2]/2,cloak_x=[float(p[:,0].min()),float(p[:,0].max())],
                    half_width=span[0]/2,projection_only=True)
write_json(out/'clearance.json',report)
