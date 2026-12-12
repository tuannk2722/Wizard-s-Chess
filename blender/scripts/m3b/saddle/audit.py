"""Regression checks for the isolated horse study and preservation of inputs."""
from pathlib import Path
import sys
import json
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from check_fit import read,sha,previous
from tack import recess

def check(out):
    previous(out.parent/'m3b-r4',{'knight_rider-figure.npz'})
    assert sha(out.parent/'m3b/rest/knight_horse.blend')==read(out/'input.json')['sha256']
    assert read(out/'source-integrity.json')['identical']
    fits=read(out/'fit.json')
    boots=read(out/'boots.json')
    parts=read(out/'topology.json')
    assert len(parts)==6 and fits['away_from_rim']==0
    drape=(out/'dimensions.json').exists() or (out/'belly.json').exists()
    if (out/'belly.json').exists():
        from belly import round_sides,fuller
        from proportions import assets
        wide=read(out/'belly.json').get('stage')=='R6d'
        base=out.parent/('m3b-r6c' if wide else 'm3b-r6b')
        if wide:
            previous(base,{'belly.json','horse-round.npy','seat-round.npy'})
        previous(base,{'horse-closed.npz','flanks.npy','seat-closed.npz','views/body3.png'})
        shapes=dict(assets(out))
        for name,(v,f) in assets(base):
            actual,faces=shapes[name]
            if name in ('horse','seat'):
                v=fuller(v,1.14) if wide else round_sides(v,.52 if name=='horse' else .19)
            assert np.array_equal(actual,v) and np.array_equal(f,faces)
    if drape:
        assert fits["rim_pairs"]==0
        assert .05<fits['bedding'][0]<=fits['bedding'][1]<.2
        assert fits['bedding'][2]<.4
        previous(out.parent/'m3b-r6',{'horse.npz','horse-closed.npz','seat-closed.npz','views/profile.png','views/angle.png'})
        assert sha(out/'horse.npz')==sha(out.parent/'m3b-r6/horse.npz') or np.array_equal(
            np.load(out/'horse.npz')['v'],np.load(out.parent/'m3b-r6/horse.npz')['v'])
    else:
        assert all(.09<g<.11 for g in fits['bedding'])
    for key,m in parts.items():
        assert fits[key]['self']==m['invalid']==m['winding']==m['boundary']==0
    for side in ('L','R'):
        for key in ('frame'+side,'strap'+side):
            assert fits[key]['horse']==fits[key]['seat']==0
        assert fits['frame'+side]['toe']==1350
        assert max(fits['strap'+side]['gaps'])<.1
        assert len(boots[side]['sweep'])==22
        assert all(sum(row[1:])==0 for row in boots[side]['sweep'])
        assert .04<boots[side]['minimum']<.06 and boots[side]['near']>0
    assert all(boots['hooves'])
    raw=np.load(out/'horse.npz')['v']
    protected=np.ones(len(raw),bool)
    x,y,z=raw.T
    protected[(abs(x)>11.85)&(abs(y+3.51)<5.3)&(z>10)&(z<36)]=False
    seen=np.zeros(len(raw),bool)
    for name in ('horse','seat'):
        d=np.load(out/(name+'-closed.npz'))
        v=d['v']
        if name=='horse' and not drape:
            v=recess(v)
        i=d['source']
        mask=i<len(raw)
        selected=i[mask]
        seen[selected]=True
        if drape:
            from blanket import chart
            assert np.allclose(chart(raw[selected].astype(float)),chart(v[mask]),atol=.00001)
            if name=='seat':
                for side in (1,-1):
                    assert np.count_nonzero((v[:,0]*side>9)&(v[:,2]<17))>1000
        else:
            assert np.array_equal(raw[selected][protected[selected]],v[mask][protected[selected]])
    assert seen.all()
    print('source vertices accounted for',seen.sum(),'of',len(raw))
    glb=read(out/'browser.json')['knight_horse']
    assert not glb['errors'] and glb['actual']['error']==0
    assert glb['actual']['triangles']==sum(mesh['faces'] for mesh in parts.values())
    assert glb['validator']['numErrors']==glb['validator']['numWarnings']==0
    files=[p for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('SHA256SUMS.txt','audit.log')]
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in files))
    print('PASS',len(files),'hashes')

if __name__=='__main__':
    check(Path(sys.argv[1]))
