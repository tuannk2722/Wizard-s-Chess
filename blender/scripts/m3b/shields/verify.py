"""Cross sections, opposite rays and non-adjacent triangle checks on reloaded meshes."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from clearance import settings,folds,pairs,check,bvh,intersect,write_json

def aperture(tree,name):
    slices,mid,_,_=settings[name]
    result=[]
    for x in slices:
        y=-3.4 if name=='rook_shield' else -2.6
        def distance(axis,sign):
            ray=[0,0,0]
            ray[axis]=sign
            hit=tree.ray_cast((x,y,mid),ray,24)
            assert hit[0] is not None
            return hit[3]
        low,high=distance(1,-1),distance(1,1)
        y+=(high-low)/2
        result.append(dict(x=x,z=mid,depth=low+high,height=distance(2,-1)+distance(2,1)))
    return result

out=Path(sys.argv[-1])
results={}
for name in pairs:
    a=np.load(out/(name+'.npz'))
    src,f=a['v'],a['f']
    v=np.load(out/(name+'-saved.npy'))
    gauge=np.load(out/(name+'-gauge.npz'))
    p,t=gauge['v'],gauge['f']
    assert p[:,1].min()>-6.9 and p[:,2].min()>-10 and p[:,2].max()<13
    mask=src[:,1]<(-5.1 if name=='rook_shield' else -4.25)
    ids,_=folds[name]
    mask[ids]=False
    info=dict(patch_mm=float(np.linalg.norm(src[ids]-v[ids],axis=1).max()),protected=int(mask.sum()),delta=float(abs(src[mask]-v[mask]).max()))
    for key,coords in [('before',src),('after',v)]:
        tree=bvh(coords,f)
        info[key]=aperture(tree,name)
        if key=='after':
            info['sample_min']=min(tree.find_nearest(point)[3] for point in p.tolist())
        del tree
    info['initial_hits']=check(src,f,p,t,[0])[0][1]
    info['sweep']=check(v,f,p,t,np.arange(0,27.1,.5))
    print(name,info['after'],info['sample_min'],[x for x in info['sweep'] if x[1]],flush=True)
    info['original_pairs']=intersect(src,f)
    info['self']=len(intersect(v,f))
    print(name,'self',info['self'],flush=True)
    results[name]=info
    write_json(out/'fit.json',results)
