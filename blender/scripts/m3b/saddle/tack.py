"""Pair of free stirrup studies and straps in project millimetres."""
import math
import numpy as np

def connect(rows,loop=True,caps=False):
    n=len(rows)
    m=len(rows[0])
    f=[]
    for i in range(n if loop else n-1):
        for j in range(m):
            a=i*m+j
            b=i*m+(j+1)%m
            c=(b+m)%(n*m)
            d=(a+m)%(n*m)
            f.extend([(a,b,c),(a,c,d)])
    if caps:
        for i in range(1,m-1):
            f.append((0,i+1,i))
            end=(n-1)*m
            f.append((end,end+i,end+i+1))
    return np.array(rows).reshape(-1,3),np.array(f)

def stirrup(sign):
    # Paired rounded rectangles in the XZ plane. Flare the sill into a foot bed.
    rows=[]
    for x,z,a in [(4.18,13.47,-90),(3.36,18.04,0),(-3.36,18.04,90),(-4.18,13.47,180)]:
        r=.67 if z<15 else 1.49
        for theta in np.radians(np.linspace(a,a+90,13)):
            co,si=math.cos(theta),math.sin(theta)
            half=1.24+2.52*max(0,-si)**2
            row=[]
            for t,dy in [(0,-half+.12),(.12,-half),(.89,-half),(1.01,-half+.12),
                         (1.01,half-.12),(.89,half),(.12,half),(0,half-.12)]:
                row.append([sign*(19.35+x+(r+t)*co),-3.51+dy,z+(r+t)*si])
            rows.append(row)
    return connect(rows)

def strap(sign):
    # Start at the crown of the frame, stop at the saddle shoulder.
    rows=[]
    centers=[(19.35,20.54),(19.35,21.15),(19.11,22.05),(18.55,23.2),
             (16.92,26.3),(14.51,30.6),(12.15,34.6),(10.56,37.12),(9.625,38.38)]
    for i,(x,z) in enumerate(centers):
        row=[]
        width=.60 if i==len(centers)-1 else (1.06 if i>1 else 1.24)
        for dx,dy in [(-.4,-width+.12),(-.28,-width),(.28,-width),(.4,-width+.12),
                      (.4,width-.12),(.28,width),(-.28,width),(-.4,width-.12)]:
            row.append([sign*(x+dx),-3.51+dy,z])
        rows.append(row)
    return connect(rows,False,True)

def recess(v):
    # Retain the old relief in a shallow compressed band beneath the new leathers.
    x,y,z=v.T
    def smooth(t):
        q=np.clip(t,0,1)
        return q*q*(3-2*q)
    w=smooth((5.3-abs(y+3.51))/1.85)*smooth((36-z)/12)*smooth((z-10)/2.1)
    x-=np.sign(x)*w*.91*np.maximum(abs(x)-11.85,0)
    return v
