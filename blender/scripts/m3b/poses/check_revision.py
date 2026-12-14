"""Check the scoped R9d reports and hash the delivery."""
import hashlib,json,sys
from pathlib import Path

out=Path(sys.argv[1])
def read(name):
    return json.loads((out/(name+'.json')).read_text(encoding='utf-8'))

assert read('source-integrity')['identical']
assert len(read('verified'))==7
browser=read('browser')
counts=read('mesh-counts')
assert counts.keys()==browser.keys()=={'king','rook','knight'}
for name,meshes in counts.items():
    row=browser[name]
    assert row['actual']['triangles']==sum(meshes.values())
    assert not row['actual']['error'] and not row['errors']
    assert not row['validator']['numErrors'] and not row['validator']['numWarnings']
    assert not read('fit')[name]['self']
    if name!='king':
        gaps=read(name+'-gaps')
        assert not gaps['hand'] and not gaps['sleeve']
        assert 0<gaps['after'][0]<=gaps['after'][2]<gaps['before'][2]
        assert all(0<a<=b for a,b in zip(read('fit')[name]['new'],read('fit')[name]['old']))
for key,num in [('king-check',8),('rook-check',12),('knight-check',12),('ride',29),('local',7)]:
    rows=read(key)
    assert len(rows)==num and not any(rows.values()),key
gap=read('seat-gap')
for key in ['thigh','knee','calf']:
    assert all(0<a<b for a,b in zip(gap['after'][key],gap['before'][key]))
with (out/'SHA256SUMS.txt').open('w',encoding='utf-8') as sums:
    for p in sorted(out.rglob('*')):
        if not p.is_file() or p.name=='SHA256SUMS.txt':continue
        with p.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        print(digest,p.relative_to(out).as_posix(),sep='  ',file=sums)
print('OK',len(browser),'scenes')
