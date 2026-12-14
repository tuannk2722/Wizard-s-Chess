"""Link original shoulder openings, tailored inner arms and individual hands."""
from pathlib import Path
import sys
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from sections import names,coordinates,boundary,landmarks,settings
from palm import palm

# Section centers on the oblique shoulder-wrist axis, radii at biceps/elbow/forearm.
muscle={
 'king_body':([[-.61,1.13],[-1.45,1.14],[-1.94,1.21],[-1.57,1.05],[-.88,.39]],3.05,2.54,2.76),
 'queen_body':([[-.08,2.01],[-.21,1.94],[.05,1.94],[.18,1.5],[.07,.98]],2.99,2.32,2.6),
 'bishop_body':([[-1.28,-.71],[-1.32,-.63],[-1.18,-.52],[-.89,-.32],[-.14,.01]],2.42,2.18,2.42),
 'rook_body':([[-1.1,.11],[-1.23,.24],[-1.32,.34],[-.77,.38],[.07,.34]],3.26,2.85,3.04),
 'knight_rider':([[-1.04,1.15],[-1.45,1.55],[-1.45,1.55],[-1.14,1.29],[-.63,.8]],2.01,1.84,2.04),
}


def signed(xy):
    return np.sum(xy[:,0]*np.roll(xy[:,1],-1)-xy[:,1]*np.roll(xy[:,0],-1))


def sequence(xy):
    delta=np.linalg.norm(xy-np.roll(xy,1,axis=0),axis=1)
    return np.cumsum(np.r_[0.,delta[1:],delta[0]])/delta.sum()


def bridge(a,b,ta=None,tb=None):
    if ta is None:
        assert len(a)==len(b)
        aa,bb=np.roll(a,-1),np.roll(b,-1)
        return np.vstack([np.column_stack((a,aa,b)),np.column_stack((aa,bb,b))])
    faces=[]
    i=j=0
    while i<len(a) or j<len(b):
        u,w=a[i%len(a)],b[j%len(b)]
        if j==len(b) or (i<len(a) and ta[i+1]<=tb[j+1]):
            i+=1
            faces.append([u,a[i%len(a)],w])
        else:
            j+=1
            faces.append([u,b[j%len(b)],w])
    return np.array(faces,np.int32)


def flange(root,inner,outer_xy,inner_xy):
    """Triangulate a concave seam annulus without cutting across its folds."""
    # Cut open along the radial line nearest positive X.
    ids=np.r_[root,root[:1],inner[:1],inner[:0:-1],inner[:1]]
    xy=np.vstack([outer_xy,outer_xy[:1],inner_xy[:1],inner_xy[:0:-1],inner_xy[:1]])
    direction=np.sign(signed(outer_xy))
    result=[]
    while len(ids)>3:
        left=np.roll(xy,1,axis=0)-xy
        right=np.roll(xy,-1,axis=0)-xy
        cosine=(left*right).sum(1)/(np.linalg.norm(left,axis=1)*np.linalg.norm(right,axis=1))
        turn=direction*(left[:,1]*right[:,0]-left[:,0]*right[:,1])
        for j in np.argsort(np.where(turn>0,-cosine,2)):
            a,b,c=xy[[j-1,j,(j+1)%len(ids)]]
            def orient(u,v,w):
                x,y=v-u
                return direction*(x*(w[...,1]-u[1])-y*(w[...,0]-u[0]))
            if orient(a,b,c)<1e-10:
                continue
            if np.any((orient(a,b,xy)>1e-11)&(orient(b,c,xy)>1e-11)&(orient(c,a,xy)>1e-11)):
                continue
            result.append(ids[[j-1,j,(j+1)%len(ids)]])
            xy=np.delete(xy,j,0)
            ids=np.delete(ids,j)
            break
        else:
            raise ValueError('Invalid shoulder annulus')
    result.append(ids)
    return np.array(result)


class Build:
    def __init__(self,data):
        self.blocks=[data['v']]
        self.faces=[data['f']]
        self.tags=[data['tag']]
        self.size=len(self.blocks[0])

    def vertices(self,p):
        start=self.size
        self.size+=len(p)
        self.blocks.append(p)
        return np.arange(start,self.size,dtype=np.int32)

    def add(self,f,tag):
        self.faces.append(f)
        self.tags.append(np.full(len(f),tag,np.int8))


def aligned(ring,xy,center):
    ang=np.arctan2(xy[:,1]-center[1],xy[:,0]-center[0])
    return np.roll(ring,-np.argmin(abs(ang)))


