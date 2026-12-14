"""Cross-check the rider against the saddle, horse and both stirrups."""
import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from test import pair
from riding import strap
sys.path.insert(0,str(Path(__file__).parent.parent/'saddle'))
from proportions import assets
out=Path(sys.argv[sys.argv.index('--')+1])
def get(n):
    a=np.load(out/('knight_'+n+'.npz'))
    return a['v'],a['f']
body=get('figure')
robe=(np.load(out/'knight_fabric.npz')['v'],np.load(out.parent/'m3b-r2/knight_rider-fabric.npz')['f'])
report={}
def check(k,a,b):
    result=pair(a,b)
    if result:print(k,result,flush=True)
    report[k]=result
check('skirt_below_seam',(body[0],body[1][(body[0][body[1],2]<48.5).all(1)]),robe)
base={}
attachments=[('body',body),('robe',robe),('shield',get('knight_shield')),('ornament',get('knight_spear'))]
for name,item in assets(out.parent/'m3b-r6d'):
    if name.startswith('strap'):
        item=strap(item[0]),item[1]
        for k,t in base.items():check(name+'-'+k,item,t)
    elif name in ('seat','horse'):base[name]=item
    for k,data in attachments:
        check(name+'-'+k,item,data)
(out/'ride.json').write_text(json.dumps(report,indent=2))
