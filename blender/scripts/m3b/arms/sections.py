"""Measure along each arm in mirrored anatomical coordinates. Units in mm."""
import sys,json
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"garments"))
from rings import cuts

names = ['king_body','queen_body','bishop_body','rook_body','knight_rider']


def unit(x):
    return x/np.linalg.norm(x)


def frame(axis,ref=(0,-1,0)):
    z=unit(axis)
    y=unit(np.cross(z,ref))
    return np.array([np.cross(y,z),y,z]).T


def landmarks(out,n,side):
    a=out.parent/'m3a'
    factor=json.loads((a/'scale-manifest.json').read_text())['assets'][n]['factor_vs_m2_master']
    pts=json.loads((a/'measurements/anatomy.json').read_text())[n]['points']
    return np.array([pts[side+'_'+k]['position_mm'] for k in
                    ('shoulder','elbow','wrist','palm','fingertip')])*factor*np.array([1 if side=='L' else -1,1,1])

# Underarm fold X,Y,Z, uplift from the joined saddle, new seam depth from shoulder,
# cuff plane offset and its tilt across the sleeve.
settings={
    "king_body":   (10.35,2.5,75.35,2.55,7.45,-1.86,-.07),
    "queen_body":  (11.05,1,63.8,0,5.86,-2.24,.20),
    "bishop_body": (9.60,2.5,47.47,6.6,12.03,-.82,-.04),
    "rook_body":   (11.6,2.7,53.22,2.45,7.9,-.54,-.02),
    "knight_rider":(8.81,4.4,46.44,1.65,8.82,-.45,.0),
}


def lift(v,n,faces=None):
    cx,cy,cz,h,*_=settings[n]
    if not h:
        return
    x,y,z=v.T
    radius=3.2 if n!='bishop_body' else 4.35
    t=((abs(x)-cx)/radius)**2+((y-cy)/4.25)**2
    influence=np.maximum(0,1-t)**2
    # Compact support, peak at original fold. Leave torso, ornament and outer arm alone.
    # End the correction above the belt, including the two short underarms.
    drop={'bishop_body':1.96,'rook_body':1.5}.get(n,5.)
    dz=(z-cz)/np.where(z>cz,max(h*1.85,7),drop)
    z+=h*influence*np.maximum(0,1-dz**2)**2

    if n=='bishop_body':
        # Relax a small folded patch on the front edge of the left underarm.
        # Locality is defined by a 0.255 mm radius after lifting the fold.
        assert faces is not None
        active=np.linalg.norm(v-[8.09,-1.39,46.60],axis=1)<.255
        a=faces.ravel()
        b=faces[:,[1,2,0]].ravel()
        keep=active[a]
        a,b=a[keep],b[keep]
        ids,idx=np.unique(a,return_inverse=True)
        weights=np.bincount(idx)[:,None]
        for _ in range(4):
            total=np.zeros((len(ids),3))
            np.add.at(total,idx,v[b])
            v[ids]+=.37*(total/weights-v[ids])


def coordinates(out,n,side,v):
    S,E,W,P,T=landmarks(out,n,side)
    flip=np.array([1 if side=='L' else -1,1,1])
    m=frame(W-S)
    B=frame(W-E)
    *_,depth,end,tilt=settings[n]
    q=(v*flip-W)@B
    length=np.linalg.norm(W-S)
    start=depth-length
    p=(v*flip-W)@m
    return p,q,start,q[:,2]+tilt*q[:,1]-end,m,B,W,flip


def loop_edges(f,d):
    # Crossing edge indices in traversal order on each component of a section.
    low=d<0
    a,b,c=low[f].T
    t=f[(a!=b)|(b!=c)]
    i,j=np.where(low[t]!=low[t[:,[1,2,0]]])
    u,w=t[i,j],t[i,(j+1)%3]
    edges=np.sort(np.stack((u,w),1),axis=1)
    key=edges[:,0].astype(np.int64)*len(d)+edges[:,1]
    pair=np.argsort(key)
    twins=np.empty_like(pair)
    twins[pair]=pair[np.arange(len(key))^1]
    assert (key==key[twins]).all()
    used=set()
    for first in range(len(key)):
        if first in used:
            continue
        k=first
        seq=[]
        while k not in used:
            used.update((k,k^1))
            seq.append(k)
            k=twins[k^1]
        yield edges[seq]


def select(f,d,p):
    options=[]
    for e in loop_edges(f,d):
        u,w=e.T
        xy=p[u,:2]+(p[w,:2]-p[u,:2])*(d[u]/(d[u]-d[w]))[:,None]
        low,high=xy.min(0),xy.max(0)
        if (low<0).all() and (high>0).all():
            options.append((np.prod(high-low),e,low,high,xy))
    assert options
    return max(options,key=lambda item:item[0])

