"""Local trouser and pelvis profiles, starting from the R2 stance."""
from pathlib import Path
import json
import sys
from typing import NamedTuple

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix

from patterns import SPECS


class Fit(NamedTuple):
    rise: float       # lower edge of waist seam to inseam apex, mm
    peak: float       # broadest hip as fraction of rise up from the apex
    breadth: float    # hip half-width relative to R2
    taper: float      # waist shaping below the fixed seam
    seat: float       # additional rear allowance in mm
    thigh: float      # lateral fullness of upper leg
    stance: float     # inner thigh shaping
    pitch: float      # rearward displacement of the trouser saddle, mm


FIT = {
    "queen_body": Fit(13.12,.40,1.046,.088,.92,.044,.34,.46),
    "king_body": Fit(11.78,.46,1.057,.018,.52,.060,.38,.32),
    "bishop_body": Fit(10.39,.485,1.039,.024,.48,.040,.26,.28),
    "rook_body": Fit(11.85,.45,1.083,.041,.83,.069,.42,.33),
    "knight_rider": Fit(8.66,.425,1.065,.035,.51,.041,.18,.24),
}


def refine(points, faces, movable):
    """Split only edges with two local endpoints; keep the boundary indices intact."""
    edges = np.stack((faces, np.roll(faces,-1,axis=1)),axis=2)
    keys = np.sort(edges,axis=2)
    split = movable[edges].all(axis=2)
    pairs, idx = np.unique(keys[split],axis=0,return_inverse=True)
    mid = np.full(faces.shape,-1)
    mid[split] = idx.ravel()+len(points)
    groups = [faces[~split.any(1)]]
    # A triangle has either one or three selected edges.
    some = split.sum(1)==1
    assert not (split.sum(1)==2).any()
    offset = split[some].argmax(1)
    a,b,c = faces[some][np.arange(len(offset))[:,None],(offset[:,None]+np.arange(3))%3].T
    d = mid[some].max(1)
    groups.extend([np.column_stack((a,d,c)),np.column_stack((d,b,c))])
    all_three = split.all(1)
    a,b,c = faces[all_three].T
    d,e,g = mid[all_three].T
    groups.extend(np.column_stack(q) for q in [(a,d,g),(b,e,d),(c,g,e),(d,e,g)])
    return (np.vstack((points,points[pairs].mean(1))), np.vstack(groups),
            np.r_[movable,np.ones(len(pairs),bool)])


def shape(v, spec, fit, old):
    _,_,waist,_,cy,_,_,rx,ry,knee = spec
    x,y,z = v.T
    rise = waist-old
    new = waist-fit.rise

    u = (z-knee)/(old-knee)
    # Maintain the knee and the first part of the thigh. Distribute the gain along
    # the femur and ease into a shorter waist-to-seat curve.
    marks = [knee,knee+.13*(old-knee),old-.19*rise,old,old+.14*rise,
             old+.52*rise,waist-1.5,waist-.76,waist]
    profile = PchipInterpolator(marks,[marks[0],marks[1],new-.23*fit.rise,new,
                                       new+.14*fit.rise,new+.52*fit.rise,
                                       waist-1.5,waist-.76,waist])
    h = profile(z)
    s = (h-new)/fit.rise
    def bell(value,mean,width):
        return np.exp(-((value-mean)/width)**2)
    def ease(a):
        a = np.clip(a,0,1)
        return a*a*(3-2*a)
    blend = ease((u-.13)/.46)*ease((waist-z-.77)/1.65)
    lateral = np.clip(abs(x)/rx,0,1)
    side = np.sign(x)
    front = np.clip((cy-y)/ry,0,1)
    rear = np.clip((y-cy)/ry,0,1)
    outer = bell(s,fit.peak,.285)
    quadriceps = bell(u,.68,.32)
    wid = ((fit.breadth-1)*outer - fit.taper*bell(s,.84,.175)
           + .59*fit.thigh*quadriceps*lateral + .041*bell(s,-.009,.238)*lateral)
    shift = x*wid - side*fit.stance*bell(u,.72,.25)*bell(lateral,.15,.26)
    # Shape the covered seat over the back of each thigh, with a gentler front.
    volume = (fit.seat*bell(s,fit.peak-.14,.29)*rear*(.34+1.05*bell(lateral,.43,.33))
              - .065*ry*bell(s,.807,.205)*rear
              + fit.pitch*bell(s,.015,.22)
              - .099*ry*bell(u,.61,.30)*front
              + .045*ry*bell(u,.76,.32)*rear
              - .065*ry*rear*bell(lateral,0,.18)*bell(s,.19,.23)
              - .031*ry*front*bell(s-.19*lateral,-.085,.145)
              - .045*ry*bell(s,.62,.26)*front)
    return np.column_stack((x+blend*shift,y+blend*volume,h))


