"""Fair just the small areas where distorted triangles fold over one another."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from capture import pairs,write_json
from surface import bvh,intersect


def local_hits(v,f,roi):
    ids=np.flatnonzero(roi)
    t=f[ids]
    tree=bvh(v,t)
    return [(ids[i],ids[j]) for i,j in tree.overlap(tree) if i<j and not set(t[i])&set(t[j])]


def fair(v,f,chosen):
    active=np.zeros(len(v),bool)
    active[chosen]=True
    zone=f[active[f].any(1)]
    a,b=zone.ravel(),zone[:,[1,2,0]].ravel()
    total=np.zeros((len(v),3))
    np.add.at(total,a,v[b])
    avg=total[chosen]/np.bincount(a,minlength=len(v))[chosen,None]
    v[chosen]+=.28*(avg-v[chosen])


def apply(out,n):
    raw=dict(np.load(out/(n+'-rest.npz')))
    _,keep,indices=np.unique(raw['v'],axis=0,return_index=True,return_inverse=True)
    f=indices.ravel()[raw['f']].astype(np.int32)
    fit=dict(np.load(out/(n+'-seat.npz')))
    v=fit['v'][keep]
    opened=fit['open'][keep] if 'open' in fit else None
    keys=[0] if opened is None else [0,.25,.50,.75,1]
    log={}
    for attempt in range(5):
        issues=[]
        for t in keys:
            x=v if not t else (1-t)*v+t*opened
            hits=intersect((x*.001).astype('f')*1000,f)
            issues+=hits
            print(n,attempt,t,len(hits),hits[:4],flush=True)
        log[attempt]=[list(map(int,h)) for h in issues]
        if not issues:
            break
        active=np.zeros(len(v),bool)
        active[f[np.asarray(issues).ravel()]]=True
        for _ in range(3):
            active[f[active[f].any(1)]]=True
        roi=active[f].any(1)
        for _ in range(24):
            selected=np.unique(f[np.asarray(issues).ravel()])
            for q in [v] if opened is None else [v,opened]:
                fair(q,f,selected)
            issues=[]
            for t in keys:
                x=v if not t else (1-t)*v+t*opened
                issues+=local_hits((x*.001).astype('f')*1000,f,roi)
            if not issues:
                break
    assert not log[attempt], 'Run another global overlap check before accepting a local fix'
    for key,co in [('v',v),('open',opened)]:
        if co is None:
            continue
        offsets=np.linalg.norm(co-fit[key][keep],axis=1)
        log[key]=dict(changed=int(np.sum(offsets>1.e-6)),max_delta=float(offsets.max()))
        fit[key]=co[indices.ravel()]
    write_json(out/(n+'-corrections.json'),log)
    np.savez(out/(n+'-clean.npz'),**fit)


if __name__=='__main__':
    out=Path(sys.argv[-1])
    for n in pairs:
        apply(out,n)
