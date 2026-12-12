"""Shared anatomical shaping of the R6b horse and the detachable saddlecloth."""
import numpy as np
from blanket import ease
from tack import stirrup,strap,recess

CENTRE=16.92
RAISE=3.05

def shape(v):
    x,y,z=v.T
    fore=ease((-y-5.6)/13)
    head=ease((-y-19.3)/5.2)
    tail=ease((y-13.6)/4.7)*ease((40-z)/13)
    legs=1-ease((z-7)/11)
    hoof=1-ease((z-3)/4)
    neck=fore*ease((z-26)/10)*(1-head)
    # Taper both flanks and the neck, preserving breadth at the poll and hoof.
    sx=.785+.09*ease((z-29)/11)+.04*head-.085*neck-.185*tail+.078*hoof-.039*legs*(1-hoof)
    # Lift the girth, keeping the saddle crown and all four soles at their levels.
    lift=4.86*ease(z/11.9)*ease((39.5-z)/26.8)
    lift*=1-.24*tail
    zz=z+lift+.068*(44-z)*head
    # Sculpt the underside of the neck, chest, lower limbs and feathered tail.
    yy=y.copy()
    yy+=.063*(-22-y)*head
    yy+=2.64*fore*(1-head)*ease((50-z)/10)*ease((z-13)/11)
    yy+=1.22*ease((-y-10)/6)*ease((z-9)/7)*ease((33-z)/7)
    yy-=1.0*ease((y-9)/6)*ease((z-14)/10)*ease((42-z)/6)
    yy-=.39*np.maximum(y-15.9,0)*ease((41-z)/11)
    centre=np.where(y<0,-10.65,11.25)
    yy-=.222*(y-centre)*legs*(1-tail)*ease((abs(y)-4)/3)
    yy+=.65*legs*(1-tail)*ease((y-5)/3)
    yy-=1.05*np.exp(-((y+14)/3)**2-((z-23.5)/4.1)**2)
    return np.column_stack((x*sx,yy,zz))

def padding(v):
    # The centre seam touches at float precision. Recess the centre of the
    # back in the radial direction while keeping the side anchor fixed.
    x,y,z=v.T
    distance=np.hypot(x,z-23)
    shift=-.021*ease((7-abs(x))/3)*ease((z-30)/4)*ease((y+11)/4)*ease((18-y)/3)
    return v+np.column_stack((x*shift/distance,0*y,(z-23)*shift/distance))

def assets(out):
    for name in ('horse','seat'):
        d=np.load(out/(name+'-closed.npz'))
        v=padding(np.load(out/'flanks.npy')) if name=='horse' else shape(recess(d['v']))
        if (out/'belly.json').exists():
            v=np.load(out/(name+'-round.npy'))
        yield name,(v,d['f'])
    for side,sign in [('L',1),('R',-1)]:
        ring,f=stirrup(sign)
        delta=np.array([sign*(CENTRE-19.35),0.,RAISE])
        yield 'frame'+side,(ring+delta,f)
        a,f=strap(sign)
        # Keep the original stirrup opening and follow the new saddle shoulders.
        w=ease((a[:,2]-21)/16)[:,None]
        yield 'strap'+side,((1-w)*(a+delta)+w*shape(a),f)
