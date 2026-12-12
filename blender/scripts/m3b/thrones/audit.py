"""Read-only audit of inputs and regression checks for R8."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'mantles'))
from check_fit import previous,read,sha

out=Path(sys.argv[-1])
names=['king','queen']
previous(out.parent/'m3a',{'measurements/interface-proxies.json'})
previous(out.parent/'m3b',{'rest/'+n+'_throne.blend' for n in names})
previous(out.parent/'m3b-r3',{n+'_body-profile.json' for n in names})
previous(out.parent/'m3b-r4',{n+'_body'+suffix for n in names for suffix in ['.blend','-figure.npz']}
         |{'queen_body-joints.json','queen_body-sleeveL.npz','queen_body-sleeveR.npz'})
previous(out.parent/'m3b-r5c',{'king_cloak-clean.npz','king_cloak-rest.npz'})
assert read(out/'source-integrity.json')['identical']
for n in names:
    k=n+'_throne'
    src=read(out/'before.json')[k]
    geo=read(out/'surface.json')[n]
    saved=read(out/'topology.json')[k]
    assert geo['boundary']==geo['invalid']==geo['orientation']==0
    for field in ('vertices','faces','uv_layers','winding','boundary','invalid'):
        assert src[field]==saved[field]
    assert not saved['self_pairs'] and saved['patch_mm']<.015
    if n=='king':
        assert saved['materials']==src['materials'] and len(saved['images'])==3
    fit=read(out/(n+'-fit.json'))
    checks=read(out/'contacts.json')[n]
    assert fit['width']>=fit['minimum'][0] and fit['depth']>=fit['minimum'][1]
    assert fit['floor_samples']==17061 and fit['floor'][1]-fit['floor'][0]<1
    assert fit['back'][0]>0 and min(fit['base_samples'])>0 and fit['side_gap']>0
    assert checks['rises']==fit['rise']==[0]*41 and checks['feet']==[0,0]
    for s in 'LR':
        foot=fit['feet'][s]
        assert abs(foot['sole'])<.01 and foot['near']>0 and foot['gap']>.1 and not foot['hits']
        if n=='queen':
            hand=fit['hands'][s]
            assert .05<hand['min_mm']<.2 and hand['near']>0 and hand['tip_overhang']>0
            assert hand['sweep']==checks[s]['sweep']==[0]*13 and checks[s]['min_gap']>.05
    if n=='king':
        assert checks['undraped']['hits']>0 and checks['undraped']['bottom']<0
        print('POSE_DEPENDENT: standing cloak cannot translate rigidly')
    web=read(out/'browser.json')[k]
    assert web['actual']['triangles']==saved['faces'] and not web['errors']
    assert web['actual']['error']==web['validator']['numErrors']==web['validator']['numWarnings']==0
    print(n,'self',len(geo['pairs']),'-> 0, side margin',fit['side_gap'])
for k in ('review','sections','hands'):
    assert (out/(k+'.png')).stat().st_size>10000
files=[p for p in sorted(out.rglob('*')) if p.is_file() and p.name not in ('SHA256SUMS.txt','audit.log')]
(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in files))
print('PASS',len(files),'hashes')