def blend_side(points,faces,editable,spec,fit):
    """Fair the outside silhouette from the hip crest to the lower thigh."""
    from rings import cuts
    waist,knee = spec[2],spec[-1]
    rx = spec[7]
    apex = waist-fit.rise
    z = points[:,2]
    heights = np.linspace(knee+.24*(apex-knee),waist-1.55,115)
    widths = np.array([np.vstack(cuts(points,faces,h))[:,0].max() for h in heights])
    crest = np.argmax(np.where(heights>apex+.18*fit.rise,widths,0))
    low = np.searchsorted(heights,knee+.51*(apex-knee))
    # Join a measured section of each thigh to the broadest part of the hip.
    knots = [low-4,low,crest,crest+4]
    target = PchipInterpolator(heights[knots],widths[knots])
    use = editable & (z>heights[low]) & (z<heights[crest])
    x,h = points[use,0],z[use]
    weight = np.clip((abs(x)/rx-.45)/.52,0,1)
    offset = target(h)-np.interp(h,heights,widths)
    points[use,0] += np.sign(x)*offset*weight**2*(3-2*weight)


def fair(points,faces,editable):
    graph = coo_matrix((np.ones(faces.size),(faces.ravel(),faces[:,[1,2,0]].ravel())),
                       shape=(len(points),len(points))).tocsr()
    graph += graph.T
    valence = np.maximum(np.asarray(graph.sum(1)),1)
    for _ in range(4):
        delta = graph@points / valence-points
        points[editable] += .48*delta[editable]


def build(previous,out,name):
    data = np.load(previous/(name+"-figure.npz"))
    v,f,groups = data['v'],data['f'],data['group']
    spec,fit = SPECS[name],FIT[name]
    waist,knee = spec[2],spec[-1]
    chosen = groups==1
    ids,indices = np.unique(f[chosen].ravel(),return_inverse=True)
    p,tri = v[ids].astype(float),indices.reshape(-1,3)
    mid = abs(p[:,0])<.04
    old = p[mid,2].min()
    lock = knee+.13*(old-knee)
    move = (p[:,2]>lock)&(p[:,2]<waist-.77)
    assert not np.intersect1d(ids[move],f[~chosen]).size
    count = len(p)
    p,tri,movable = refine(p,tri,move)
    p[movable] = shape(p[movable],spec,fit,old)
    blend_side(p,tri,movable,spec,fit)
    fair(p,tri,movable)
    # Restore the target centre height after rounding the junction.
    centre = (abs(p[:,0])<.045)&movable
    apex = p[centre,2].min()
    target = waist-fit.rise
    p[movable,2] += (target-apex)*np.exp(-((p[movable,2]-apex)/2.0)**2)
    mapped = np.r_[ids,np.arange(len(v),len(v)+len(p)-count)]
    verts = np.vstack((v,p[count:])).astype(np.float32)
    verts[ids] = p[:count]
    faces = np.vstack((f[~chosen],mapped[tri])).astype(np.int32)
    new_group = np.r_[groups[~chosen],np.ones(len(tri),np.int32)]
    src = np.r_[data['src'][~chosen],np.full(len(tri),-1,np.int32)]
    uv = data['uv']
    if uv.size:
        assert not np.any(uv[chosen])
        uv = np.concatenate((uv[~chosen],np.zeros((len(tri),3,2),np.float32)))
    locked = np.ones(len(v),bool)
    locked[ids[move]] = False
    assert np.array_equal(v[locked],verts[:len(v)][locked])
    np.savez(out/(name+"-figure.npz"),v=verts,f=faces,src=src,uv=uv,group=new_group,
             waist=data['waist'],edit=mapped[movable].astype(np.int32))
    info = dict(seam=waist,knee=knee,lower_bound=lock,before=float(old),after=target,
                rise_before=waist-old,rise_after=fit.rise,locked=int(locked.sum()),
                refined=len(verts)-len(v),profile=fit._asdict())
    print(name,info,flush=True)
    (out/(name+"-profile.json")).write_text(json.dumps(info,indent=2))


if __name__=="__main__":
    folder = Path(sys.argv[1])
    for key in sys.argv[2:] or FIT:
        build(folder.parent/"m3b-r2",folder,key)
