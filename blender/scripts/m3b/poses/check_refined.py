"""Check the scoped R9e reports and hash the delivery."""
import hashlib,json,sys
from pathlib import Path

out=Path(sys.argv[1])
def read(name):
    return json.loads((out/(name+'.json')).read_text(encoding='utf-8'))

assert read('source-integrity')['identical']
assert len(read('verified'))==8
browser=read('browser')
counts=read('mesh-counts')
assert counts.keys()==browser.keys()=={'king','rook','knight'}
for name,meshes in counts.items():
    row=browser[name]
    assert row['actual']['triangles']==sum(meshes.values())
    assert not row['actual']['error'] and not row['errors']
    assert not row['validator']['numErrors'] and not row['validator']['numWarnings']
for key in ('strapL','strapR','king_sword','knight_spear','knight_shield','rook_shield'):
    data=read(key+'-validation')
    assert not data['self_pairs'] and data['changed']>0,key
    if key.endswith('_shield'):
        assert 0<data['after'][0]<=data['after'][-1]<data['before'][0]
for row in read('tension').values():
    assert not row['join'] and max(row['top_mm'],row['foot_mm'])<.002
    assert all(row['after'][k]<row['before'][k] for k in ('turn','ratio'))
a,b=read('masters/dimensions')['knight_spear']['width_range']
assert max(y-x for x,y in zip(a,b))<.001
for key,num in [('king-check',8),('rook-check',12),('knight-check',12),('ride',29)]:
    rows=read(key)
    assert len(rows)==num and not any(rows.values()),key
with (out/'SHA256SUMS.txt').open('w',encoding='utf-8') as sums:
    for p in sorted(out.rglob('*')):
        if not p.is_file() or p.name=='SHA256SUMS.txt':continue
        with p.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        print(digest,p.relative_to(out).as_posix(),sep='  ',file=sums)
print('OK',len(browser),'scenes')