def divide(v,f,edges,d,seed):
    """Partition only across one chosen contour, ignoring all other plane hits."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a=f.ravel()
    b=f[:,[1,2,0]].ravel()
    code=lambda x,y:np.minimum(x,y).astype(np.int64)*len(v)+np.maximum(x,y)
    cross=np.where((d[a]<0)!=(d[b]<0))[0]
    stop=cross[np.isin(code(a[cross],b[cross]),code(*edges.T))]
    assert len(stop)==2*len(edges)
    keep=np.ones(len(a),bool)
    keep[stop]=False
    graph=coo_matrix((np.ones(keep.sum(),np.int8),(a[keep],b[keep])),shape=(len(v),len(v)))
    _,labels=connected_components(graph,directed=False)
    distal=labels==labels[seed]
    assert (distal[edges].sum(1)==1).all()
    return distal


def boundary(f):
    """Return directed outer edges as loops."""
    a,b=f.ravel(),f[:,[1,2,0]].ravel()
    key=np.minimum(a,b).astype(np.int64)*(f.max()+1)+np.maximum(a,b)
    _,i,c=np.unique(key,return_index=True,return_counts=True)
    assert c.max()==2
    links=dict(zip(a[i[c==1]],b[i[c==1]]))
    assert len(links)==(c==1).sum()
    result=[]
    while links:
        seed=next(iter(links))
        ring=[seed]
        while True:
            k=links.pop(ring[-1])
            if k==seed:
                break
            ring.append(k)
        result.append(np.array(ring))
    return sorted(result,key=len,reverse=True)


def split(out,n,data):
    data=dict(data)
    v=data['v'].astype(float)
    f=data['f']
    uv=data['uv']
    lift(v,n,f)
    labels=np.zeros(len(v),np.int8)
    distance=np.zeros(len(v))
    rings={}
    for i,side in enumerate('LR'):
        p,q,start,end,m,B,W,flip=coordinates(out,n,side,v)
        seed=np.argmin(np.linalg.norm(q-[0,0,5],axis=1))
        for j,(D,base) in enumerate([(p[:,2]-start,p),(end,q)]):
            _,edges,low,high,xy=select(f,D,base)
            assert (high-low).max()<19 and v[edges,0].min()*flip[0]>0
            mask=divide(v,f,edges,D,seed)
            if j:
                assert (labels[mask]==i+1).all()
            labels[mask]=-1 if j else i+1
            distance[edges]=D[edges]
            rings[(side,j)]=edges
    L=labels[f]
    seam=np.ptp(L,axis=1)>0
    # Clip just the triangles crossed by the four contours. Keep original face IDs and UVs.
    pieces=[f[~seam]]
    materials=[data['group'][~seam]]
    sources=[data['src'][~seam]]
    tex=[uv[~seam]] if uv.size else []
    extra=[]
    cache={}
    def intersect(a,b):
        key=tuple(sorted((a,b)))
        t=np.clip(distance[a]/(distance[a]-distance[b]),.025,.975)
        if key not in cache:
            cache[key]=len(v)+len(extra)
            extra.append(v[a]+t*(v[b]-v[a]))
        return cache[key],t
    newf=[]; newuv=[]; news=[]; grp=[]
    for i in np.flatnonzero(seam):
        tri=f[i]
        for val in set(L[i]):
            if val==-1:
                continue
            poly=[]; coords=[]
            for j,b in enumerate(tri):
                a=tri[j-1]
                if (labels[a]==val)!=(labels[b]==val):
                    k,t=intersect(a,b)
                    poly.append(k)
                    if uv.size:
                        coords.append(uv[i,j-1]*(1-t)+uv[i,j]*t)
                if labels[b]==val:
                    poly.append(b)
                    if uv.size:
                        coords.append(uv[i,j])
            for j in range(2,len(poly)):
                newf.append([poly[0],poly[j-1],poly[j]])
                grp.append(data['group'][i])
                news.append(data['src'][i])
                if uv.size:
                    newuv.append([coords[0],coords[j-1],coords[j]])
    faces=np.vstack((pieces[0],newf)).astype(np.int32)
    mat=np.r_[materials[0],grp]
    src=np.r_[sources[0],news]
    if uv.size:
        uv=np.vstack((tex[0],newuv))
    labels=np.r_[labels,np.full(len(extra),-2)]
    v=np.vstack((v,extra))
    tag=labels[faces].max(1)
    assert (tag!=-2).all()
    seams={k:np.array([cache[tuple(edge)] for edge in e]) for k,e in rings.items()}
    return v,faces,mat,src,uv,tag,seams

if __name__=='__main__':
    out=Path(sys.argv[1])
    for n in sys.argv[2:] or names:
        v,f,gp,src,uv,tag,seams=split(out,n,np.load(out.parent/'m3b-r3'/(n+'-figure.npz')))
        print(n,[(i,int((tag==i).sum()),[len(k) for k in boundary(f[tag==i])]) for i in [1,2]],flush=True)
        np.savez(out/(n+'-cut.npz'),v=v,f=f,group=gp,src=src,uv=uv,tag=tag,
                 **{side+str(k):val for (side,k),val in seams.items()})
