"""Rear ornament shaping and rigid, temporary R4 sleeve/hand probes."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from freeze import pairs,read_json,write_json
from surface import bvh,intersect

# X slices through both arches, Z centre, wrist location, Y lifts.
settings={
    'rook_shield':((-12,-1),1.45,(-6.3,.74,1.55),(5.25,6.95)),
    'knight_shield':((-10,-1),.2,(-5.65,.73,-.16),(3.2,5.8)),
}

def ease(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

# Each frozen source has one inverted triangle in an otherwise flat patch.
# Slide its corners in the tangent plane, retaining relief depth.
folds={'rook_shield':([606091,605662,606090],1),'knight_shield':([79636,79628,57585],2)}

def relax(name,v,f):
    ids,axis=folds[name]
    assert np.any((f==ids).all(1))
    patch=f[np.isin(f,ids).any(1)]
    before=v[ids].copy()
    v[ids]=[v[np.unique(patch[(patch==i).any(1)])].mean(0) for i in ids]
    v[ids,axis]=before[:,axis]
    assert np.linalg.norm(v[ids]-before,axis=1).max()<.032
    p,q,r=v[patch].transpose(1,0,2)
    normals=np.cross(q-p,r-p)[:,axis]
    assert np.all(normals*np.median(normals)>0)

def sculpt(name,v,f):
    rook=name=='rook_shield'
    _,mid,_,lift=settings[name]
    x,y,z=v.T
    d=abs(z-mid)
    # Stop at the back land, with a smooth transition into each attachment.
    # The two islands are separated by a recessed strip.
    w=ease((y+(5.1 if rook else 4.25))/(1.95 if rook else 2.15))
    w*=ease(((7.65 if rook else 6.7)-d)/(2.8 if rook else 3.2))
    w*=ease((x+(15 if rook else 12.8))/.66)*ease(((4.12 if rook else 3.06)-x)/.62)
    result=v.copy()
    height=np.where(x<(-7 if rook else -6),*lift)
    result[:,1]+=w*(height-(.47 if rook else .18)*(d/5)**4)
    if rook:
        result[:,2]+=.125*(z-mid)*w
    relax(name,result,f)
    return result

def probe(out,name):
    folder=out.parent/'m3b-r4'
    body=pairs[name]
    j=read_json(folder/(body+'-joints.json'))['L']
    verts,faces=[],[]
    for suffix in ['figure','sleeveL']:
        data=np.load(folder/(body+'-'+suffix+'.npz'))
        w=(data['v']-j['center'])@np.array(j['frame'])
        mask=w[:,2]>=-12
        if suffix=='figure':
            mask&=np.isin(np.arange(len(w)),data['Larm'])
        f=data['f']
        f=f[mask[f].all(1)]
        ids,t=np.unique(f.ravel(),return_inverse=True)
        faces.append(t.reshape(-1,3)+sum(map(len,verts)))
        verts.append(w[ids])
    a,b,c=np.vstack(verts).T
    v=np.c_[-c,-b,-a] if name=='rook_shield' else np.c_[-c,-a,b]
    if name=='rook_shield':
        theta=-.13
        co,si=np.cos(theta),np.sin(theta)
        v=v@np.array([[co,0,si],[0,1,0],[-si,0,co]])
    return v+settings[name][2],np.vstack(faces)

def check(v,f,p,t,steps):
    area=(v[:,2]>-10)&(v[:,2]<13)&(v[:,1]>-6.9)
    tree=bvh(v,f[area[f].any(1)])
    result=[]
    for offset in steps:
        q=p+[offset,0,0]
        hits=tree.overlap(bvh(q,t))
        if hits:
            pts=q[t[np.array(hits)[:,1]]].reshape(-1,3)
            print(offset,len(hits),pts[::max(len(pts)//6,1)].round(2).tolist(),flush=True)
        result.append([float(offset),len(hits)])
    return result

if __name__=='__main__':
    out=Path(sys.argv[-1])
    for name in pairs:
        a=np.load(out/(name+'.npz'))
        v,f=sculpt(name,a['v'],a['f']),a['f']
        p,t=probe(out,name)
        print(name,check(v,f,p,t,[0,1,2,3,5,10,17,21]),flush=True)
