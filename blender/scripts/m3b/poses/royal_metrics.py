"""Reproducible measurements on the actual saved mesh surfaces, in mm."""
import numpy as np
from test import bvh

def measure(n,d,ref):
    k=n=='king'
    v,f=d['figure']
    allv=np.vstack([p for p,t in d.values()])
    report={'size':np.ptp(allv,axis=0).tolist(),'seat':np.ptp(d[n+'_throne'][0],axis=0).tolist()}
    if k:report['cloak']=np.ptp(d['king_cloak'][0],axis=0).tolist()
    bottom=d['fabric'][0]
    report['front_y']=float(bottom[:,1].min())
    report['seat_front']=float(d[n+'_throne'][0][:,1].min())
    def distance(points,key):
        verts,tris=d[key]
        lo,hi=points.min(0)-4,points.max(0)+4
        ok=((verts>=lo)&(verts<=hi)).all(1)
        use=tris[ok[tris].any(1)]
        if not len(use):return None
        tree=bvh(verts,use)
        return round(min(tree.find_nearest(p)[3] for p in points[::max(1,len(points)//10000)]),4)
    for side in (('R',) if k else ('L','R')):
        ids=ref[side+'hand']
        a=ref['v'][ids].astype(float)
        b=v[ids].astype(float)
        a-=a.mean(0)
        b-=b.mean(0)
        u,_,vt=np.linalg.svd(a.T@b)
        report[('right' if side=='R' else 'left')+'_hand_rigid_error']=float(np.linalg.norm(a@u@vt-b,axis=1).max())
    if k:report['right_cuff']=distance(d['sleeveR'][0],n+'_throne')
    for side in ('L',) if k else ('L','R'):
        palm=v[ref[side+'hand']]
        report['hand'+side]=[distance(palm,key) for key in ['fabric',n+'_throne']]
    p=d['king_cloak'][0] if k else bottom
    z=29 if k else 21
    mask=(abs(p[:,0])<9)&(p[:,1]>-7)&(p[:,1]<4)&(p[:,2]<z+5)
    report['seat_contact']=distance(p[mask],n+'_throne')
    if k:report['hip_cloak']=distance(p[mask],'fabric')
    back=p[(abs(p[:,0])<9)&(p[:,1]>3)&(p[:,2]>z+4)&(p[:,2]<z+15)]
    report['lower_back']=distance(back,n+'_throne')
    shoulder=p if k else v
    high=shoulder[(abs(shoulder[:,0])<10)&(shoulder[:,1]>4)&(shoulder[:,2]>z+17)&(shoulder[:,2]<z+34)]
    report['upper_back']=distance(high,n+'_throne')
    for key in ('figure','fabric'):
        b=d[key][0]
        if key=='figure':
            keep=np.ones(len(b),bool)
            for side in 'LR':keep[ref[side+'arm']]=False
            b=b[keep]
        sample=b[(abs(b[:,0])<8)&(b[:,1]<(-15 if k else -10))&(b[:,2]<z+19)]
        report[key+'_lap_z']=float(sample[:,2].max())
    seat,tri=d[n+'_throne']
    height=28.5 if k else 20.75
    apron=(seat[:,1]<-10)&(seat[:,2]<height+1)
    tree=bvh(seat,tri[apron[tri].any(1)])
    # Save the nearest material to the front of the base in each 3 mm band.
    bands=[]
    for low in np.arange(0,height,3):
        high=min(low+3,height)
        dist={}
        for key in ['fabric','figure']+(['king_cloak'] if k else []):
            points=d[key][0]
            a=points[(points[:,2]>=low)&(points[:,2]<high)&(points[:,1]<-10)]
            if len(a):
                dist[key]=round(min(tree.find_nearest(x)[3] for x in a),5)
        bands.append(dict(z=[float(low),float(high)],nearest=min(dist.values()),parts=dist))
    report['front_bands']=bands
    return report
