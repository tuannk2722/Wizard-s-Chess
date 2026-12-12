"""Check edited folds and R3 face provenance independently of the sleeve split."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from sections import names,lift
from source import write_json
from check import tree


def audit(out,n):
    raw=dict(np.load(out.parent/'m3b-r3'/(n+'-figure.npz')))
    base=raw['v'].astype(float)
    v=base.copy()
    lift(v,n,raw["f"])
    f=raw['f']
    changed=v[:,2]!=base[:,2]
    affected=changed[f].any(1)
    count=0
    if changed.any():
        assert base[changed,2].min()>base[raw['waist'],2].max()
        near=f[(v[f,2].max(1)>=v[changed,2].min()-1)&(v[f,2].min(1)<=v[changed,2].max()+1)]
        ids=f[affected]
        A,B=tree(v,ids),tree(v,near)
        pairs=[(a,b) for a,b in A.overlap(B) if not set(ids[a])&set(near[b])]
        count=len(pairs)
    # A source face may already have been split in R2. Use directed edges.
    def key(tri):
        return tri[:,0].astype(np.int64)*len(v)+tri[:,1]
    keys=key(f)
    order=np.argsort(keys)
    ordered=keys[order]
    preserved=uv=0
    for kind in ('figure','sleeveL','sleeveR'):
        data=dict(np.load(out/(n+'-'+kind+'.npz')))
        prior=data['prior'][data['f']]
        keep=(prior.max(1)<len(v))&(data['src']>=0)
        idx=order[np.searchsorted(ordered,key(prior[keep]))]
        assert np.array_equal(raw['src'][idx],data['src'][keep])
        assert np.array_equal(prior[keep],f[idx])
        preserved+=int((~affected[idx]).sum())
        if raw['uv'].size:
            assert np.array_equal(data['uv'][keep],raw['uv'][idx])
            uv+=int(keep.sum())
    result=dict(lifted=int(changed.sum()),crossings=count,unchanged_original_faces=preserved,uv_matches=uv)
    print(n,result,flush=True)
    return result


if __name__=='__main__':
    out=Path(sys.argv[-1])
    write_json(out/'folds.json',{n:audit(out,n) for n in names})
