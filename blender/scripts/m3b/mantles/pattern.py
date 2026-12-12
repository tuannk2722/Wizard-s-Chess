"""Height-dependent fitting profiles in millimetres for neutral mantle studies."""
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator

# Distance down from guide plane, source reference ellipse (x radius, y radius,
# center y), target reference ellipse, angular fraction of original wrap.
king=[
 (-5,6.3,6,-1.5, 8.9,8.55,1.97,.95),
 (-1,6.4,6,-1.4, 9.89,9.0,2.08,.95),
 (2,7.36,6.7,-1.2, 10.9,9.3,2.32,.95),
 (4,11,7.6,-1, 13.75,9.72,2.42,.965),
 (6,15.6,8.1,-1, 16.75,10.1,2.54,.98),
 (9,17.5,9.1,-1, 17.35,9.57,2.4,.966),
 (12,18.3,9.4,-1, 18.93,9.4,2.39,.915),
 (15,18.8,9.6,-1.3, 21.75,9.85,2.7,.85),
 (18,18.5,9.5,-1.1, 24,10.3,3.0,.76),
 (22,18.8,9.6,-.8, 26.4,10.6,3.6,.62),
 (26,19,9.8,-.65, 26.8,11.2,4.2,.51),
 (31,19.2,10.3,-.4, 26.2,11.4,4.52,.47),
 (38,19.6,10.7,-.3, 25.5,11.9,4.65,.45),
 (48,20.8,11.7,-.2, 24.8,12.3,4.7,.47),
 (59,21.6,12.5,-.12, 24.45,12.93,4.7,.58),
 (68,22.5,13.6,0, 24.61,13.81,4.78,.68),
 (76,23.3,14,0, 25.0,14.5,4.86,.73)
]
bishop=[
(-5,5.4,5.6,-1, 10.1,10.1,2.1,.94),
 (-1,6.4,6.3,-1.5, 10.57,10.64,2,.935),
 (2,7.2,7.0,-1.75, 10.96,11.0,1.94,.942),
 (5,8.49,8.0,-1.8, 11.4,10.52,2.05,.949),
 (7,9.6,8.6,-1.7, 13.35,10.43,2.28,.952),
 (9,11.15,9.0,-1.65, 14.58,10.13,2.22,.963),
 (12,12.4,9.4,-1.35, 15.26,10.18,2.60,.974),
 (16,13.8,9.9,-1, 16.21,10.5,2.76,.98),
 (20,14.48,10.3,-.5, 17.6,10.89,2.88,.993),
 (24,15,10.7,-.3, 19.57,11.55,3.04,.998),
 (29,15.8,11.13,-.2, 20.68,12.05,2.94,1),
 (34,16.42,11.53,0, 21.45,12.53,2.83,1),
 (40,17.12,12,.13, 21.68,13.49,2.55,1),
 (48,18.55,12.78,.34, 22.06,13.94,2.96,1),
 (58,19.6,13.7,.68, 22.43,14.87,3.05,1),
 (70,21.45,15.4,1.0, 22.92,15.7,3.37,1),
]
profiles={'king_cloak':(94.8,4.,king),'bishop_cope':(73.6,4.5,bishop)}


def shape(v,name):
    height,dy,controls=profiles[name]
    base=v+[0.,dy,height]
    points=np.asarray(controls)
    x,y,z=v.T
    a,b,c,A,B,C,k=PchipInterpolator(points[:,0],points[:,1:])(-z).T
    angle=np.arctan2(x/a,(y-c)/b)
    # Smooth, positive radial mapping. Carry both surfaces together.
    radius=np.hypot(x/a,(y-c)/b)
    # Lower the neckline at the face and roll it into the shoulder gently.
    front=.5-.5*np.cos(angle)
    if name=='bishop_cope':
        raised=np.clip((z+11)/11,0,1)
        collar=raised*raised*(3-2*raised)
        zoffset=-collar*(1.65+1.46*front**1.7)
        A+=.77*collar
        B+=1.0*collar
        C+=.22*collar
    else:
        raised=np.clip((z+7.6)/8.6,0,1)
        collar=raised*raised*(3-2*raised)
        zoffset=-collar*(1.48+1.35*front)
        A+=.61*collar
        B+=.84*collar
        C+=.29*collar
    a1=A+a*(radius-1)
    b1=B+b*(radius-1)
    if name=='bishop_cope':
        reach=np.exp(-((z+38.)/16)**2)
        left=.5+.5*np.tanh(x/6)
        a1+=reach*(.25+.7*left)
        C-=reach*(1.18+1.69*left)*(.5-.5*np.tanh((y-1.65)/2.57))
    def bend(u):
        return np.column_stack((a1*np.sin(u),C+b1*np.cos(u),z+height+zoffset))
    rest=bend(k*angle)
    if name=='king_cloak':
        # Rigid translations of the four carved clasps. Ease out across plain cloth.
        def smooth(t):
            t=np.clip(t,0,1)
            return t*t*(3-2*t)
        lock=smooth((-y-2.15)/5.76)*smooth((16.8-abs(x))/6.4)
        lock*=smooth((-z-.65)/4.)*smooth((21.8+z)/8.25)
        pinned=v+np.column_stack((2.45*np.sign(x),np.full(len(x),2.85),np.full(len(x),height)))
        rest+=lock[:,None]*(pinned-rest)
        return dict(baseline=base,v=rest)
    # Ease the front of each panel around its own shoulder.
    drape=PchipInterpolator([-5,8,14,21,30,39,48,58,69],
                            [0,0,.08,.45,.89,1,.95,.67,.41])(-z)
    theta=abs(angle)
    side=np.clip((theta-.42)/2.2,0,1)
    weight=side**2*(3-2*side)
    swung=bend(k*angle-.99*np.sign(angle)*drape*weight)
    swung[:,0]+=np.sign(angle)*drape*2.6*weight
    swung[:,1]-=4.9*drape*weight
    swung[:,2]+=4.4*drape*weight
    return dict(baseline=base,v=rest,open=swung)


if __name__=='__main__':
    out=Path(sys.argv[1])
    for n in sys.argv[2:] or profiles:
        raw=np.load(out/(n+'-rest.npz'))
        data=shape(raw['v'].astype(float),n)
        np.savez(out/(n+'-fit.npz'),**data)
        print(n,data['v'].min(0),data['v'].max(0))
