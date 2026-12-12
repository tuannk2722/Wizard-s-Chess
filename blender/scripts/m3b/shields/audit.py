"""Final regression gates for R7 including independent input digests."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from check_fit import read,sha,previous

out=Path(sys.argv[-1])
names=['rook_shield','knight_shield']
previous(out.parent/'m3b',{'rest/'+name+'.blend' for name in names})
previous(out.parent/'m3b-r4',{name+'-'+file for name in ['rook_body','knight_rider']
    for file in ['figure.npz','joints.json','sleeveL.npz']})
assert read(out/'source-integrity.json')['identical']
for name in names:
    raw=read(out/'before.json')[name]
    mesh=read(out/'topology.json')[name]
    assert mesh['boundary']==mesh['invalid']==mesh['winding']==0
    assert mesh['vertices']==raw['vertices'] and mesh['faces']==raw['faces']
    fit=read(out/'fit.json')[name]
    assert 0<fit['patch_mm']<.032 and fit['delta']<.00001
    assert fit['initial_hits']>0 and fit['self']==0 and fit['sample_min']>.05
    assert len(fit['sweep'])==55 and all(n==0 for _,n in fit['sweep'])
    assert len(fit['before'])==len(fit['after'])==2
    assert all(a['depth']>b['depth'] and a['height']>0 for b,a in zip(fit['before'],fit['after']))
    oval=read(out/'oval.json')[name]
    assert oval['hits']==0 and oval['rays']==3600
    web=read(out/'browser.json')[name]
    assert web['actual']['triangles']==mesh['faces'] and not web['errors']
    assert web['actual']['error']==web['validator']['numErrors']==web['validator']['numWarnings']==0
    print(name,'intersections',len(fit['original_pairs']),'->',fit['self'],'sample gap',fit['sample_min'])
files=[p for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('SHA256SUMS.txt','audit.log')]
(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in files))
print('PASS',len(files),'hashes')
