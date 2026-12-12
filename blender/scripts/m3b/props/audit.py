"""Verify R9 evidence, input digests and known interference controls."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from check_fit import read,sha,previous

out=Path(sys.argv[-1])
sources={}
for item in read(out/'dimensions.json').values():
    folder,file=item['file'].split('/',1)
    sources.setdefault(folder,set()).add(file)
sources['m3b-r4']={k+'-figure.npz' for k in ('king_body','rook_body','bishop_body','knight_rider')}
sources['m3b-r4'].update({'bishop_body-joints.json','bishop_body-sleeveL.npz','bishop_body-sleeveR.npz','rook_body.blend'})
sources['m3b-r3']={'king_body-profile.json'}
sources['m3b-r5c']={'king_cloak-clean.npz','bishop_cope-rest.npz','bishop_cope-clean.npz'}
sources['m3b-r6d']={'flanks.npy','belly.json','horse-closed.npz','seat-closed.npz','seat-round.npy','horse-round.npy'}
sources['m3b-r7'].update({n+'_shield'+suffix for n in ['rook','knight'] for suffix in ['.npz','-gauge.npz','-saved.npy']})
for k,v in sources.items():
    print(k,previous(out.parent/k,v))
assert read(out/'source-integrity.json')['identical']
fit=read(out/'fit.json')
for name,side in [('book','L'),('crozier','R')]:
    section=fit[name]
    for k in ['figure','sleeve'+side]:
        assert section[k]['sweep']==[0]*21
    assert .05<section['figure']['gap']<.15 and section['figure']['near']>0
    assert section['sleeve'+side]['gap']>0
    n='bishop_'+name
    web=read(out/'browser.json')[n]
    assert not web['errors'] and web['actual']['error']==0
    assert web['validator']['numErrors']==web['validator']['numWarnings']==0
    assert web['actual']['triangles']==sum(read(out/'mesh-counts.json')[n].values())
assert min(fit['book']['figure']['near_sides'])>0
assert fit['horizontal_separation']>0
for state in ['v','open']:
    assert all(len(row)==8 and not any(row[:3]) for row in fit[state].values())
    assert any(row[-1] for row in fit[state].values())
c=read(out/'clearance.json')
assert len(c['rook']['clear'])==17
assert c['knight']['clear']==list(range(13))
assert all(c['knight']['hits']['frameL-ornament'][:4])
files=[p for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('SHA256SUMS.txt','audit.log')]
(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in files))
print('PASS',len(files),'hashes')
