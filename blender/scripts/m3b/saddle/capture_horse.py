"""Read the horse at the approved M3B scale without editing the master."""
import sys, hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from capture import open_blend,mesh_data,inspect_mesh,write_json
out=Path(sys.argv[-1])
src=out.parent/'m3b'
name='rest/knight_horse.blend'
def digest():
    return hashlib.file_digest((src/name).open('rb'),'sha256').hexdigest()
before=digest()
assert before==next(line.split()[0] for line in (src/'SHA256SUMS.txt').read_text().splitlines() if line.endswith('  '+name))
obj,=open_blend(src/name)
d=mesh_data(obj)
print(obj.name,d['v'].min(0),d['v'].max(0))
np.savez(out/'horse.npz',**d)
write_json(out/'input.json',dict(sha256=before,topology=inspect_mesh(obj.data)))
assert digest()==before
