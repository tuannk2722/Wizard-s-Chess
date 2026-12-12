"""Classify UV splits and geometric intersections without welding the source."""
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from capture_seats import names,write_json
from surface import intersect

out=Path(sys.argv[-1])
result={}
for name in names:
    a=np.load(out/(name+'_throne.npz'))
    v,key=np.unique(a['v'],axis=0,return_inverse=True)
    f=key.reshape(-1)[a['f']]
    e=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    ordered=np.sort(e,axis=1)
    ids=ordered[:,0]*len(v)+ordered[:,1]
    _,index,count=np.unique(ids,return_inverse=True,return_counts=True)
    winding=np.bincount(index.reshape(-1),weights=np.sign(e[:,0]-e[:,1]))
    del e,ordered,ids,index
    hits=intersect(v,f)
    print(name,len(v),len(hits),hits[:3],flush=True)
    result[name]=dict(unique=len(v),boundary=int((count==1).sum()),invalid=int((count>2).sum()),
                      orientation=int(((count==2)&(winding!=0)).sum()),pairs=hits)
    write_json(out/'surface.json',result)
