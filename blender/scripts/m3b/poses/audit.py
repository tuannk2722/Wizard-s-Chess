"""Check the reported samples, then hash the local delivery."""
import hashlib,json,sys
from pathlib import Path

out=Path(sys.argv[1])
def read(name):
    return json.loads((out/(name+'.json')).read_text(encoding='utf-8'))

assert read('source-integrity')['identical']
assert not any(read('local').values())
assert len(read('verified'))==16
assert read('metrics')['mount']['shin_max_error_mm']<1e-5
browser=read('browser')
counts=read('mesh-counts')
assert counts.keys()==browser.keys()=={'king','rook','knight','bishop','magic'}
pairs=0
for name,meshes in counts.items():
    check=read(name+'-check')
    assert check and not any(check.values()),(name,check)
    pairs+=len(check)
    for key,row in read(name+'-contact').items():
        if 'self_pairs' in row:
            assert not row['self_pairs']
        if name=='magic' and key=='book':
            assert row['min_mm']>4
        else:
            assert 0<row['min_mm']<=.2,(name,key,row)
    actual=browser[name]
    assert actual['actual']['triangles']==sum(meshes.values())
    assert not actual['validator']['numErrors'] and not actual['actual']['error']
    assert not actual['errors']
    for ext in ('.blend','.glb','-browser.png'):
        assert (out/(name+ext)).stat().st_size
ride=read('ride')
assert len(ride)==29 and not any(ride.values())
levels=read('bishop-contact')['crozier']['levels']
assert len(levels)==9 and all(not x['pairs'] and 0<x['min_mm']<=.2 for x in levels)
print('OK',len(counts),'scenes',pairs,'pose checks',len(ride),'riding checks',len(levels),'levels')
with (out/'SHA256SUMS.txt').open('w',encoding='utf-8') as sums:
    for p in sorted(out.rglob('*')):
        if not p.is_file() or p.name=='SHA256SUMS.txt':continue
        with p.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        print(digest,p.relative_to(out).as_posix(),sep='  ',file=sums)
