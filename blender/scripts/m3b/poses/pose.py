"""Pose studies in millimetres. Inputs are immutable, all deltas stay in the study."""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import interp1d

out=Path(sys.argv[1])
r7=out.parent/'m3b-r7'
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
    return v,wrist,T

def prop(name,side,wrist,T,scales,magic=False):
    sx,sy,sz=scales
    L=side=='L'
    if L and name in ('rook','knight'):
        k=name+'_shield'
        f=np.load(r7/(k+'.npz'))['f']
        v=np.load(r7/(k+'-saved.npy')).astype(float)
        rook=name=='rook'
        cx,cy,cz=(-11.82,3.96,1.45) if rook else (-9.95,3.15,.2)
        x,y,z=v.T
        u=x-cx
        dz=z-cz
        w=smooth((y-(.35 if rook else -.35))/1.45)*smooth((6.5-abs(dz))/2.25)*smooth((3.55-abs(u))/1.25)
        x+=w*(u*((.61 if rook else .54)-1))
        y+=w*(.22*(dz/4)**2 if rook else .79*(dz/4)**2-.02*dz-.26*(y-cy))
        y-=(.19 if rook else .6)*smooth((x+7)/1.5)*smooth((y+1)/4)*smooth((7-abs(dz))/3)
        center=[cx+4.98*sz,cy-3.03*sy,cz]
        v=(v-center)@np.array([[0,1,0],[-1,0,0],[0,0,1.]])+wrist
        return k,v,f
    if L and name=='king':
        return None
    k={'king':'king_sword','rook':'rook_sword','knight':'knight_spear','bishop':'bishop_book' if L else 'bishop_crozier'}[name]
    data=np.load((out.parent/'m3b-r9' if name=='bishop' else out)/(k+'.npz'))
    v=data['v'].astype(float)
    if L:
        v+=wrist+np.array([-.06,-5.51*sz,8.55+1.91*sy])
    else:
        # Adapt the ornamental geometry to the hand profile of each statue.
        origin={'bishop':13.75,'rook':3.,'king':.55,'knight':-5.}[name]
        z=v[:,2].copy()
        sel=abs(z-origin)<.45
        v[:,:2]-=(v[sel,:2].min(0)+v[sel,:2].max(0))*.5
        v[:,2]-=origin
        if name=='king':
            v[:,2]+=np.clip(v[:,2],-2.65,2.65)*1.69
        if name=='rook':
            v[:,2]+=np.clip(v[:,2],-3.4,3.4)*.49
        r=np.hypot(v[:,0],v[:,1])
        amount=smooth((6.5-abs(v[:,2]))/2)
        if name=='bishop':
            # Both studies share one continuous profile and differ only in elevation.
            offset=v[:,2]+9.875
            amount=smooth((24.-abs(offset))/9.)
            r=r/(1+.012*np.sin(.21*offset))
            if magic:
                v[:,2]+=19.75
        v[:,:2]*=1+amount[:,None]*(1.6*np.array([sy,sz])/np.maximum(r[:,None],.8)-1)
        v+=wrist+np.array([3.43*sy,-4.95*sz,0])
    return k,v,data['f']

def build(label):
    magic=label=='magic'
    name='bishop' if magic else label
    n=name+('_rider' if name=='knight' else '_body')
    data=dict(np.load(out/('magic-raw.npz' if magic else n+'-figure.npz')))
    v=data['v'].astype(float)
    robe=np.load(out.parent/'m3b-r2'/(n+'-fabric.npz'))['v'].astype(float)
    joints=json.loads((out/(n+'-joints.json')).read_text())
    shift=np.zeros(3)
    if name=='knight':
        from riding import mount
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
        sleeve['v']=arm(sleeve['v'],j,name,side)[0]+shift
        objects['sleeve'+side]=sleeve
        k,p,f=prop(name,side,wrist,T,j['scales'],magic)
        if magic and side=='L':
            p=(p-p.mean(0))@Rotation.from_euler('z',.46).as_matrix().T+wrist+[0,-5,16]
        objects[k]=dict(v=p+shift,f=f)
        print(name,side,wrist+shift,k,p.min(0)+shift,p.max(0)+shift,flush=True)
    data['v']=v+shift
    objects['figure']=data
    if name=='knight':
        objects['fabric']=dict(v=robe+shift)
    for key,d in objects.items():
        np.savez(out/(label+'_'+key+'.npz'),**d)
if __name__=='__main__':
    for name in sys.argv[2:]:
        build(name)
