"""Dimensioned gauges in millimetres. No posed or deformed character is saved."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from capture_seats import names,bvh,write_json,read_json

def ray(tree,point,direction,axis):
    hit=tree.ray_cast(point,direction,160)[0]
    return hit[axis] if hit is not None else np.nan

def down(tree,x,y):
    return ray(tree,(x,y,115),(0,0,-1),2)

def subset(data,mask):
    f=data['f']
    ids,idx=np.unique(f[mask[f].all(1)].reshape(-1),return_inverse=True)
    return data['v'][ids],idx.reshape(-1,3)

def measure_hands(tree,body):
    results={}
    joints=read_json(r4/'queen_body-joints.json')
    for side,sign in [('L',1),('R',-1)]:
        j=joints[side]
        frame=np.asarray(j['frame'])
        hand=body[side+'hand']
        arm=np.zeros(len(body['v']),bool)
        arm[body[side+'arm']]=True
        sleeve=np.load(r4/('queen_body-sleeve'+side+'.npz'))
        def local(data):
            return (data['v']-j['center'])@frame
        v,f=subset(body,arm&(local(body)[:,2]>-7))
        w,t=subset(sleeve,local(sleeve)[:,2]>-7)
        t=np.vstack([f,t+len(v)])
        a,b,c=((np.vstack([v,w])-j['center'])@frame).T
        # Face the backrest from the open side, keeping the thumb medial.
        pos=np.column_stack((sign*(a-8.0),c+9.2,-b))
        top=np.array([down(tree,x,y) for x,y,_ in pos])
        dz=pos[:,2]-top
        offset=.085-np.nanmin(dz)
        pos[:,2]+=offset
        tip=int(np.nanargmin(dz))
        point=pos[tip].copy()
        point[2]=top[tip]
        distances=[tree.find_nearest(p)[3] for p in pos.tolist()]
        span=np.ptp(local(body)[hand],axis=0)
        z=61.0
        s=-sign*8.0
        near=ray(tree,(s,-40,z),(0,1,0),1)
        far=ray(tree,(s,40,z),(0,-1,0),1)
        checks=[len(tree.overlap(bvh(pos+[0,0,h],t))) for h in np.linspace(6,0,13)]
        np.savez(out/('palm'+side+'.npz'),v=pos,f=t)
        results[side]=dict(contact=point.tolist(),hand=span.tolist(),samples=len(pos),
            min_mm=min(distances),near=int(np.sum(np.array(distances)<.2)),
            sweep=checks,top_depth=far-near,front=near,back=far,
            tip_overhang=float(pos[:len(v),1].max()-far),wrist=[s,9.2,float(offset)])
    return results

def seat(name):
    chair=name+'_throne'
    data=np.load(out/(chair+'.npz'))
    tree=bvh(data['v'],data['f'])
    body=np.load(r4/(name+'_body-figure.npz'))
    fabric=np.load(out/(name+'-fabric.npz'))['v']
    profile=read_json(out.parent/'m3b-r3'/(name+'_body-profile.json'))
    target=read_json(out.parent/'m3a/measurements/interface-proxies.json')['seats'][chair]
    start=profile['after']
    knee=profile['knee']
    hip=start+.35*(profile['seam']-start)
    cloth=fabric[(fabric[:,2]>=start-.4)&(fabric[:,2]<=profile['seam']-1.5)]
    outer=np.ptp(cloth,axis=0)[:2]
    width,depth=np.maximum(target['proxy_XY_required_mm'],[outer[0]+1.2,outer[1]+.8])
    cy=-2.9 if name=='king' else -3.6
    x=np.linspace(-width/2,width/2,141)
    y=np.linspace(cy-depth/2,cy+depth/2,121)
    h=np.array([[down(tree,i,j) for i in x] for j in y])
    plane=np.polyfit(y,h[:,70],1)
    z=float(np.polyval(plane,cy))
    print(name,'outer',outer,'probe',width,depth,'center',z,'extent',h.min(),h.max(),flush=True)
    # Rounded gauge with a flat core aligned to the local seat pitch.
    def ring(q):
        return np.sign(q)*abs(q)**.62
    u=np.arange(128)*np.pi/64
    xy=np.column_stack((width/2*ring(np.cos(u)),cy+depth/2*ring(np.sin(u))))
    dy=xy[:,1]-cy
    base=np.column_stack((xy,plane[0]*dy+z))
    clearance=.08+max(down(tree,i,j)-np.polyval(plane,j) for i in x for j in y
                        if (abs(2*i/width)**(2/.62)+abs(2*(j-cy)/depth)**(2/.62))<=1)
    base[:,2]+=clearance
    height=profile['seam']-start
    p=np.vstack([base,base+[0,0,height],[[0,cy,z+clearance],[0,cy,z+clearance+height]]])
    f=[]
    for i in range(128):
        j=(i+1)%128
        f.extend([[i,j,j+128],[i,j+128,i+128],[256,j,i],[257,i+128,j+128]])
    f=np.asarray(f)
    hits=[]
    for k in np.linspace(0,1,41):
        move=[0,-15*k*k,(start-z)*k]
        hits.append(len(tree.overlap(bvh(p+move,f))))
    edges=[ray(tree,(0,j,k),(i,0,0),0)*i-width/2 for j in y for k in [z+2,z+5,z+9,z+11] for i in (-1,1)]
    feet={}
    buffers=dict(v=p,f=f)
    # Align the measured knee axis above its projected position. Leave both soles at Z=0.
    for side,sign in [('L',1),('R',-1)]:
        v=body['v']
        pts,t=subset(body,(v[:,0]*sign>0)&(v[:,2]<=knee+.3))
        axis=np.median(pts[abs(pts[:,2]-knee)<.3,1])
        center=cy-np.sqrt((hip-knee)**2-(knee-z-(hip-start))**2)
        v=pts.astype(float)
        v[:,1]+=center-axis
        dist=[tree.find_nearest(q)[3] for q in v.tolist()]
        feet[side]=dict(knee_y=float(center),sole=float(v[:,2].min()),near=int(np.sum(v[:,2]<.08)),
                        gap=min(dist),hits=len(tree.overlap(bvh(v,t))))
        buffers[side]=v
        buffers[side+'f']=t
    np.savez(out/(name+'-gauge.npz'),**buffers)
    # Continuous upper back and seat support bands sampled from the open side.
    back=[]
    for zz in np.linspace(z+4,float(data['v'][:,2].max())-5,30):
        for i in np.linspace(-9,9,19):
            y1=ray(tree,(i,-38,zz),(0,1,0),1)
            y2=ray(tree,(i,38,zz),(0,-1,0),1)
            back.append(y2-y1)
    low=data['v'][data['v'][:,2]<.1]
    result=dict(outer=outer.tolist(),minimum=target['proxy_XY_required_mm'],width=width,depth=depth,
        center=[0,cy,z],pitch=float(plane[0]),floor=[float(h.min()),float(h.max())],
        floor_samples=int(h.size),allowance=clearance,vertical=float(knee-z),knee=knee,hip=hip,
        rise=hits,side_gap=float(np.nanmin(edges)),feet=feet,back=np.percentile(back,[0,50,100]).tolist(),
        base_samples=[int(np.sum((low[:,0]*i>0)&(low[:,1]*j>0))) for i in (-1,1) for j in (-1,1)])
    if name=='queen':
        result['hands']=measure_hands(tree,body)
    else:
        v=np.load(out.parent/'m3b-r5c/king_cloak-clean.npz')['v']
        result['cloak_width']=float(np.ptp(v[abs(v[:,2]-hip)<.5,0]))
    return result

out=Path(sys.argv[-1])
r4=out.parent/'m3b-r4'
for name in names:
    result=seat(name)
    print(name,result,flush=True)
    write_json(out/(name+'-fit.json'),result)