def limb(out,n,side,data,build,hand):
    index=1 if side=='L' else 2
    v=data['v']
    p,q,start,end,m,B,W,flip=coordinates(out,n,side,v)
    sleeve=data['f'][data['tag']==index]
    edges=boundary(sleeve)
    root,cuff=sorted(edges,key=lambda e:p[e,2].mean())
    assert set(root)==set(data[side+'0']) and set(cuff)==set(data[side+'1'])
    xyz=lambda a:(a@m.T+W)*flip
    if n in ('queen_body','bishop_body'):
        p[root,2]=start
        v[root]=xyz(p[root])
    # Continue the distal cloth towards the opening, then curl its edge inwards.
    local=q[cuff]
    center=(local[:,:2].min(0)+local[:,:2].max(0))/2
    previous=cuff[::-1]
    extent={'king_body':.54,'queen_body':.81,'bishop_body':.49,'rook_body':.52,'knight_rider':.24}[n]
    for dz,shrink in [(extent*.8,.003),(extent,.017),(extent*.98,.044),(extent*.87,.067)]:
        arm=local.copy()
        arm[:,:2]+=shrink*(center-local[:,:2])
        arm[:,2]+=dz
        nxt=build.vertices((arm[::-1]@B.T+W)*flip)
        build.add(bridge(previous,nxt),index)
        previous=nxt
    lip=previous
    verts,faces,paths,basis,origin,scales=hand
    wrist,=boundary(faces)
    centers,bicep,elbow,fore=muscle[n]
    root=aligned(root,p[root,:2],centers[0])
    sign=np.sign(signed(p[root,:2]))
    if np.sign(signed(verts[wrist,:2]))!=sign:
        faces=faces[:,::-1]
        wrist=wrist[::-1]
    wrist=aligned(wrist,verts[wrist,:2],origin[:2])
    h=build.vertices(xyz(verts))
    build.add(h[faces],index+2)
    z_end=verts[wrist,2].mean()
    # Front-to-back and lateral diameters are allowed to vary independently.
    z_elbow=((landmarks(out,n,side)[1]-W)@m)[2]
    mid=np.clip((z_elbow-start)/(z_end-start),.235,.51)
    t=[0,mid*.48,mid,mid+.37*(1-mid),.86,1]
    curve=PchipInterpolator(t,centers+[origin[:2]])
    radial=PchipInterpolator(t,[bicep*.96,bicep,elbow,fore,fore*.815,2.03*scales[0]])
    # Keep an exact common seam. Taper rapidly at first, then follow the
    # measured centre of the sleeve down to the wrist.
    a=p[root]
    t0=sequence(a[:,:2])
    w=verts[wrist]
    t1=sequence(w[:,:2])
    k=112
    ts=np.linspace(0,1,k+1)
    angles=ts[:-1]*np.pi*2*sign
    circ=np.column_stack((np.cos(angles),np.sin(angles)))
    target=np.column_stack([np.interp(ts[:-1],t1,np.r_[c,c[0]]) for c in w[:,:2].T])-origin[:2]
    previous=root
    for j,tau in enumerate(np.linspace(.012,.983,58)):
        z=start+tau*(z_end-start)
        c=curve(tau)
        r=radial(tau)
        shape=circ*r*np.array([1.065,.93])
        fraction=np.clip((tau-.61)/.39,0,1)
        fraction=fraction**2*(3-2*fraction)
        xy=c+(1-fraction)*shape+fraction*target
        ring=build.vertices(xyz(np.column_stack((xy,np.full(k,z)))))
        if j==0 and n in ('queen_body','bishop_body'):
            build.add(flange(root,ring,a[:,:2],xy),index+2)
        else:
            build.add(bridge(previous,ring,t0,ts) if not j else bridge(previous,ring),index+2)
        previous=ring
    build.add(bridge(previous,h[wrist],ts,t1),index+2)
    return dict(root=root,lip=lip,hand=h,paths=xyz(paths),wrist=h[wrist],start=float(start),
                center=xyz(origin),basis=(flip[:,None]*m@basis),scales=scales,
                frame=flip[:,None]*m,W=W*flip,elbow=xyz(np.r_[curve(mid),z_elbow]))


def save(out,n,poses=None):
    data=dict(np.load(out/(n+'-cut.npz')))
    b=Build(data)
    info={}
    hand=None if poses else palm(n)
    for side in 'LR':
        if poses:
            hand=palm(n,poses.get(side))
        info[side]=limb(out,n,side,data,b,hand)
    v,f,tag=np.vstack(b.blocks),np.vstack(b.faces),np.hstack(b.tags)
    extra=len(f)-len(data['f'])
    mat=np.r_[data['group'],np.where(tag[-extra:]>2,4,5)].astype(np.int32)
    src=np.r_[data['src'],np.full(extra,-1,np.int32)]
    uv=data['uv']
    raw=np.load(out.parent/'m3b-r3'/(n+'-figure.npz'))
    for kind,idx in [('figure',0),('sleeveL',1),('sleeveR',2)]:
        keep=((tag==0)|(tag>2)) if not idx else tag==idx
        ids,inv=np.unique(f[keep].ravel(),return_inverse=True)
        remap=np.full(len(v),-1,np.int32)
        remap[ids]=np.arange(len(ids))
        meta={}
        if idx:
            meta['waist']=remap[info['LR'[idx-1]]['root']]
        if not idx:
            meta.update(waist=remap[raw['waist']],edit=remap[raw['edit']])
        for j,side in enumerate('LR',1):
            if idx and idx!=j:
                continue
            for key in ('root','lip') if idx else ('root','hand','wrist'):
                meta[side+key]=remap[info[side][key]]
            if not idx:
                meta[side+'arm']=remap[np.unique(f[tag==j+2])]
        assert all((a>=0).all() for a in meta.values())
        coords=uv
        if uv.size:
            coords=np.vstack((uv[keep[:len(uv)]],np.zeros((keep[len(uv):].sum(),3,2),'f')))
        print(n,kind,len(ids),keep.sum(),flush=True)
        np.savez(out/(n+'-'+kind+'.npz'),v=v[ids].astype('f'),f=inv.reshape(-1,3).astype(np.int32),
                 group=mat[keep],src=src[keep],uv=coords.astype('f'),prior=ids,**meta)
    detail={side:{k:np.asarray(val).tolist() for k,val in row.items()
                  if k not in ('root','lip','hand','wrist')} for side,row in info.items()}
    (out/(n+'-joints.json')).write_text(json.dumps(detail,indent=2))


if __name__=='__main__':
    for name in sys.argv[2:] or names:
        save(Path(sys.argv[1]),name)
