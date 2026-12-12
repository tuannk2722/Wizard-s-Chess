"""Finish the planar end face and recessed interior of the digital king accessory."""
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import ConvexHull

from patterns import split,compact
from tailor import Part


def model(out):
    name = "king_scabbard"
    raw = np.load(out/f"{name}-raw.npz")
    v,f = raw["v"].astype(float),raw["f"]
    v,_,(f,ids),(edge,) = split(v,f,-.947)
    v,f,ids,(edge,) = compact(v,f,ids,[edge])
    z0 = -1.09
    body = Part(dict(v=v,f=f,src=ids,uv=np.empty(0)))
    # A short convex roll ends on a single plane parallel to the scene XY plane.
    lip = v[edge].copy()
    for z,s in ((-.995,.996),(-1.051,.984),(z0,.972)):
        ring = lip.copy()
        ring[:,:2] *= s
        ring[:,2] = z
        row = body.add(ring)
        body.bridge(row,edge,0)
        edge = row
    ref = np.load(out.parent/"m3b"/"king_sword.npz")["v"].astype(float)
    ref[:,2] -= ref[:,2].min()+.16*np.ptp(ref[:,2])
    ref = ref[ref[:,2]>=0]
    ref[:,:2] -= (ref[:,:2].max(0)+ref[:,:2].min(0))/2
    height = ref[:,2].max()
    angles = np.arange(96)*np.pi/48
    normals = np.column_stack((np.cos(angles),np.sin(angles)))
    basis = np.stack((normals,np.roll(normals,-1,axis=0)),axis=1)
    outline = []
    samples = []
    for z in np.r_[0.,.08,.22,.5,np.arange(1,45.9,.5),height+.44,height+.63]:
        # Projection of the remaining rest mesh, sampled at the same levels as the lining.
        xy = ref[ref[:,2]>=min(max(0,z-.55),height-.68),:2]
        hull = xy[ConvexHull(xy).vertices]
        radius = np.max(hull@normals.T,axis=0)
        pad = np.interp(z,[0,.08,.22,.5,45.5,height+.63],[.392,.345,.302,.250,.250,.233])
        support = np.column_stack((radius,np.roll(radius,-1)))+pad
        p = np.linalg.solve(basis,support[...,None])[...,0]
        centre = np.array([0,.13+.00765*z])
        p += centre
        ring = np.column_stack((p,np.full(len(p),z+z0)))
        row = body.add(ring)
        if z==0:
            body.zip(row,edge,(0,.13),3)
        else:
            body.bridge(row,edge,1)
        edge = row
        outline.append(ring)
        if z<=height:
            for weight in [0,.33,.67]:
                pts = hull*(1-weight)+np.roll(hull,1,axis=0)*weight+centre
                samples.append(np.column_stack((pts,np.full(len(pts),z+z0))))
    center = body.add(ring.mean(0,keepdims=True))[0]
    body.faceset(np.column_stack((np.full(len(row),center),np.roll(row,-1),row)),1)
    body.save(out/f"{name}-prop.npz",waist=row,outline=np.array(outline),
              proxy=np.vstack(samples),mouth=z0,span=height,limit=z)
    print("GLB prop",height,z,len(row),len(lip))


if __name__=="__main__":
    model(Path(sys.argv[-1]))
