"""Verify per-phalanx anatomy, master identity and rigid regions of the leg."""
import sys,json
from pathlib import Path
import numpy as np
from riding import SCALE,SHIFT,HIP,KNEE,joints
out=Path(sys.argv[1])
report={}
def lengths(d,k):
    return np.linalg.norm(np.diff(d[k]['paths'],axis=1),axis=2)

for label in ['king','bishop','magic','rook','knight']:
    name='bishop' if label=='magic' else label
    n=name+('_rider' if name=='knight' else '_body')
    scale=SCALE if name=='knight' else 1
    ref=json.loads((out.parent/'m3b-r4'/(n+'-joints.json')).read_text())
    raw=json.loads((out/('magic-joints.json' if label=='magic' else n+'-joints.json')).read_text())
    expected=lengths(ref,'L')
    if expected[1].sum()>expected[3].sum():
        expected[[1,3]]=expected[[3,1]]
    a,b=[lengths(raw,k) for k in 'LR']
    error=float(np.abs(a-b).max())
    assert error<1e-6 and np.allclose(a,expected,atol=1e-6,rtol=0)
    assert a[0].sum()<a[1].sum()<a[3].sum()<a[2].sum()
    data=report[label]=dict(scale=scale,max_segment_delta_mm=error,
        left_mm=(a.sum(1)*scale).tolist(),right_mm=(b.sum(1)*scale).tolist(),props={})
    for p in out.glob(label+'_'+name+'_*.npz'):
        key=p.stem[len(label)+1:]
        master=np.load(out/'masters'/(key+'.npz'))
        placed=np.load(p)
        R=placed['rotation']
        assert np.allclose(R.T@R,np.eye(3)) and np.linalg.det(R)>.99999
        assert np.array_equal(placed['f'],master['f'])
        delta=np.abs(master['v']@R.T+placed['offset']-placed['v']).max()
        assert delta<1e-6
        data['props'][key]=dict(rotation=R.tolist(),offset_mm=placed['offset'].tolist(),error_mm=float(delta))
    from pose import arm
    posed={}
    for side in 'LR':
        j=raw[side]
        xyz=np.array(j['paths'])
        if not (name=='king' and side=='L'):
            xyz=arm(xyz.reshape(-1,3),j,name,side)[0].reshape(xyz.shape)
        xyz*=scale
        if name=='knight':xyz+=SHIFT
        posed[side]=dict(paths=xyz.tolist(),scales=(np.array(j['scales'])*scale).tolist())
        delta=np.abs(lengths(posed,side)-expected*scale).max()
        assert delta<1e-6,(label,side,delta)
        data[side+'_world_error_mm']=float(delta)
    (out/(label+'-world-joints.json')).write_text(json.dumps(posed,indent=2))
    assert len(data['props'])==(1 if name=='king' else 2)

r=np.load(out/'knight_rider-figure.npz')['v'].astype(float)
v=np.load(out/'knight_figure.npz')['v']
knee,rot=joints()
a=r[:,2]<15.6
fixed=(abs(r[a])*[1,0,0]+r[a]*[0,1,1]-KNEE)*SCALE+knee
fixed[:,0]*=np.sign(r[a,0])
err=float(abs(v[a]-fixed).max())
assert err<1e-5
report['mount']=dict(standing_mm=float(r[:,2].max()*SCALE),seated_mm=float(v[:,2].max()),
    hip_mm=(HIP*SCALE+SHIFT).tolist(),knee_mm=knee.tolist(),shin_vertices=int(a.sum()),
    shin_max_error_mm=err,thigh_axis_mm=float(np.linalg.norm(knee-HIP*SCALE-SHIFT)))
(out/'metrics.json').write_text(json.dumps(report,indent=2))
print(report['mount'])
