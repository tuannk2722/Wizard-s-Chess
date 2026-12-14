"""R9d uses R9c as immutable input. Only write changed objects and their dependencies."""
import sys,json,shutil
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from riding import SCALE,SHIFT,KNEE,HIP,ease

out=Path(sys.argv[1])
prior=out.parent/'m3b-r9c'
lib=out/'masters'

def prepare():
    for n in ('king','rook','knight'):
        for k in ('figure','sleeveL','sleeveR','cape',n+'_spear',n+'_sword'):
            p=prior/(n+'_'+k+'.npz')
            if p.exists():shutil.copyfile(p,out/p.name)
    for k in ('horse','seat','rook_sword','knight_spear'):
        shutil.copyfile(prior/'masters'/(k+'.npz'),lib/(k+'.npz'))

def place(name,key,v,f):
    p=np.load(prior/(name+'_'+key+'.npz'))
    r,t=p['rotation'],p['offset']
    np.savez(lib/(key+'.npz'),v=v,f=f)
    np.savez(out/(name+'_'+key+'.npz'),v=v@r.T+t,f=f,rotation=r,offset=t)

def king():
    d=np.load(prior/'masters/king_sword.npz')
    v=d['v'].copy()
    z=v[:,2]
    # Keep the upper silhouette and decorative end intact. Shorten the visible gap.
    z+=1.48*ease((-z-3.48)/2.84)
    place('king','king_sword',v,d['f'])

def legs():
    data=dict(np.load(prior/'knight_rider-figure.npz'))
    v=data['v'].astype(float)
    upper=np.load(prior/'knight_figure.npz')['v']
    target=upper.copy()
    mask=v[:,2]<39.41
    for side in 'LR':mask[data[side+'arm']]=False
    p=v[mask].copy()
    sign=np.sign(p[:,0])
    p[:,0]=abs(p[:,0])
    x,y,z=p.T
    hip=HIP*SCALE+SHIFT
    a=(KNEE-HIP)*SCALE
    b=np.array([12.05,-6.29,0])-hip
    b[2]=-np.sqrt(a@a-b[:2]@b[:2])
    knee=hip+b
    axis=np.cross(a,b)
    rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*np.arccos((a@b)/(a@a)))
    body=p*SCALE+SHIFT
    tilt=Rotation.from_euler('y',-.127)
    ankle=np.array([4.8,4.7,4.8])
    translation=knee+tilt.apply((ankle-KNEE)*SCALE)-ankle*SCALE
    shin=tilt.apply((p-KNEE)*SCALE)+knee
    boot=p*SCALE+translation
    shin=boot+(shin-boot)*ease((z-4.4)/4.6)[:,None]
    thigh=rot.apply((p-HIP)*SCALE)+hip
    blend=ease((z-15.6)/5.9)[:,None]
    pose=shin*(1-blend)+thigh*blend
    weight=ease((38.8-z)/7.8)*ease((x+.02)/(2.65*ease((z-28)/4)+.01))
    q=body+(pose-body)*weight[:,None]
    q[:,2]+=(.005+1.22*ease((3-q[:,1])/4))*ease((8-x)/3)*ease((39-z)/5)*ease((z-25)/5)
    fit=ease((12-q[:,0])/3)*ease((q[:,0]-3.5)/3.5)*ease((q[:,2]-34)/4)*ease((43-q[:,2])/2.6)*ease((1-q[:,1])/3)
    q[:,0]+=.37*fit
    q[:,2]+=.31*fit
    q[:,0]*=sign
    target[mask]=q
    data['v']=target
    np.savez(out/'knight_figure.npz',**data)
    cloth=np.load(prior/'knight_fabric.npz')['v']
    np.savez(out/'knight_fabric.npz',v=cloth)
    old=json.loads((prior/'metrics.json').read_text())['mount']
    delta=translation-(np.array(old['knee_mm'])-KNEE*SCALE)
    report=dict(knee=knee.tolist(),old_knee=old['knee_mm'],translation=delta.tolist(),
                thigh=float(np.linalg.norm(b)),hip=hip.tolist())
    print(report,flush=True)
    (out/'leg.json').write_text(json.dumps(report,indent=2))
    for side,sg in [('L',1),('R',-1)]:
        for key in ['frame'+side,'strap'+side]:
            d=np.load(prior/'masters'/(key+'.npz'))
            w=d['v'].copy()
            factor=1 if key.startswith('frame') else ease((39.1-w[:,2])/7)[:,None]
            w+=factor*delta*[sg,1,1]
            if key.startswith('strap'):
                rows=w.reshape(-1,8,3)
                for row,(cx,cy,cz) in zip(rows[-4:],[(10.66,-7.52,32.7),(10.14,-6.89,36.7),(9.96,-6.29,37.74),(9.39,-6.,38.45)]):
                    row+=[sg*cx,cy,cz]-row.mean(0)
            np.savez(lib/(key+'.npz'),v=w,f=d['f'])

if __name__=='__main__':
    for key in sys.argv[2:]:
        {'prepare':prepare,'legs':legs,'king':king}[key]()
