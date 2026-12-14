"""Compare the R11b and current cross sections under the same local sampling scheme."""
import json,sys
from pathlib import Path
import numpy as np
from enthrone import chair

def cuts(v,f,axis,p,q):
    i,j=[k for k in range(3) if k!=axis]
    for k,l in [(i,p),(j,q)]:
        below=(v[:,k]<l)[f]
        f=f[below.any(1)&~below.all(1)]
    a,b,c=v[f].transpose(1,0,2)
    u=b-a
    w=c-a
    det=u[:,i]*w[:,j]-w[:,i]*u[:,j]
    with np.errstate(invalid='ignore',divide='ignore'):
        t=((p-a[:,i])*w[:,j]-(q-a[:,j])*w[:,i])/det
        s=((q-a[:,j])*u[:,i]-(p-a[:,i])*u[:,j])/det
        m=(t>=0)&(s>=0)&(s+t<=1)
        return np.sort((a[:,axis]+t*u[:,axis]+s*w[:,axis])[m])

def sample(v,f,k):
    # The central line crosses the seat and back. The armrests have two walls each.
    bottom=cuts(v,f,2,.21,-2.17)
    back=cuts(v,f,1,.21,52.4 if k else 46.4)
    width=cuts(v,f,0,-4.11,36.28 if k else 26.28)
    assert len(width)>=4 and len(back)>=2 and len(bottom)>=2
    return dict(xyz=np.ptp(v,axis=0).round(4).tolist(),
                seat=round(float(bottom[-1]-bottom[-2]),4),
                back=round(float(back[-1]-back[0]),4),
                walls=np.diff(width)[[0,-1]].round(4).tolist())

out=Path(sys.argv[1])
res={}
for n in ['king','queen']:
    k=n=='king'
    src=out.parent/'m3b-r8'
    a=np.load(src/(n+'-saved.npy'))
    f=np.load(src/(n+'_throne.npz'))['f']
    res[n]=dict(old=json.loads((out.parent/'m3b-r11b/walls.json').read_text())[n]['new'],
                new=sample(chair(a,k),f,k))
print(res)
(out/'walls.json').write_text(json.dumps(res,indent=2))
