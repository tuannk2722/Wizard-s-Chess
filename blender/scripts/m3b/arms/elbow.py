"""Disposable curved-axis elbow probe. Never writes geometry or changes a scene."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'garments'))
from source import read_json,write_json
from check import tree


def bend(points,frame,elbow,angle):
    x,y,z=((points-elbow)@frame).T
    # The rider's shoulder seam is just over 1 mm proximal to the elbow marker.
    # Start slightly beyond the seam, preserving both coincident rings.
    u=z+.9
    width=5.2
    a=np.deg2rad(angle)
    r=width/a
    tilt=np.clip(u/width,0,1)*a
    delta=u-np.clip(u,0,width)
    c,t=np.cos(tilt),np.sin(tilt)
    q=np.column_stack([r+(x-r)*c+delta*t,y,(r-x)*t+delta*c-.9])
    return q@frame.T+elbow


def self_count(obj,f):
    return sum(i<j and not set(f[i])&set(f[j]) for i,j in obj.overlap(obj))


def probe(folder,side):
    n='knight_rider'
    d=dict(np.load(folder/(n+'-figure.npz')))
    s=read_json(folder/(n+'-joints.json'))[side]
    cloth=dict(np.load(folder/(n+'-sleeve'+side+'.npz')))
    frame=np.array(s['frame'])
    E=np.array(s['elbow'])
    v,f=d['v'].astype(float),d['f']
    arm=d[side+'arm']
    mask=np.zeros(len(v),bool)
    mask[arm]=True
    moving=mask[f].all(1)
    body=f[~moving & (v[f,0].mean(1)*(1 if side=='L' else -1)>2)]
    fixed=tree(v,body)
    fa=f[moving]
    ring=d[side+'root']
    mapping=dict(zip(cloth[side+'root'],ring))
    skirt=dict(np.load(folder.parent/'m3b-r2'/(n+'-fabric.npz')))
    hem=tree(skirt['v'],skirt['f'])
    result=[]
    for angle in (30,45,50,55,60):
        w=bend(cloth['v'],frame,E,angle)
        moved=v.copy()
        moved[arm]=bend(v[arm],frame,E,angle)
        assert np.max(abs(moved[ring]-v[ring]))<1.e-5
        t=cloth['f']
        A,B=tree(moved,fa),tree(w,t)
        def overlap(obj,tri):
            return sum(not set(tri[i])&{mapping.get(k,-1) for k in t[j]} for i,j in obj.overlap(B))
        check=dict(degrees=angle,arm_sleeve=overlap(A,fa),sleeve_body=overlap(fixed,body),
                   arm_body=sum(not set(fa[i])&set(body[j]) for i,j in A.overlap(fixed)),
                   self_sleeve=self_count(B,t),self_arm=self_count(A,fa),
                   skirt=len(hem.overlap(A))+len(hem.overlap(B)))
        print(side,check,flush=True)
        result.append(check)
    return result


if __name__=='__main__':
    folder=Path(sys.argv[-1])
    write_json(folder/'elbow.json',{side:probe(folder,side) for side in 'LR'})
