"""Pose studies in millimetres. Place versioned sculpture meshes using rigid transforms only."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import interp1d

out=Path(sys.argv[1])

def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def arm(points,j,name,side):
    B=np.array(j['basis'])
    sign=1 if side=='L' else -1
    # Rotate the cross sections along a continuous bent centre line.
    book=name=='bishop' and side=='L'
    T=np.array([[0,-sign,0],[0,0,-1],[1,0,0.]])
    if book:
        T=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
    start=j['start']
    x,y,z=((points-j['center'])@B).T
    tip={'bishop':16.8,'rook':19.4,'knight':14.9,'king':25.2}[name]
    arc={'bishop':9.4,'rook':11.,'knight':8.2,'king':15.}[name]
    w=np.linspace(0,arc,251)
    axis=np.cross(B[:,2],T[:,2])
    axis/=np.linalg.norm(axis)
    a=np.arccos(B[:,2]@T[:,2])
    turning=Rotation.from_rotvec(w[:,None]*axis*a/arc)
    path=cumulative_trapezoid(turning.apply(B[:,2]),w,axis=0,initial=0)
    twist=Rotation.from_matrix(T@(turning[-1].as_matrix()@B).T).as_rotvec()
    def map_points(u):
        t=(u-start)*(tip-2)/(-start-2)
        t=np.where(u>-2,tip+u,t)
        run=np.clip(t,0,arc)
        p=interp1d(w,path,axis=0)(run)+np.maximum(0,t-arc)[:,None]*T[:,2]+np.minimum(0,t)[:,None]*B[:,2]
        return t,run,p
    root=np.array(j['center'])+B[:,2]*start
    t,run,p=map_points(z)
    tilt=Rotation.from_rotvec(run[:,None]*axis*a/arc)
    roll=Rotation.from_rotvec(smooth(t/(tip-1.7))[:,None]*(T.T@twist)*sign)
    local=roll.apply(np.c_[x,y,z*0])
    v=root+p+tilt.apply(local@B.T)
    wrist=root+path[-1]+(tip-arc)*T[:,2]
    if name=='knight' and side=='L':
        u=smooth(t/(tip-3))
        v=Rotation.from_euler('y',-.187*u[:,None]).apply(v-wrist)+wrist
        v[:,0]+=1.1*u
        wrist[0]+=1.1
    return v,wrist,T

def prop(name,side,wrist,scales,magic):
    from riding import SCALE
    key={'king':'sword','rook':'sword','bishop':'crozier','knight':'spear'}[name]
    if side=='L':key='book' if name=='bishop' else 'shield'
    k=name+'_'+key
    d=np.load(out/'masters'/(k+'.npz'))
    offset=wrist.copy()*(SCALE if name=='knight' else 1)
    rotation=np.eye(3)
    if name=='knight' and key=='shield':
        rotation=Rotation.from_euler('y',-.187).as_matrix()
    if key=='book':
        _,sy,sz=scales
        offset+=[-.06,-5.51*sz,8.55+1.91*sy]
        if magic:
            rotation=Rotation.from_euler('z',.46).as_matrix()
            offset=wrist+[0,-5,16]-d['v'].mean(0)@rotation.T
    if magic and key=='crozier':offset[2]+=19.75
    return k,dict(v=d['v']@rotation.T+offset,f=d['f'],rotation=rotation,offset=offset)

def build(label):
    magic=label=='magic'
    name='bishop' if magic else label
    n=name+('_rider' if name=='knight' else '_body')
    data=dict(np.load(out/('magic-raw.npz' if magic else n+'-figure.npz')))
    v=data['v'].astype(float)
    robe=np.load(out.parent/'m3b-r2'/(n+'-fabric.npz'))['v'].astype(float)
    joints=json.loads((out/('magic-joints.json' if magic else n+'-joints.json')).read_text())
    scale=1.
    shift=np.zeros(3)
    if name=='knight':
        from riding import mount,SCALE
        scale=SCALE
        shift=mount(v,robe,data)
    objects={}
    if name=='king':
        cape=np.load(out.parent/'m3b-r5c/king_cloak-clean.npz')['v'].copy()
        x,y,z=cape.T
        cape[:,2]+=3.25*smooth((9-abs(x+19))/5)*smooth((6-y)/5)*smooth((9-abs(z-76))/6)
        objects['cape']=dict(v=cape)
    for side,j in joints.items():
        if name=='king' and side=='L':
            continue
        ids=data[side+'arm']
        v[ids],wrist,T=arm(v[ids],j,name,side)
        sleeve=dict(np.load(out/(n+'-sleeve'+side+'.npz')))
        sleeve['v']=arm(sleeve['v'],j,name,side)[0]*scale+shift
        objects['sleeve'+side]=sleeve
        k,d=prop(name,side,wrist,j['scales'],magic)
        d['offset']+=shift
        d['v']+=shift
        objects[k]=d
        print(label,k,d['v'].min(0),d['v'].max(0),flush=True)
    data['v']=v*scale+shift
    objects['figure']=data
    if name=='knight':
        objects['fabric']=dict(v=robe*scale+shift)
    for key,d in objects.items():
        np.savez(out/(label+'_'+key+'.npz'),**d)
if __name__=='__main__':
    for name in sys.argv[2:]:
        build(name)
