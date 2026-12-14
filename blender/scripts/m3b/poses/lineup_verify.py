"""Check every saved coordinate against the captured surfaces and audit rest meshes."""
import json,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,world_vertices
out=Path(sys.argv[sys.argv.index('--')+1])
report={}
for obj in open_blend(out/'lineup.blend'):
    k=obj.name.replace('.','-')
    a=np.load(out/'logs'/(k+'.npz'))
    v=a['v']
    local=world_vertices(obj)*1000-np.array(obj.location)*1000
    err=float(abs(v-local).max())
    assert err<.0001 and len(obj.data.polygons)==len(a['f'])
    report[k]=err
assert len(report)==sum(len(r['parts']) for r in (json.loads((out/(n+'.json')).read_text()) for n in ('king','queen','bishop','rook','knight','pawn')))
print('lineup',len(report),max(report.values()),flush=True)
(out/'reopen.json').write_text(json.dumps(report,indent=2))
for n,rec in json.loads((out/'manifest.json').read_text()).items():
    if 'rest' not in rec:continue
    for ob in open_blend(out.parent/rec['rest']):
        if not ob.name.endswith('figure'):continue
        v=world_vertices(ob)*1000
        np.save(out/'logs'/(n+'-rest.npy'),v)
        print(n,len(v),np.ptp(v,axis=0),flush=True)
