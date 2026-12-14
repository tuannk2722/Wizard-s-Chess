"""R9d. Follow each sculpted sleeve by radial sections in the artwork's local space."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import out,pair,bvh
from riding import ease
prior=out.parent/'m3b-r9c'
def run(n):
    k=n+'_shield'
    rook=n=='rook'
    d=np.load(prior/'masters'/(k+'.npz'))
    v,f=d['v'].copy(),d['f']
    posed=np.load(prior/(n+'_'+k+'.npz'))
    t,r=posed['offset'],posed['rotation']
    def local(part):
        a=np.load(prior/(n+'_'+part+'.npz'))
        return (a['v']-t)@r,a['f']
    sleeve=local('sleeveL')
    cloth=bvh(*sleeve)
    x,y,z=v.T
    cut=(x<(6 if rook else 4))&(abs(z)<(8.5 if rook else 5.9))
    tri=f[cut[f].any(1)]
    base=bvh(v,tri)
    grid=np.linspace(1.85,8.5 if rook else 6.5,32)
    angles=np.linspace(-1.68,1.68,97)
    centers=[]
    shift=[]
    for h in grid:
        a=sleeve[0][abs(sleeve[0][:,1]-h)<.21]
        cx,_,cz=(a.min(0)+a.max(0))*.5
        centers.append([cx,cz])
        row=[]
        for phi in angles:
            direction=(-np.cos(phi),0,np.sin(phi))
            src=(cx,h,cz)
            a=cloth.ray_cast(src,direction)[3]
            b=base.ray_cast(src,direction)[3]
            row.append(max(0,b-a-.17) if a and b else 0)
        shift.append(row)
    def blur(a):
        return (np.pad(a,((1,1),(0,0)),mode='edge')[:-2]+np.pad(a,((1,1),(0,0)),mode='edge')[2:]+2*a)*.25
    shift=blur(blur(np.array(shift)).T).T
    centers=blur(np.array(centers))
    # Move the two surfaces together. Blend to fixed attachment pads near the panel.
    m=cut&(y>.9)&(y<(10 if rook else 7.8))
    cx,cz=[np.interp(y[m],grid,col) for col in centers.T]
    a=np.arctan2(z[m]-cz,cx-x[m])
    def index(q,g):
        u=np.clip((q-g[0])/(g[1]-g[0]),0,len(g)-1.000001)
        return u.astype(int),u-u.astype(int)
    i,dy=index(y[m],grid)
    j,da=index(a,angles)
    dr=sum(shift[i+u,j+w]*s1*s2 for u,s1 in enumerate([1-dy,dy]) for w,s2 in enumerate([1-da,da]))
    span=5.86 if rook else 3.86
    dr*=ease((span-x[m])/(span-.8))
    x[m]+=dr*np.cos(a)*ease((1.93-abs(a))/.7)
    z[m]-=dr*np.sin(a)
    # Leave the palm centre fixed. Curve the protruding ends around the four fingers and thumb.
    small=cut&(y<-.8)&(y>(-8 if rook else -4.9))
    u=x[small]
    fade=ease(((5.3 if rook else 3.35)-u)/(3.6 if rook else 2.45))
    gap=np.where(z[small]>0,1.49 if rook else 1.08,1.67 if rook else 1.11)
    gap*=ease((u+(4.16 if rook else 2.71))/(2.82 if rook else 1.93))
    weight=gap*fade*np.clip((abs(z[small])-(3.03 if rook else 1.97))/(2.86 if rook else 1.94),0,1)
    if not rook:
        weight=np.where(z[small]<0,.48*fade*ease((-z[small]-2.34)/1.8),weight)
    z[small]-=np.sign(z[small])*weight
    # Avoid turning over the thin triangles at the sides of the original relief.
    rest=d['v']
    patch=tri[np.any((rest!=v).any(1)[tri],axis=1)]
    old=rest[patch]
    norm=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0])
    area=np.linalg.norm(norm,axis=1)
    norm/=np.maximum(area[:,None],1e-14)
    for iteration in range(60):
        p=v[patch]
        projected=np.einsum('ij,ij->i',np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),norm)
        bad=projected<.17*area
        if not bad.any():break
        b=p[bad]
        grad=np.cross(b[:,[1,2,0]]-b[:,[2,0,1]],norm[bad,None,:])
        step=(.19*area[bad]-projected[bad])/np.maximum((grad**2).sum((1,2)),1e-15)
        np.add.at(v,patch[bad],.5*step[:,None,None]*grad)
    new=bvh(v,tri)
    report={}
    for key,tree in [('before',base),('after',new)]:
        rays=[]
        for h,(cx,cz) in zip(grid[2:-2],centers[2:-2]):
            for phi in angles[5:-5]:
                src=(cx,h,cz)
                direction=(-np.cos(phi),0,np.sin(phi))
                d0=cloth.ray_cast(src,direction)[3]
                d1=tree.ray_cast(src,direction)[3]
                if d0 and d1:rays.append(d1-d0)
        report[key]=np.round(np.percentile(rays,[0,50,95,100]),4).tolist()
    report['sleeve']=pair((v,tri),sleeve)
    report['hand']=pair((v,tri),local('figure'))
    print(n,report,flush=True)
    (out/(n+'-gaps.json')).write_text(json.dumps(report,indent=2))
    np.savez(out/'masters'/(k+'.npz'),v=v,f=f)
    np.savez(out/(n+'_'+k+'.npz'),v=v@r.T+t,rotation=r,offset=t,f=f)
for name in sys.argv[sys.argv.index('--')+2:]:run(name)
