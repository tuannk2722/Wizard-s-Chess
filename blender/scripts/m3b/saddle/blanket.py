"""Develop the back and both skirts in a common polar chart around the trunk."""
from pathlib import Path
import sys
import numpy as np

def ease(t):
    q=np.clip(t,0,1)
    return q*q*(3-2*q)

def chart(v):
    x,y,z=v.T
    return np.stack([10*np.arctan2(x,z-23),y,np.hypot(x,z-23)],axis=-1)

def wrap(chart_vertices):
    u,y,r=chart_vertices.T
    return np.column_stack((r*np.sin(u*.1),y,23+r*np.cos(u*.1)))

def bed(x,y):
    t=abs(x)
    a=ease((t-3)/11)
    fore=(1-a)*(.009*(y-3)**2+.225*np.maximum(-y-.3,0)**2+.038*np.maximum(y-10,0)**2)
    front=-7.5-3.45*ease((t-6)/13)
    rear=8.83+3.52*ease((t-11)/10)
    flank=.28*np.maximum(front-y,0)**2+.38*np.maximum(y-rear,0)**2
    return (np.interp(t,angles,radii)+fore+a*flank+.22*ease((y-6)/4)*ease((t-11)/4)-.28*ease((y-6)/4)*ease((15-t)/5))

def prepare():
    from scipy.interpolate import PchipInterpolator
    global angles,radii
    angles=np.linspace(0,32,3201)
    radii=PchipInterpolator([0,3,6,8,10,13,15,17,19,21,23,24,25,26,32],
          [14.26,13.92,12.29,10.85,9.89,9.29,9.16,9.24,9.72,10.59,12.32,14.1,17,25,44])(angles)


if __name__=='__main__':
    out=Path(sys.argv[-1])
    raw=np.load(out/'horse.npz')
    from cut import split
    prepare()
    np.savez(out/'chart.npz',angles=angles,radii=radii)
    v,f,ring=split(chart(raw['v'].astype(float)),raw['f'],bed)
    print(v[ring].min(0),v[ring].max(0))
    np.savez(out/'cut.npz',v=v,horse=f[0],seat=f[1],ring=ring)
