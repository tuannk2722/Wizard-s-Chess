"""Fit the lining to a diagonal height field over R4, in mm."""
from pathlib import Path
import sys
import numpy as np

N=720
U=np.arange(-6,44,.1)
def frame(v,h):
    x,y,z=v.T
    return np.arctan2(x,y-1.5),np.hypot(x,y-1.5)+h-z

def maps(out,b,n,h):
    from mathutils.bvhtree import BVHTree
    def project(src,v,sign):
        f=src['f']
        f=f[v[f,2].max(1)>h-39]
        tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
        field=np.full((N,len(U)),np.nan)
        for j,t in enumerate(np.arange(N)*2*np.pi/N):
            x,y=np.sin(t),np.cos(t)
            for k,u in enumerate(U):
                start=0 if sign==1 else 46
                p=tree.ray_cast((x*start,1.5+y*start,h+start-u),(sign*x,sign*y,sign),66)[0]
                if p:
                    field[j,k]=p.z-h+u
        return field
    body=np.load(out/(b+'.figure.npz'))
    top=project(body,body['v'],-1)
    cloth=np.load(out/(n+'-rest.npz'))
    inner=project(cloth,np.load(out/(n+'-fit.npz'))['v'],1)
    np.savez(out/(n+'-fields.npz'),top=top,inner=inner)

def rear(out,b,n,h):
    from mathutils.bvhtree import BVHTree
    def depth(data,v,inner):
        f=data['f']
        f=f[(v[f,2].min(1)<h+9)&(v[f,2].max(1)>h-14)&(v[f,1].max(1)>4)]
        tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
        def ray(x,z):
            p=tree.ray_cast((x,3 if inner else 30,z),(0,1 if inner else -1,0))[0]
            return p.y if p else np.nan
        return [[ray(x,z) for z in np.arange(h-12,h+7,.08)] for x in np.arange(-10,10,.08)]
    body=np.load(out/(b+'.figure.npz'))
    cloth=np.load(out/(n+'-rest.npz'))
    np.savez(out/(n+'-back.npz'),body=depth(body,body['v'],False),
             inner=depth(cloth,np.load(out/(n+'-seat.npz'))['v'],True))

