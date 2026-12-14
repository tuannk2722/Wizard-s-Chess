"""Compare local vs world translation of two decorative mesh layers."""
import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test import pair,out
def get(key):
    a=np.load(out/'logs'/('king-king_'+key+'.npz'))
    return a['v'],a['f']
v,f=get('scabbard')
b=get('sword')
r={}
for t in [1,5,10,15,20,25,30,35,40]:
    r[t]=pair((v+np.array([0,np.sin(.028),np.cos(.028)])*t,f),b)
    print(t,r[t],flush=True)
(out/'local-axis.json').write_text(json.dumps(r))
