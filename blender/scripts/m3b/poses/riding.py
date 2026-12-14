"""Saddle-specific pose on the rider copy. Keep both original boot shapes."""
import numpy as np
def strap(v):
    v=v.copy()
    v[:,0]-=np.sign(v[:,0])*np.interp(v[:,2],[24.2,25.11,26.26,29.18,32.48,35.19],[0,4.5,4.62,3.18,1.37,0])
    return v

def ease(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def mount(v,robe,data):
    from scipy.interpolate import PchipInterpolator
    shift=np.array([0.,-1.25,10.])
    mask=v[:,2]<39.41
    for side in 'LR':
        mask[data[side+'arm']]=False
    x,y,z=v[mask].T
    h=[0,10.95,15,18.45,21,24,27,29,30.75,33,36,39.41]
    def profile(values):
        return PchipInterpolator(h,values)(z)
    dx=profile([11.37,11.37,11,10.8,10.1,9.1,7.3,5.6,3.65,1.1,.08,0])
    dy=profile([-2.2,-2.2,-4.65,-6.6,-6.35,-5.2,-3.3,-2,-.8,0,0,0])
    dz=profile([5.9,5.9,5.6,5.0,4,3.35,2.7,2,1.3,.55,.1,0])
    xx=x+dx*np.tanh(x/(.12+2.6*ease((z-24)/8)))
    yy=y+dy
    zz=z+dz
    # Curve the seat around the crest and the back of the saddle.
    zz+=ease((z-21)/7)*ease((39.41-z)/5)*ease((10-abs(xx))/6)*(
        4.4*ease((1.9-yy)/3.65)+3.8*ease((yy-5.65)/3.2))
    zz-=.35*ease((8-abs(xx))/3)*ease((36-z)/4)*ease((z-22)/5)
    v[mask]=np.column_stack((xx,yy,zz))
    x,y,z=robe.T.copy()
    d=(39.41-z)/(39.41-12.71)
    side=ease((abs(x)-1)/8)
    robe[:,0]=x*(1+.59*ease(d/.61))
    robe[:,1]=y-(1.45+3.8*side)*ease(d/.7)
    robe[:,2]=z+(39.41-z)*(.68-.27*side)*ease(d/.45)
    robe[:,2]+=5.9*ease((9-abs(x))/5)*ease((-y+1)/3)*d
    robe[:,1]+=.8*ease((4-abs(x))/2)*ease((-y+1)/3)*ease(d/.4)
    return shift