def seated(out,n,h,back=False):
    from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates, maximum_filter
    d=np.load(out/(n+'-fields.npz'))
    top,inner=d['top'],d['inner']
    raw=dict(np.load(out/(n+'-fit.npz')))
    bishop=n=='bishop_cope'
    v=raw['v']
    t,u=frame(v,h)
    def ease(a):
        q=np.clip(a,0,1)
        return q*q*(3-2*q)
    def blur(a,r):
        return gaussian_filter(a,r,mode=('wrap','nearest'))
    def fill(a):
        b=np.tile(a,(3,1))
        return b[tuple(distance_transform_edt(np.isnan(b),return_distances=False,return_indices=True))][N:2*N]
    def at(a,x,y):
        return map_coordinates(np.vstack([a,a[:1]]),[x%N,(y+6)*10],order=1,mode='nearest')
    ix=np.arange(N)[:,None]
    front=ease((.35-np.cos(ix*2*np.pi/N))/1.05)
    delta=((1.75+4.1*front) if bishop else (1.05+1.05*front))*ease((26-U)/23)
    target=at(fill(top),ix+0*U,U+delta)
    base=blur(fill(inner),2.5)
    thick=1+0*ix-(.38 if bishop else .12)*ease((17-U)/10)
    # Protect the deepest point of the lining while smoothing across shallow folds.
    floor=target+.092+.28*ease((10-U)/4)-thick*(inner-base)
    goal=blur(fill(floor),7)
    for sigma in [4,2,1.1]:
        err=np.nan_to_num(floor-goal,nan=0.)
        goal+=blur(np.maximum(maximum_filter(err,5,mode='wrap'),0),sigma)
    goal+=blur(np.maximum(maximum_filter(np.nan_to_num(floor-goal),7),0),1)
    if not bishop:
        # Bridge the undercut below the rear hairline.
        goal+=.58*np.exp(-((U-13.5)/1.45)**2)*ease((np.cos(ix*np.pi/360)-.86)/.08)
    if not bishop:
        band=ease((front-.42)/.55)*ease((14-U)/3)
        goal+=band*(blur(goal-base,8)-(goal-base)+.35)
    if bishop:
        band=ease((7-U)/3)
        goal+=band*(blur(goal-base,5)-(goal-base)+.23)
    j=t*N/(2*np.pi)
    shift=at(delta,j,u)
    r=np.hypot(v[:,0],v[:,1]-1.5)
    new=at(goal,j,u)+at(thick,j,u)*(r-at(base,j,u))
    move=new-r
    # Continue past the shoulder using a smooth outward drape.
    guide=at(blur(goal-base,8),j,np.clip(u,16,20))
    guard=ease((25-u)/7)
    move=guard*move+(1-guard)*guide
    w=ease((41-u)/22)
    w*=1-.62*ease((u-20)/9)*ease((abs(np.sin(t))-.48)/.44)
    if not bishop:
        lock=ease((-.16-np.cos(t))/.45)*ease((u-5)/5)*ease((15-u)/4)
        move+=lock*(-1.4-move)
        shift+=lock*(1.23-shift)
    fit=v+np.column_stack((move*np.sin(t),move*np.cos(t),move-shift))
    lower=v.copy()
    if bishop:
        z=v[:,2]
        lower[:,2]+=7*ease((32-z)/28)
        lower[:,0]*=1-.031*ease((60-z)/17)-.034*ease((29-z)/17)
        lower[:,1]-=0.9*ease((z-15)/16)*ease((64-z)/19)*ease((v[:,1]-3)/9)
    raw['v']=lower+w[:,None]*(fit-lower)
    if back:
        # Fit the back separately along Y under the overhanging hair.
        from scipy.interpolate import RegularGridInterpolator
        x,y,z=raw['v'].T
        grid=np.load(out/(n+'-back.npz'))
        axes=[np.arange(-10,10,.08),np.arange(h-12,h+7,.08)]
        gap=grid['inner']-grid['body']
        gap=np.nan_to_num(gap,nan=.1)
        def soft(a,r):
            return gaussian_filter(a,r,mode='nearest')
        adjust=soft(.12-gap,3)
        for sigma in (3,1.5):
            adjust+=soft(np.maximum(maximum_filter(.1-gap-adjust,5),0),sigma)
        limit=maximum_filter(.13-gap,7)
        adjust=np.minimum(0,soft(np.maximum(adjust,limit),1.6))
        mask=(abs(x)<8)&(z>h-10)&(z<h+6)&(y>6)
        amount=RegularGridInterpolator(axes,adjust)(np.c_[x[mask],z[mask]])
        if bishop:
            amount*=ease((h+1.3-z[mask])/1.35)
        y[mask]+=amount*ease((8-abs(x[mask]))/3)*ease((z[mask]-h+10)/4)*ease((h+6-z[mask])/3)*ease((y[mask]-6)/2)
        if not bishop and '--pads' in sys.argv:
            # Increase the wall along Y, keeping the inner envelope seated.
            depth=np.nan_to_num(grid['inner'],nan=15.)
            lining=RegularGridInterpolator(axes,soft(depth,2))(np.c_[x[mask],z[mask]])
            y[mask]+=.075*ease((y[mask]-lining)/.65)*ease((8-abs(x[mask]))/2)*ease((z[mask]-h+10)/3)*ease((h+6-z[mask])/2)
            # Relief below the shoulder is clear of the body.
            y+=.042*np.maximum(y-8,0)*ease((84-z)/8)
    if '--pads' in sys.argv:
        from scipy.spatial import cKDTree
        # Compact smooth bumps lift both layers away from isolated high points.
        points=raw['v']
        samples=np.load(out/(n+'-pads.npy'))
        if len(samples):
            spatial=cKDTree(points)
            best=np.zeros(len(points))
            lift=np.zeros_like(points)
            for row in samples:
                center=row[:3]
                ids=np.asarray(spatial.query_ball_point(center,.74),dtype=int)
                dist=np.linalg.norm(points[ids]-center,axis=1)
                w=(.089-row[6])*ease(1-dist/.74)
                take=w>best[ids]
                best[ids[take]]=w[take]
                lift[ids[take]]=w[take,None]*row[3:6]
            points+=lift
    if bishop:
        # Keep the shoulder still, recover R5 reach along the forearm path.
        lifted=raw['open'].copy()
        lifted[:,2]+=7*ease((32-v[:,2])/28)
        raw['open']=raw['v']+(lifted-raw['v'])*ease((u-19)/13)[:,None]
    np.savez(out/(n+'-seat.npz'),**raw)

if __name__=='__main__':
    out=Path(sys.argv[-1])
    for b,n,h in [('king_body','king_cloak',90),('bishop_body','bishop_cope',66)]:
        if '--rear' in sys.argv:
            rear(out,b,n,h)
        elif '--shape' in sys.argv:
            seated(out,n,h,'--back' in sys.argv)
        else:
            maps(out,b,n,h)
