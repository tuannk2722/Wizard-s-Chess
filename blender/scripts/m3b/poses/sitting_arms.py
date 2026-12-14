"""Reframe the original R4 upper arms and sleeves along seated elbow curves."""
import json
import numpy as np
from riding import ease

def unit(p):
    return p/np.linalg.norm(p,axis=-1,keepdims=True)

def bend(root,side,points,posed,sleeve):
    # Ring stations come from the R4 arm builder. Each side has its own wrist frame.
    j=json.loads((root/'king_body-joints.json').read_text())[side]
    src=np.load(root/'king_body-figure.npz')
    B=np.array(j['frame'])
    O=np.array(j['W'])
    arm=src[side+'arm'][-58*112:]
    w=src[side+'wrist']
    rings=((src['v'][arm]-O)@B).reshape(58,112,3).mean(1)
    wrist=((src['v'][w]-O)@B).mean(0)
    start=j['start']
    sign=1 if side=='L' else -1
    A=np.array([12.75*sign,-.7,59.75])
    if sign>0:
        C,D,E=[16.6,-4.4,46.8],[15.8,-10.5,51.],[14.36,-18.49,47.31]
    else:
        C,D,E=[-16.8,-3.5,43.8],[-19.,-11.3,49.1],[-19.22,-19.44,50.23]
    C,D,E=map(np.array,(C,D,E))
    t=np.linspace(0,1,301)[:,None]
    curve=(1-t)**3*A+3*t*(1-t)**2*C+3*t*t*(1-t)*D+t**3*E
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
    lengths/=lengths[-1]
    axis=unit(np.gradient(curve,axis=0))
    # Minimal rotation along the bend, then blend back to the posed wrist.
    u=[unit(B[:,0]-axis[0]*np.dot(B[:,0],axis[0]))]
    for v in axis[1:]:u.append(unit(u[-1]-v*np.dot(u[-1],v)))
    u=np.asarray(u)
    h=np.cross(axis,u)*np.linalg.det(B)
    local=(points-O)@B
    x,y,z=local.T
    tau=(z-start)/(wrist[2]-start)
    for i in (0,1):
        local[:,i]-=np.interp(z,np.r_[rings[:,2],wrist[2]],np.r_[rings[:,i],wrist[i]])
    def interp(p):
        return np.column_stack([np.interp(tau,lengths,col) for col in p.T])
    c=interp(curve)+np.maximum(0,z-wrist[2])[:,None]*axis[-1]
    # The two transverse axes turn with the tangent. Preserve the sewn shoulder seam.
    v=interp(u)*x[:,None]+interp(h)*y[:,None]
    if sleeve:
        v*=.89
    q=c+v
    weight=ease((tau-.28)/.29)
    weight*=1-ease((tau-.57)/.425)
    return posed+weight[:,None]*(q-posed)

def arms(root,key,b,ref):
    if key=='figure':
        src=np.load(root/'king_body-figure.npz')
        for side in 'LR':
            ids=ref[side+'arm'][-58*112:]
            original=src[side+'arm'][-58*112:]
            b[ids]=bend(root,side,src['v'][original],b[ids],False)
    elif key.startswith('sleeve'):
        src=np.load(root/('king_body-'+key+'.npz'))
        b=bend(root,key[-1],src['v'],b,True)
    return b
