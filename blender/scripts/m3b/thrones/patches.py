"""Small reversible repairs at folded triangles. Geometry in scene millimetres."""
import numpy as np

def unfold(data,pairs):
    raw=data['v']
    v,inv=np.unique(raw,axis=0,return_inverse=True)
    inv=inv.reshape(-1)
    f=inv[data['f']]
    updated=v.copy().astype(float)
    for rows in pairs:
        p,q,r=v[f[rows]].astype(float).transpose(1,0,2)
        normal=np.cross(q-p,r-p).sum(0)
        normal/=np.linalg.norm(normal)
        local=f[np.isin(f,np.unique(f[rows])).any(1)]
        p,q,r=updated[local].transpose(1,0,2)
        flipped=local[np.cross(q-p,r-p)@normal<0]
        assert len(flipped)==1
        ids=flipped[0]
        # Gradient of signed projected double area, orthogonal to the normal.
        for _ in range(8):
            p,q,r=updated[ids]
            area=np.dot(np.cross(q-p,r-p),normal)
            if area>=.0004:
                break
            grad=np.cross(np.array([q-r,r-p,p-q]),normal)
            updated[ids]+=(.0006-area)*grad/np.sum(grad**2)
        p,q,r=updated[local].transpose(1,0,2)
        assert (np.cross(q-p,r-p)@normal>0).all()
    delta=(updated-v)[inv]
    assert np.linalg.norm(delta,axis=1).max()<.05
    return delta
