"""Seated garment paths, joints and carved furniture in scene millimetres."""
import numpy as np
from riding import ease

REST=4.40

def chair(v,k):
    x,y,z=v.T
    # Keep the full centre of the cushion. Reduce the return beyond each inner wall.
    xx=np.sign(x)*np.interp(abs(x),[0,15,30],[0,14.45 if k else 14.3,22.6 if k else 22.4])
    if k:
        yy=np.interp(y,[-24,-19,18.5,28],[-16.1,-13,8.95,14.0])
    else:
        yy=np.interp(y,[-19,-14,11,19],[-13.1,-9,11.0,15.3])
    if k:
        xx+=np.sign(x)*ease((abs(x)-10)/5)*ease((z-39)/7)*1.4
        yy+=ease((abs(x)-11)/5)*ease((z-39)/7)*ease((y+10)/12)*3.
    else:
        yy+=.44*ease((y-5)/5)
        z=z+.18*ease((z-16)/4)*ease((25-z)/4)-5.64*ease((z-21)/12)*ease((42-z)/6)
    if k:
        z=z+ease((z-22)/4)*ease((34-z)/5)*(.97+.04*yy)
        yy-=.36*ease((y-12)/5)*ease((64-z)/6)
    # Retain the solid R8 base. Close the small depressions under the plinth.
    if k:
        z-=.975*np.minimum(z,2.35)*ease((5-z)/2.6)*ease((18-abs(xx))/2)*ease((12-abs(yy))/2.6)
        # Remove the side offset only on the outer back. Re-level the broad
        # background, retaining the carved deviations from that background.
        original=yy.copy()
        offset=ease((abs(x)-11)/5)*ease((v[:,2]-39)/7)*3
        target=original-offset
        baseline=np.interp(z,[0,10,23,34,48,61,75,84],
                              [11.25,11.04,10.94,11.56,12.07,12.74,13.36,13.48])
        target+=13.28-baseline+.0036*np.minimum(xx**2,264)
        yy+=np.clip((original-7.45)/3.28,0,1)*(target-original)
        # The carved crest ends at the seated shoulder line.
        z=np.interp(z,[0,40,54,83.4888],[0,40,49,62.1])
    else:
        z=np.interp(z,[0,32,50,63.601],[0,32,43.9,53.2])
    # Advance the plinth, blending back into the armrests. The
    # vertical profile accounts for the hem and the turn over the seat edge.
    if k:
        z+=2.08*ease((z-31)/9)*ease((51-z)/7)*ease((4-yy)/6)*ease((abs(xx)-10)/4)
        row=[0,2,6,8.7,9.3,14,19,23,26,27,28,28.5,29]
        edge=np.interp(z,row,[19.32,19.36,19.50,18.61,18.1,18.1,18.1,18.1,18.1,18.,17.52,16.6,14.1])
        ref=np.interp(z,[0,2,10,16,22,26,28,29],[14.8,15.45,15.25,15,14.6,14,13.53,13.35])
        w=ease((-yy-3)/8)*ease((36-z)/7)
    else:
        edge=np.interp(z,[0,4,9,16,20,21],[14.31,14.14,13.99,13.78,13.59,13.48])
        edge+=ease((12.3-abs(xx))/3)*np.interp(z,[0,3,6,10,12,15,18,19,20],[.52,.61,.99,1.55,1.63,1.04,.77,.35,0])
        ref=np.interp(z,[0,6,14,20],[12.44,12.35,12.21,12.15])
        w=ease((-yy-2)/8)*ease((27-z)/6)
    face=-edge+.24*(yy+ref)
    raw_y=yy.copy()
    yy+=w*(face-yy)
    if k:
        # Level the carved outer panels without moving the inner seat.
        rim=np.interp(z,[0,5,11,17,23,32,39,41,44,47,50,54],
                         [21.16,21.16,21,20.82,20.60,20.45,20.53,20.86,21.31,21.13,20.72,20.72])
        u=abs(xx)
        xx+=np.sign(xx)*ease((u-17)/3)*(21.2367-rim)
        xx=np.sign(xx)*np.minimum(abs(xx),21.31145)
        # Carry the front posts through to the front fascia, clear of cloth.
        post=ease((u-13)/3)*ease((z-20)/7)*ease((-raw_y-1)/10)
        front=np.interp(z,[20,25,28,32,36,41,44],[14.8,14.3,13.53,13.05,12.8,12.72,12.6])
        yy+=post*(-18.3+.55*(raw_y+front)-yy)
        # Straight rail, blending into a rising rear fillet.
        rail=ease((u-12)/3)*ease((z-30)/11)
        drop=np.interp(yy,[-19,-15,-11,-8,-5,-2,0,2,4,6],
                           [1.52,1.52,1.27,1.27,1.45,1.82,1.8,1.25,.45,0])
        z-=rail*drop*ease((54-z)/7)
        z+=6.4*np.clip((z-45)/17.1,0,1)
    return np.c_[xx,yy,z]

