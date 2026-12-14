"""Reopen the published meshes and compare world positions with the library."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend
from source import world_vertices
out=Path(sys.argv[sys.argv.index('--')+1])
lib=out/'masters'
sizes=json.loads((lib/'dimensions.json').read_text())
report={}
def compare(obj,ref):
    a=world_vertices(obj)*1000
    delta=float(abs(a-ref).max())
    assert delta<.00003,(obj.name,delta)
    return delta

for path in sorted(lib.glob('*.blend')):
    row={}
    for obj in open_blend(path):
        if obj.name in sizes:
            row[obj.name]=compare(obj,np.load(lib/(obj.name+'.npz'))['v'])
        elif obj.name.endswith('.figure'):
            row['height_mm']=float(np.ptp(world_vertices(obj)[:,2])*1000)
    assert row,path
    report[path.name]=row
    print(path.name,row,flush=True)
names=('knight','king','rook') if '--fit' in sys.argv else ('knight','king','bishop','magic','rook')
for name in names:
    row={}
    for obj in open_blend(out/(name+'.blend')):
        if obj.name.endswith('.figure'):
            compare(obj,np.load(out/(name+'_figure.npz'))['v'])
        if obj.name in sizes:
            master=np.load(lib/(obj.name+'.npz'))['v']
            p=out/(name+'_'+obj.name+'.npz')
            if p.exists():
                d=np.load(p)
                master=master@d['rotation'].T+d['offset']
            row[obj.name]=compare(obj,master)
    assert len(row)==dict(knight=8,king=1,bishop=2,magic=2,rook=2)[name]
    report[name]=row
    print(name,row,flush=True)
(out/'verified.json').write_text(json.dumps(report,indent=2))
