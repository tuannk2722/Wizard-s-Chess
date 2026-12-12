"""Rigid R4 gauges. Sweep the props independently and test both cope states."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import read_json,write_json
from surface import bvh

out=Path(sys.argv[-1])
r4=out.parent/'m3b-r4'
cloth=out.parent/'m3b-r5c'
def gauge(side):
    j=read_json(r4/'bishop_body-joints.json')[side]
    result={}
    for key in ['figure','sleeve'+side]:
        a=np.load(r4/('bishop_body-'+key+'.npz'))
        w=(a['v']-j['center'])@j['frame']
        mask=w[:,2]>-7
        if key=='figure':
            mask&=np.isin(np.arange(len(w)),a[side+'arm'])
        f=a['f']
        ids,idx=np.unique(f[mask[f].all(1)],return_inverse=True)
        x,y,z=w[ids].T
        result[key]=(np.c_[x,-z,y] if side=='L' else np.c_[z,-y,-x],idx.reshape(-1,3))
    return result

def fit(name,side):
    book=side=='L'
    hand=gauge(side)
    a=np.load(out/('bishop_'+name+'.npz'))
    v=a['v'].astype(float)
    f=a['f']
    if book:
        v+=[0,-6.70,0]
    else:
        center=v[abs(v[:,2]-19)<.4]
        v+=[5.-(center[:,0].min()+center[:,0].max())/2,0,-19]
    axis=2 if book else 1
    normal=np.eye(3)[axis]*(1 if book else -1)
    tree=bvh(v,f)
    points=hand['figure'][0]
    gaps=[]
    for point in points.tolist():
        start=np.array(point)-normal*12
        hit=tree.ray_cast(start,normal,25)[0]
        if hit is not None:
            gaps.append(float((np.asarray(point)-np.asarray(hit))@normal))
    shift=max(gaps)+.095
    v+=shift*normal
    del tree
    prop=bvh(v,f)
    info=dict(shift=shift,rays=len(gaps))
    for key,(w,t) in hand.items():
        hist=[len(prop.overlap(bvh(w-k*normal,t))) for k in np.linspace(0,5,21)]
        dist=np.array([prop.find_nearest(p)[3] for p in w.tolist()])
        info[key]=dict(sweep=hist,gap=float(min(dist)),near=int((dist<.2).sum()),
                       contact=w[dist.argmin()].tolist(),near_sides=[int(((dist<.24)&(w[:,0]*sign>0)).sum()) for sign in [-1,1]])
    print(name,info,flush=True)
    hand[name]=(v,f)
    for key,(w,t) in hand.items():
        np.savez(out/(name+'-'+key+'.npz'),v=w,f=t)
    return info,hand

report={}
parts={}
for name,side in [('book','L'),('crozier','R')]:
    report[name],parts[name]=fit(name,side)
write_json(out/'fit.json',report)
cape=np.load(cloth/'bishop_cope-clean.npz')
f=np.load(cloth/'bishop_cope-rest.npz')['f']
positions={'book':[13.,-20.,52.],'crozier':[-19.,-20.,52.]}
report['anchors']=positions
for mode in ['v','open']:
    v=cape[mode]
    shell=bvh(v,f)
    test={}
    bottom=v[:,1].min()
    for name,group in parts.items():
        for key,(w,t) in group.items():
            # AABB culling per triangle keeps the exact intersection query small.
            hits=[]
            for depth in range(0,15,2):
                q=w+positions[name]+[0,depth,0]
                tri=t[q[t,1].max(axis=1)>=bottom]
                hits.append(len(shell.overlap(bvh(q,tri))) if len(tri) else 0)
            test[name+'-'+key]=hits
    report[mode]=test
    print(mode,test,flush=True)
    del shell
report['horizontal_separation']=float(min((w[:,0]+13).min() for w,t in parts['book'].values())-
    max((w[:,0]-19).max() for w,t in parts['crozier'].values()))
write_json(out/'fit.json',report)