def queen_arm(p,sleeve=False):
    x,y,z=p.T
    u=abs(x)
    # Forward and downward swing of the upper arm. A second rotation
    # brings the forearm to the rail. The entire hand uses a single frame.
    a=np.deg2rad(73)
    w=ease((u-22)/7)
    pitch=(1-w)*a+w*.20
    yaw=-.24+1.90*w
    c,s=np.cos(pitch),np.sin(pitch)
    ca,sa=np.cos(yaw),np.sin(yaw)
    # Parallel transport around the elbow, then rotate the palm down.
    t=np.linspace(13,53,401)
    f=ease((t-22)/7)
    aa=(1-f)*a+f*.20
    bb=-.24+1.90*f
    basis=np.c_[np.cos(aa)*np.cos(bb),-np.cos(aa)*np.sin(bb),-np.sin(aa)]
    line=np.vstack([np.zeros(3),np.cumsum((basis[1:]+basis[:-1])*.05,axis=0)])
    q=np.column_stack([np.interp(u,t,j) for j in line.T])+[13.,0.,68.]
    rot=-yaw*(1-w)
    if sleeve:
        # Gather excess fabric around the elbow instead of shearing the whole forearm.
        a0=ease((u-18)/8)
        y=y+a0*.45*np.logaddexp(0,-y-2.2)
        z=z+a0*.76*np.logaddexp(0,64-z)
    yy=y*np.cos(rot)-(z-68)*np.sin(rot)
    zz=y*np.sin(rot)+(z-68)*np.cos(rot)
    q+=np.c_[sa*yy+ca*s*zz,ca*yy-sa*s*zz,c*zz]
    if sleeve:
        # Turn the loose bell outside the wrist before the elbow bends.
        q[:,0]+=ease((u-18)/3)*np.maximum(0,13.5-q[:,0])*.95
    bend=np.where(x>0,.122,.32)*ease((u-33)/4)
    dy,dz=q[:,1]+8.6,q[:,2]-55.2
    q[:,1]=-8.6+dy*np.cos(bend)-dz*np.sin(bend)
    q[:,2]=55.2+dy*np.sin(bend)+dz*np.cos(bend)
    q[:,0]*=np.sign(x)
    return q

def cloak(p):
    x,y,z=p.T
    # Arc length along the back, over the seat and down the front.
    d=78-z
    t=np.clip((d-24)/5,0,1)*np.pi/2
    u=np.clip((d-49)/4,0,1)*np.pi/2
    side=abs(x)
    fold=.11*np.sin(x*1.22)
    thick=.039*(y-14)+fold
    yy=8.12+thick-(3.2+thick)*(1-np.cos(t))-np.clip(d-29,0,20.0)-(2.4-thick)*np.sin(u)
    zz=32.1+np.maximum(24-d,0)-(3.2+thick)*np.sin(t)-(2.4-thick)*(1-np.cos(u))-np.maximum(d-53,0)
    xx=x*.488
    yy-=(1.2-.31*ease((side-15)/6))*ease((d-44)/5)
    w=ease((75-z)/7)
    q=p+[0,-4,-19]
    q[:,2]-=np.maximum(side-20,0)*.22
    return q+(np.c_[xx,yy,zz]-q)*w[:,None]

def tuck(b):
    x,y,z=b.T
    w=ease((y+13)/8)*ease((z-42)/8)*ease((68-z)/5)
    ax=abs(x)
    new=np.interp(ax,[0,11,16,23,32],[0,10.9,14.1,17.5,19.6])
    xx=x+np.sign(x)*(new-ax)*w
    yy=y-w*(.82*np.maximum(y-6.9,0)+ease((ax-12)/6)*ease((y+4)/11)*4.9)
    return np.c_[xx,yy,z]

