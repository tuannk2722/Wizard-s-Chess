"""R9c. Rigid boot and shin, femur rotation about the hip, local joint blends."""
import sys
from pathlib import Path
import numpy as np
SCALE=.82
SHIFT=np.array([0.,-.35,16.48])
KNEE=np.array([4.,3.6,18.45])
HIP=np.array([3.75,3.55,35.55])

def ease(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def joints():
    from scipy.spatial.transform import Rotation
    a=(KNEE-HIP)*SCALE
    hip=HIP*SCALE+SHIFT
    b=np.array([13.85,-4.65,0])-hip
    b[2]=-np.sqrt(a@a-b[:2]@b[:2])
    axis=np.cross(a,b)
    rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*np.arccos((a@b)/(a@a)))
    return hip+b,rot

def horse(v):
    x,y,z=v.T
    # The same continuous map on horse and detachable textile retains the fitted surface.
    side=1.065+.085*ease((33-z)/10)*ease((z-12)/8)
    return np.c_[x*side,y*1.29+3.7*ease((y-6)/11),z*1.03]

def shorten_horse_55mm(v, obj_name='horse', front_info=None, front_pull=8.85, rear_pull=4.50, neck_pitch_deg=7.5):
    """Shorten horse and rear/front saddlecloth along Y (mm) from 68.35 mm to 55.00 mm.

    Keeps the central rider/stirrup zone Y in [-10.5, +9.5] mm untouched.
    """
    if obj_name not in ('horse', 'seat'):
        return v.copy(), front_info

    out = v.astype(float, copy=True)
    y = out[:, 1]
    z = out[:, 2]

    if rear_pull > 0.0:
        t_croup = ease((y - 9.5) / (25.0 - 9.5))
        t_tail = ease((y - 21.0) / (29.48 - 21.0))
        out[:, 1] -= rear_pull * (0.62 * t_croup + 0.38 * t_tail)

    if front_pull > 0.0:
        if neck_pitch_deg > 0.0 and obj_name == 'horse':
            pivot_y, pivot_z = -19.0, 30.0
            w = ease((-y - 14.5) / 10.0) * ease((z - 22.0) / 14.0)
            theta = np.radians(neck_pitch_deg) * w
            dy_p = out[:, 1] - pivot_y
            dz_p = out[:, 2] - pivot_z
            cos_t, sin_t = np.cos(theta), np.sin(theta)
            out[:, 1] = pivot_y + dy_p * cos_t + dz_p * sin_t
            out[:, 2] = pivot_z - dy_p * sin_t + dz_p * cos_t

        y_curr = out[:, 1]
        if obj_name == 'horse':
            current_min_y = float(y_curr.min())
            remaining_pull = max(0.0, (-38.87 + front_pull) - current_min_y)
            front_info = (current_min_y, remaining_pull)
        else:
            current_min_y, remaining_pull = front_info if front_info is not None else (-38.87, front_pull)

        if remaining_pull > 0.0:
            span = max(1.0, abs(current_min_y) - 10.5)
            u = ease((-y_curr - 10.5) / span)
            u2 = np.clip((-y_curr - 10.5) / span, 0.0, 1.0)
            out[:, 1] += remaining_pull * (0.45 * u + 0.55 * (u2 ** 1.15))

    if obj_name == 'horse':
        z_min = float(out[:, 2].min())
        if z_min < 0.0:
            out[:, 2] -= z_min

    return out, front_info

def tack(out,publish):
    sys.path.insert(0,str(Path(__file__).parent.parent/'saddle'))
    from proportions import assets
    originals=dict(assets(out.parent/'m3b-r6d'))
    front_info=None
    for key in ('horse','seat'):
        v,f=originals[key]
        a=horse(v)
        x,y,z=a.T
        crest=ease((4-y)/6)*ease((y+10)/4)*ease((z-39)/5)
        y-=1.1*crest
        z-=2.17*crest
        a,front_info=shorten_horse_55mm(a,key,front_info)
        publish(key,a,f,'R6d',v)
    knee,_=joints()
    boot=knee-KNEE*SCALE
    for side,sign in [('L',1),('R',-1)]:
        v,f=originals['frame'+side]
        a=v.copy()
        mid=boot[0]+5.61*SCALE
        a[:,0]=sign*(mid+(v[:,0]*sign-16.92)*.505)
        a[:,1]=boot[1]+.36+(v[:,1]+3.51)*.56
        a[:,2]=boot[2]-.055+(v[:,2]-15.85)*.541
        publish('frame'+side,a,f,'R6d',v)
        v,f=originals['strap'+side]
        top=a[:,2].max()
        end=horse(v[-8:]).mean(0)
        y=boot[1]+.36
        controls=np.array([[mid,y,top-.04],[mid,y,top+.42],[mid-1.2,y,top+1.08],
            [mid-2.7,y,top+1.72],[11.61,y+.85,top+2.9],[10.67,y+1.46,top+4.15],
            [10.,-4.76,38.18],[9.5,-4.61,38.9],[abs(end[0]),end[1],end[2]]])
        controls[:,0]*=sign
        a=v.reshape(-1,8,3)
        a=(a-a.mean(1,keepdims=True))*[.65,.72,1]+controls[:,None,:]
        publish('strap'+side,a.reshape(-1,3),f,'R6d',v)

def assets(out):
    for n in ['horse','seat','frameL','frameR','strapL','strapR']:
        data=np.load(out/'masters'/(n+'.npz'))
        yield n,(data['v'],data['f'])

def mount(v,robe,data):
    knee,rot=joints()
    mask=v[:,2]<39.41
    for side in 'LR':mask[data[side+'arm']]=False
    p=v[mask].copy()
    sign=np.sign(p[:,0])
    p[:,0]=abs(p[:,0])
    x,y,z=p.T
    body=p*SCALE+SHIFT
    shin=(p-KNEE)*SCALE+knee
    thigh=rot.apply((p-HIP)*SCALE)+HIP*SCALE+SHIFT
    blend=ease((z-15.6)/5.9)[:,None]
    pose=shin*(1-blend)+thigh*blend
    weight=ease((38.8-z)/7.8)*ease((x+.02)/(2.65*ease((z-28)/4)+.01))
    q=body+(pose-body)*weight[:,None]
    q[:,2]+=(.005+1.22*ease((3-q[:,1])/4))*ease((8-x)/3)*ease((39-z)/5)*ease((z-25)/5)
    q[:,0]*=sign
    v[mask]=(q-SHIFT)/SCALE
    x,y,z=robe.T.copy()
    d=(39.41-z)/(39.41-12.71)
    side=ease((abs(x)-1)/8)
    robe[:,0]=x*(1+.66*(1-(1-d)**2.4))
    robe[:,1]=y-(1.2+5.8*side)*(1-(1-d)**1.64)
    robe[:,2]=z+(39.41-z)*(.85-.208*side)
    robe[:,2]+=1.45*ease((9-abs(x))/5)*ease((-y+1)/3)*d
    return SHIFT
