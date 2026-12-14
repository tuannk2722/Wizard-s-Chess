"""Static fit on the lab board, using R12 mesh buffers in mm."""
import json,sys,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from test import pair,out
src=out.parent/'m3b-r12'
manifest=json.loads((src/'manifest.json').read_text())
keys=dict(zip('kqbrnp',manifest))
dims={k:np.array(manifest[n]['xyz'])[:2] for k,n in keys.items()}
radius={k:manifest[n]['turn_diameter']/2 for k,n in keys.items()}
row='rnbqkbnr'
pieces=[(k,i,j,sg) for j,sg,rank in [(0,-1,row),(1,-1,'p'*8),(6,1,'p'*8),(7,1,row)] for i,k in enumerate(rank)]
results={}
for s in (60,65,69,70,72,75):
    gaps=[max(np.abs([i-u,j-v])*s-(dims[a]+dims[b])/2) for (a,i,j,_),(b,u,v,_) in itertools.combinations(pieces,2)]
    results[s]=dict(opening_lower_bound=min(gaps),pairs=len(gaps),
        fixed_edge={k:(s-max(d))/2 for k,d in dims.items()},
        all_yaw_edge={k:s/2-r for k,r in radius.items()})
    assert min(gaps)>0
board=dict(opening=results,fixed_neighbors={},horse={})
for a,b in itertools.combinations_with_replacement(keys,2):
    board['fixed_neighbors'][a+b]=float(max((dims[a]+dims[b])/2))
    if a!=b:assert board['fixed_neighbors'][a+b]<60
(out/'fit.json').write_text(json.dumps(board,indent=2))
p=json.loads((src/'knight.json').read_text())['parts']
mid=(np.min([t['lo'] for t in p.values()],0)+np.max([t['hi'] for t in p.values()],0))/2
horse=np.load(src/'logs/knight-horse.npz')
v=horse['v'].astype(float)
v[:,:2]-=mid[:2]
f=horse['f']
# Other components end before the adjacent horse reaches them at pitch >=60.
for k,t in p.items():
    if k!='horse':assert max(abs(t['lo'][1]-mid[1]),abs(t['hi'][1]-mid[1]))+dims['n'][1]/2<60
for s in (60,62,64,65,66,67,68,69,70,72):
    cases={}
    for label,a,b in [('face',1,-1),('parallel',1,1),('rear',-1,1)]:
        cases[label]=pair((v*[a,a,1],f),(v*[b,b,1]+[0,-s,0],f))
    board['horse'][s]=cases
    print(s,cases,flush=True)
    (out/'fit.json').write_text(json.dumps(board,indent=2))