def dress(p,k,cloth):
    x,y,z=p.T
    h,j,a,knee,hip,front=(55,28,36,34.2,-3,-23.8) if k else (46,24,28.6,26,1.25,-18.15)
    rk,rh=(8.,9.) if k else (7.,8.2)
    ankle=j-rk
    t=np.clip((z-ankle)/(2*rk),0,1)*np.pi*.5
    u=np.clip((h+rh-z)/(2*rh),0,1)*np.pi*.5
    mid=np.clip((z-j-rk)/(h-rh-j-rk),0,1)
    d=y-(1 if k else 0)
    if cloth:
        d+=.24*np.sin(x*1.65)*ease((-y-2)/6)*ease((h-z)/8)
        x=x*(1-(.1 if k else .19)*ease((z-1)/15))
    depth=d-.76*np.logaddexp(0,d-3.4)*ease((h+7-z)/13)
    depth+=.68*np.logaddexp(0,-depth-4.3)*ease((z-j+12)/9)*ease((h+rh-z)/7)
    if cloth:
        depth+=.51*np.logaddexp(0,-depth-6)*ease((j-z)/9)
    yy=front+rk-(rk-depth)*np.cos(t)+(hip-rh-front-rk)*mid+(rh+depth)*np.cos(u)
    zz=knee-rk+(rk-depth)*np.sin(t)+(a-knee)*mid+(rh+depth)*(1-np.sin(u))
    zz+=np.minimum(z-ankle,0)*(knee-rk)/ankle+np.maximum(z-h-rh,0)
    if cloth:
        edge=-18.7 if k else -13.6
        level=29.38 if k else 21.1
        yy-=np.logaddexp(0,yy-edge)*ease((level+1-zz)/4)
        zz+=np.logaddexp(0,3*(level-zz))/3*ease((yy-edge+1)/.9)
    lock=ease((z-h-2.5)/4.5)
    return np.c_[x+(p[:,0]-x)*lock,yy+(hip+d-yy)*lock,zz+(z-h+a-zz)*lock]

def settle(b,k):
    # Compress the seated layers together. The front drop remains free.
    x,y,z=b.T
    floor=29.29 if k else 21.05
    pressure=(4.9 if k else 5.3)*ease((y+(20 if k else 16))/12)
    pressure*=ease(((46 if k else 39)-z)/10)
    depth=z-floor-pressure
    weight=ease((y+(18 if k else 13.5))/3)
    nz=z+weight*(floor+np.logaddexp(0,depth*1.5)/1.5-z)
    pull=2.15*ease((y+9)/13)*ease((47-z)/6) if k else .23*ease(y/8)*ease((43-z)/4)
    return np.c_[x,y+pull,nz]

def recline(b,k,prop=False):
    x,y,z=b.T
    angle=.028 if k else .052
    pivot=46 if k else 41
    w=1 if prop else ease((z-pivot+8)/9)
    a=w*angle
    return np.c_[x,y*np.cos(a)+(z-pivot)*np.sin(a),pivot+(z-pivot)*np.cos(a)-y*np.sin(a)]

def pose(key,v,k,ref):
    shift=np.array([0,-4,-19] if k else [0,1.25,-17.4])
    x,y,z=v.T
    b=v+shift
    if key=='figure':
        mask=z<(65 if k else 59)
        for side in 'LR':
            idx=ref[side+'arm']
            mask[idx]=False
            if not k:b[idx]=queen_arm(v[idx])+shift
            elif side=='L':b[idx]=left(v[idx])+shift
        b[mask]=dress(v[mask],k,False)
        if not k:
            free=~mask
            for side in 'LR':free[ref[side+'arm']]=False
            w=ease((abs(x)-12)/7)*free
            b+=(queen_arm(v)+shift-b)*w[:,None]
    if key=='fabric':b=dress(v,k,True)
    if key.startswith('sleeve'):
        if not k:b=queen_arm(v,True)+shift
        elif key.endswith('L'):b=left(v)+shift
    if key=='king_cloak':b=cloak(v)
    if key in ('figure','fabric'):
        if key=='fabric':b=settle(b,k)
        else:b[mask]=settle(b[mask],k)
    if k:b=tuck(b)
    before=b
    b=recline(b,k,key=='king_sword')
    if not k:
        # Blend out torso lean before the wrist. The hand keeps its own rigid frame.
        b+=(before-b)*ease((abs(v[:,0])-31)/6)[:,None]
    if k:
        if key=='king_sword':
            b[:,2]-=REST
        elif key in ('figure','sleeveR','king_cloak'):
            x,y,z=b.T
            # Keep the shoulder seam fixed and lower the supported arm with its cuff.
            w=ease((-x-8)/5)*ease((-y-2)/7)*ease((z-38)/7)*ease((64-z)/6)
            w+=ease((-y-12)/6)*ease((-x-9)/4)*ease((z-44)/5)*(1-w)
            b[:,2]-=REST*w
    return b

def left(p):
    from mathutils import Vector
    pivot=np.array([14,3.6,79])
    R=np.array(Vector((12,-3.6,-20)).rotation_difference(Vector((3,-17,-13))).to_matrix())
    w=ease(((p[:,0]-14)*.5+(79-p[:,2])*.87-4)/12)
    q=(p-pivot)@R.T+pivot
    q[:,2]-=2.3*ease((60-p[:,2])/10)
    # Turn the forearm inward around the elbow to rest on the lap.
    turn=ease((69-p[:,2])/8)
    a=-.40*turn
    dx,dy=q[:,0]-17,q[:,1]+7
    q[:,0]=17+dx*np.cos(a)-dy*np.sin(a)
    q[:,1]=-7+dx*np.sin(a)+dy*np.cos(a)
    q[:,2]+=1.08*turn
    return p+(q-p)*w[:,None]
