"""Recheck saved surfaces, including a negative control for the undraped cloak."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from capture_seats import names,bvh,write_json,read_json

out=Path(sys.argv[-1])
result={}
for name in names:
    tree=bvh(np.load(out/(name+'-saved.npy')),np.load(out/(name+'_throne.npz'))['f'])
    metric=read_json(out/(name+'-fit.json'))
    gauge=np.load(out/(name+'-gauge.npz'))
    v=gauge['v']
    z=metric['center'][2]
    rises=[]
    start=read_json(out.parent/'m3b-r3'/(name+'_body-profile.json'))['after']
    for k in np.linspace(0,1,41):
        shift=[0,-15*k*k,(start-z)*k]
        rises.append(len(tree.overlap(bvh(v+shift,gauge['f']))))
    info=dict(rises=rises,feet=[len(tree.overlap(bvh(gauge[s],gauge[s+'f']))) for s in 'LR'])
    if name=='king':
        folder=out.parent/'m3b-r5c'
        cloak=np.load(folder/'king_cloak-clean.npz')['v']
        f=np.load(folder/'king_cloak-rest.npz')['f']
        profile=read_json(out.parent/'m3b-r3/king_body-profile.json')
        dz=z+metric['allowance']-profile['after']
        points=cloak+[0,metric['center'][1],dz]
        hits=tree.overlap(bvh(points,f))
        info['undraped']=dict(hits=len(hits),bottom=float(points[:,2].min()),shift=dz)
    else:
        joints=read_json(out.parent/'m3b-r4/queen_body-joints.json')
        for side in 'LR':
            palm=np.load(out/('palm'+side+'.npz'))
            checks=[len(tree.overlap(bvh(palm['v']+[0,0,h],palm['f']))) for h in np.linspace(6,0,13)]
            # Clearance along an independent, simplified bent middle finger.
            x=metric['hands'][side]['wrist'][0]
            path=np.array(joints[side]['paths'][2])
            length=float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
            ztop=max(tree.ray_cast((x,y,80),(0,0,-1))[0].z for y in np.linspace(14.25,17.75,51))
            r=.78
            first=3.0
            arc=1.85
            y0=14.1
            z0=ztop+r+.11
            d=np.linspace(0,length,161)
            angle=np.clip((d-first)/arc,0,np.pi/2)
            y=y0+np.minimum(d,first)+arc*np.sin(angle)
            h=z0-arc*(1-np.cos(angle))-np.maximum(0,d-first-arc*np.pi/2)
            line=np.column_stack((np.full(len(y),x),y,h))
            gaps=[tree.find_nearest(p)[3]-r for p in line.tolist()]
            info[side]=dict(length=length,radius=r,min_gap=min(gaps),tip=line[-1].tolist(),
                            samples=len(d),sweep=checks)
            np.save(out/('finger'+side+'.npy'),line)
    print(name,info,flush=True)
    result[name]=info
    write_json(out/'contacts.json',result)
    del tree
