"""Distances sampled from the actual posed surfaces in millimetres."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from surface import bvh,intersect
out=Path(sys.argv[sys.argv.index('--')+1])

def distance(tree,q):
    d=np.array([tree.find_nearest(p)[3] for p in q])
    return dict(min_mm=round(float(d.min()),4),near_02=int((d<=.2).sum()),samples=len(q))

for label in sys.argv[sys.argv.index('--')+2:]:
    name='bishop' if label=='magic' else label
    def get(k):return np.load(out/(label+'_'+k+'.npz'))
    data=get('figure')
    v,f=data['v'],data['f']
    report={}
    for side in 'RL':
        if side=='L' and name=='king':continue
        key={'rook':'sword','king':'sword','bishop':'crozier','knight':'spear'}[name] if side=='R' else ('book' if name=='bishop' else 'shield')
        prop=get(name+'_'+key)
        q=v[data[side+'hand']]
        a,t=prop['v'],prop['f']
        lo,hi=q.min(0)-10,q.max(0)+10
        use=np.all((a>=lo)&(a<=hi),axis=1)
        tree=bvh(a,t[use[t].any(1)])
        row=distance(tree,q)
        if key=='crozier' and label=='bishop':
            upper=np.load(out/'magic_bishop_crozier.npz')['v']
            assert np.allclose(upper,a+[0,0,19.75],atol=1e-6,rtol=0)
            use=np.zeros(len(v),bool)
            use[data['Rhand']]=True
            hand=bvh(v,f[use[f].any(1)])
            row['levels']=[]
            for dz in np.linspace(0,19.75,9):
                lifted=a+[0,0,dz]
                near=np.all((lifted>=q.min(0)-1)&(lifted<=q.max(0)+1),axis=1)
                section=bvh(lifted,t[near[t].any(1)])
                row['levels'].append(dict(dz=float(dz),pairs=len(hand.overlap(section)),**distance(section,q)))
        if key=='shield':
            u=get('sleeveL')['v']
            row['sleeve']=distance(tree,u[u[:,1]<-2])
        use=np.zeros(len(v),bool)
        use[data[side+'hand']]=True
        row['self_pairs']=len(intersect(v,f[use[f].all(1)]))
        report[key]=row
    if label=='knight':
        sys.path.insert(0,str(Path(__file__).parent.parent/'saddle'))
        from proportions import assets
        for key,(a,t) in assets(out.parent/'m3b-r6d'):
            if key=='seat':
                q=v[(abs(v[:,0])<7)&(v[:,2]>36)&(v[:,2]<44)]
                report[key]=distance(bvh(a,t[(a[t,2]>32).any(1)]),q)
            if key.startswith('frame'):
                q=v[(v[:,2]<18)&(v[:,0]*a[0,0]>0)]
                report[key]=distance(bvh(a,t),q)
    print(label,report,flush=True)
    (out/(label+'-contact.json')).write_text(json.dumps(report,indent=2))
