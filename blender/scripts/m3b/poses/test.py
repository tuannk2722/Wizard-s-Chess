import sys,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from surface import bvh
out=Path(sys.argv[sys.argv.index('--')+1])
def pair(A,B):
    v,f=A
    w,g=B
    low=np.maximum(v.min(0),w.min(0))-.001
    high=np.minimum(v.max(0),w.max(0))+.001
    if (high<low).any():return 0
    def trim(v,f):
        ok=np.ones(len(f),bool)
        for j in range(3):
            if low[j]>v[:,j].min():ok&=(v[:,j]>=low[j])[f].any(1)
            if high[j]<v[:,j].max():ok&=(v[:,j]<=high[j])[f].any(1)
        return f[ok]
    i,j=trim(v,f),trim(w,g)
    if not len(i) or not len(j):return 0
    hits=bvh(v,i).overlap(bvh(w,j))
    if hits:
        p=v[i[np.array(hits)[:,0]]].reshape(-1,3)
        return [len(hits),p.min(0).round(2).tolist(),p.max(0).round(2).tolist()]
    return 0
def run(label):
    name='bishop' if label=='magic' else label
    n=name+('_rider' if name=='knight' else '_body')
    def get(k):
        a=np.load(out/(label+'_'+k+'.npz'))
        return a['v'],a['f']
    body=np.load(out/(label+'_figure.npz'))
    v,f=body['v'],body['f']
    cloth=np.load(out.parent/'m3b-r2'/(n+'-fabric.npz'))
    robe=(cloth['v'],cloth['f'])
    if name=='knight':
        robe=(np.load(out/'knight_fabric.npz')['v'],robe[1])
    items={'R':{'bishop':'crozier','king':'sword','rook':'sword','knight':'spear'}[name]}
    if name!='king':items['L']='book' if name=='bishop' else 'shield'
    result={}
    def check(k,a,b):
        result[k]=pair(a,b)
        print(label,k,result[k],flush=True)
    for side,key in items.items():
        prop=get(name+'_'+key)
        sleeve=get('sleeve'+side)
        check(key,prop,(v,f))
        check(key+'-cuff',prop,sleeve)
        check(key+'-robe',prop,robe)
        ids=body[side+'arm']
        mask=np.zeros(len(v),bool)
        mask[ids]=True
        root=body[side+'root']
        live=f[mask[f].all(1)]
        fixed=f[~mask[f].any(1)]
        check(side+'-torso',sleeve,(v,fixed))
        check(side+'-skirt',sleeve,robe)
        check(side+'-inner',sleeve,(v,live[~np.isin(live,root).any(1)]))
        if name in ['bishop','king']:
            k='bishop_cope' if name=='bishop' else 'king_cloak'
            src=out.parent/'m3b-r5c'
            cape=(np.load(src/(k+'-clean.npz'))['open' if name=='bishop' else 'v'],np.load(src/(k+'-rest.npz'))['f'])
            if name=='king':cape=(np.load(out/'king_cape.npz')['v'],cape[1])
            check(side+'-cape',sleeve,cape)
            check(key+'-cape',prop,cape)
    (out/(label+'-check.json')).write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+2:]:run(n)
