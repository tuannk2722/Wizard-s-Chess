"""Independent palm bulk sensitivity check, with no finger posing."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from clearance import bvh,pairs,settings,read_json,write_json

out=Path(sys.argv[-1])
r4=out.parent/'m3b-r4'
result={}
for name,body in pairs.items():
    data=np.load(r4/(body+'-figure.npz'))
    j=read_json(r4/(body+'-joints.json'))['L']
    w=(data['v'][data['Lhand']]-j['center'])@np.array(j['frame'])
    depth,height=np.ptp(w[:,:2],axis=0)
    if name=='rook_shield':
        depth,height=height,depth
    # Allow 0.4 mm extra bulk on either side of the palm in depth.
    depth+=.8
    xs,z,_,_=settings[name]
    y=-.91 if name=='rook_shield' else -1.12
    a=np.load(out/(name+'.npz'))
    v=np.load(out/(name+'-saved.npy'))
    f=a['f']
    roi=(abs(v[:,0]-xs[0])<4)&(abs(v[:,2]-z)<8)
    tree=bvh(v,f[roi[f].any(1)])
    count=0
    for radius in np.linspace(.05,1,20):
        for angle in np.arange(180)*np.pi/90:
            start=(xs[0]-3,y+depth*.5*radius*np.cos(angle),z+height*.5*radius*np.sin(angle))
            count+=int(tree.ray_cast(start,(1,0,0),6)[0] is not None)
    result[name]=dict(depth=depth,height=height,x=xs[0],y=y,z=z,rays=3600,hits=count)
    print(name,result[name],flush=True)
write_json(out/'oval.json',result)
