"""Reconstruct only zero-length preview tangents using adjacent GLB vertices."""
from pathlib import Path
import sys,json,struct
import numpy as np

out=Path(sys.argv[-1])
path=out/'king_throne.glb'
buf=bytearray(path.read_bytes())
assert buf[:4]==b'glTF'
size=struct.unpack_from('<I',buf,12)[0]
doc=json.loads(buf[20:20+size])
assert buf[24+size:28+size]==b'BIN\0'
prim=doc['meshes'][0]['primitives'][0]
def array(idx,columns,dtype,kind):
    a=doc['accessors'][idx]
    view=doc['bufferViews'][a['bufferView']]
    assert a['componentType']==kind and 'byteStride' not in view
    start=28+size+view.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(buf,dtype,a['count']*columns,start).reshape(-1,columns)

t=array(prim['attributes']['TANGENT'],4,'<f4',5126)
n=array(prim['attributes']['NORMAL'],3,'<f4',5126)
f=array(prim['indices'],3,'<u4',5125)
bad=np.flatnonzero(np.linalg.norm(t[:,:3],axis=1)<1.e-7)
for i in bad:
    adjacent=np.unique(f[(f==i).any(1)])
    use=adjacent[(t[adjacent,3]==t[i,3])&(adjacent!=i)]
    if not len(use):
        use=adjacent[adjacent!=i]
    vector=t[use,:3].mean(0)
    vector-=n[i]*np.dot(vector,n[i])
    assert np.linalg.norm(vector)>1.e-6
    t[i,:3]=vector/np.linalg.norm(vector)
if len(bad):
    path.write_bytes(buf)
print('Tangents from neighbours',bad.tolist())
(out/'tangent.json').write_text(json.dumps(dict(indices=bad.tolist(),count=len(t)),indent=2))
