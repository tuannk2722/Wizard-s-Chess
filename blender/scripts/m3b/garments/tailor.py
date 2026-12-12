"""Build an open, two-sided garment and a single continuous lower body in rest."""
import json
from pathlib import Path
import sys

import numpy as np
from matplotlib.path import Path as Outline
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.interpolate import PchipInterpolator

from patterns import SPECS

M = 64
T = np.arange(M)*2*np.pi/M
COS, SIN = np.cos(T), np.sin(T)


class Part:
    def __init__(self,raw):
        self.vertices = [raw['v']]
        self.faces = [raw['f']]
        self.sources = [raw['src']]
        self.uv = [raw['uv']]
        self.textured = bool(raw['uv'].size)
        self.groups = [np.zeros(len(raw['f']),np.int32)]
        self.n = len(raw['v'])

    def add(self,v):
        self.vertices.append(v)
        self.n += len(v)
        return np.arange(self.n-len(v),self.n)

    def faceset(self,f,group=1,raw=None):
        self.faces.append(f)
        self.groups.append(np.full(len(f),group,np.int32))
        self.sources.append(raw['src'] if raw is not None else np.full(len(f),-1,np.int32))
        if self.textured:
            self.uv.append(raw['uv'] if raw is not None else np.zeros((len(f),3,2),np.float32))

    def bridge(self,a,b,group=1):
        an,bn = np.roll(a,-1),np.roll(b,-1)
        self.faceset(np.vstack([np.column_stack((a,an,bn)),np.column_stack((a,bn,b))]),group)

    def zip(self,a,b,center,group):
        # Monotone arclength zipper between high density imported seams and new rings.
        points = np.vstack(self.vertices)
        def order(row):
            p = points[row,:2]-center
            angles = np.unwrap(np.arctan2(p[:,1],p[:,0]))
            start = np.argmin(np.abs(np.angle(np.exp(1j*angles))))
            row = np.roll(row,-start)
            p = points[row,:2]-center
            arc = np.linalg.norm(p-np.roll(p,-1,axis=0),axis=1).cumsum()
            angles = np.unwrap(np.arctan2(p[:,1],p[:,0]))
            a = np.r_[angles[1:],angles[0]+2*np.pi]-angles[0]
            return np.r_[row,row[0]],np.maximum.accumulate(.22*arc/arc[-1]+.78*a/(2*np.pi))
        u,pu = order(a)
        w,pw = order(b)
        i=j=0
        tri = []
        while i<len(a) or j<len(b):
            if j==len(b) or (i<len(a) and pu[i]<pw[j]):
                tri.append((u[i],u[i+1],w[j]))
                i+=1
            else:
                tri.append((u[i],w[j+1],w[j]))
                j+=1
        self.faceset(np.asarray(tri),group)

    def soften(self,crotch,ry,waist):
        # Smooth the transition between the medial thigh and the pelvis only on new vertices.
        f = np.vstack([tri for tri,g in zip(self.faces,self.groups) if g[0]==1])
        ids,idx = np.unique(f,return_inverse=True)
        v = np.vstack(self.vertices)
        p = v[ids]

        j = idx.reshape(-1,3)
        adj = coo_matrix((np.ones(j.size),(j.ravel(),j[:,[1,2,0]].ravel())),shape=(len(p),len(p))).tocsr()
        adj = adj+adj.T
        denom = np.asarray(adj.sum(1))
        weight = .46*np.exp(-((p[:,2]-crotch)/(.47*ry))**2)
        weight[p[:,2]>waist-2] = 0
        for _ in range(26):
            p += (weight[:,None])*(adj@p/denom-p)
        v[ids] = p
        self.vertices = [v]

    def save(self,path,**extra):
        np.savez(path,v=np.vstack(self.vertices).astype(np.float32),
                 f=np.vstack(self.faces).astype(np.int32),src=np.concatenate(self.sources).astype(np.int32),
                 group=np.concatenate(self.groups),uv=np.concatenate(self.uv),**extra)


def ellipse(x,y,z,w,r):
    return np.column_stack((x+w*COS,y+r*SIN,np.full(M,z)))


def garment(out,name):
    src = np.load(out/f'{name}-cloth.npz')
    mesh = Part(src)
    low,hem,_,_,cy,*_ = SPECS[name]
    row = src['edge']
    origin = np.array([0,cy])
    p = src['v'][row,:2]-origin
    # Restore the original hem length from the clean section. No bottom cap.
    flare = dict(queen_body=.93,king_body=.07,bishop_body=.16,rook_body=.36,knight_rider=.045)[name]
    for t in (.25,.55,.81,.93,.98,1):
        r = (1 + (t*flare - .12*max(0,(t-.93)/.07)**2)/np.mean(np.linalg.norm(p,axis=1)))
        pos = p*r+origin
        if name=="queen_body":
            pos[:,0] += .34*t*np.sin(.18*p[:,0])
            pos[:,1] += .16*np.sin(np.pi*t)*np.cos(.52*p[:,0])
        z = low*(1-t)+hem*t
        if name in ('bishop_body','rook_body'):
            z = z + t*.23*np.cos(8*np.arctan2(p[:,1],p[:,0])+.2)
        edge = mesh.add(np.column_stack((pos,np.broadcast_to(z,len(p)))))
        mesh.bridge(edge,row,3)
        row = edge
    mesh.save(out/f'{name}-fabric.npz',edge=edge,waist=src['waist'])
    return pos


def queen_boot(body,sign,x,y):
    # The heel sits below the tibia. The long axis points slightly outwards.
    rows = np.array([(0,3.03,-9.48,2.85),(.14,3.27,-9.73,3.05),(.38,3.32,-9.79,3.12),
                     (.56,3.31,-9.76,3.13),(.68,3.20,-9.62,3.05),(.83,3.32,-9.73,3.16),
                     (1.38,3.34,-9.74,3.26),(1.96,3.22,-9.52,3.31),(2.47,3.03,-8.87,3.28),
                     (2.88,2.85,-7.48,3.21),(3.35,2.65,-5.62,3.10),(3.9,2.43,-4.18,2.97),
                     (4.54,2.24,-3.33,2.83),(5.3,2.18,-2.88,2.68),(5.6,2.24,-2.9,2.73),
                     (5.76,2.34,-2.97,2.84),(6.09,2.33,-2.95,2.83),(6.24,2.19,-2.82,2.71)])
    angle = sign*.092
    rings = []
    for z,w,front,back in rows:
        a = w*COS*(1-.15*SIN*np.clip((5-z)/2,0,1))
        b = (front+back)/2+SIN*(back-front)/2
        ring = np.column_stack((x+a*np.cos(angle)-b*np.sin(angle),
                                y+a*np.sin(angle)+b*np.cos(angle),np.full(M,z)))
        row = body.add(ring)
        if rings:
            body.bridge(prev,row,2)
        else:
            centre = body.add(ring.mean(0,keepdims=True))[0]
            body.faceset(np.column_stack((np.full(M,centre),np.roll(row,-1),row)),2)
        rings.append(ring)
        prev = row
    return prev,np.vstack(rings),1.


def boot(out,name,sign,body,ax,ay):
    if name=='queen_body':
        return queen_boot(body,sign,sign*ax,ay)
    scale,reference = {'king_body':(.868,(7.85,4.05)), 'bishop_body':(.695,(6.28,5.50)),
                       'rook_body':(.866,(8.61,3.47)), 'knight_rider':(.76,(6.79,4.12))}[name]
    raw = np.load(out/f'{name}-boot{sign}.npz')
    v = raw['v'].copy()
    v[:,:2] -= [sign*reference[0],reference[1]]
    v[:,2] -= v[:,2].min()
    angle = np.radians(sign*dict(king_body=-10,bishop_body=-4,rook_body=-3,knight_rider=-4)[name])
    c,s = np.cos(angle),np.sin(angle)
    v[:,:2] = v[:,:2] @ np.array([[c,s],[-s,c]])
    v *= scale
    v[:,:2] += [sign*ax,ay]
    indices = body.add(v)
    body.faceset(indices[raw['f']],0,raw)
    return indices[raw['edge']],v,scale


def lower(out,name,hemline):
    raw = np.load(out/f'{name}-torso.npz')
    m = Part(raw)
    low,hem,waist,ankle,cy,ax,h,rx,ry,knee = SPECS[name]
    ay = dict(queen_body=.64,king_body=3.45,bishop_body=3.45,rook_body=2.56,knight_rider=5.23)[name]
    report = {}
    last = []
    crotch = h*.831
    # Junction of the two legs. Each medial semicircle terminates at the same saddle.
    arc = np.linspace(0,np.pi,M//2+1)
    inner = m.add(np.column_stack((np.zeros(len(arc)),cy+.71*ry*np.cos(arc),
                                   crotch+ry*(.17-.34*np.sin(arc)))))
    for sign in (1,-1):
        foot,v,scale = boot(out,name,sign,m,ax,ay)
        edgeZ = v[:,2].max()
        test = Outline(hemline).contains_points(v[:,:2])
        dist = cKDTree(hemline).query(v[:,:2])[0]
        report[str(sign)] = dict(foot_scale=scale,foot_vertices=len(v),outside=int((~test).sum()),
                                 margin_mm=float(np.min(np.where(test,dist,-dist))),z_cut=float(edgeZ),
                                 ankle=[sign*ax,ay,float(edgeZ)],knee=[sign*ax*.912,3.56 if name=="knight_rider" else cy-.86,knee])
        start = edgeZ + (1.9 if name=='bishop_body' else .68)
        # z, lateral offset, sagittal offset, transverse and sagittal radii.
        widths = {'queen_body':(2.11,2.58), 'king_body':(2.59,3.44), 'bishop_body':(2.41,3.11),
                  'rook_body':(3.11,3.87), 'knight_rider':(2.68,3.16)}
        w,d = widths[name]
        radius = rx*.373
        tibia = knee-start
        femur = crotch-knee
        rows = np.array([
            [start,ax,ay,w,d],
            [start+tibia*.18,ax*.99,ay*.7+cy*.3,min(w*.90,radius*.80),min(d*.89,ry*.461)],
            [start+tibia*.53,ax*.96,cy+.46,radius*.995,ry*.595],
            [start+tibia*.68,ax*.945,cy+.28,radius*1.035,ry*.60],
            [knee-tibia*.105,ax*.918,cy-.61,radius*.89,ry*.486],
            [knee,ax*.912,cy-.86,radius*.92,ry*.508],
            [knee+femur*.112,ax*.906,cy-.54,radius*.95,ry*.524],
            [knee+femur*.45,ax*.872,cy-.26,rx*.405,ry*.662],
            [knee+femur*.74,ax*.837,cy-.18,rx*.438,ry*.755],
            [crotch-.21*ry,rx*.481,cy-.12,rx*.46,ry*.801]])
        if name=="knight_rider":
            rows[1,3:] = [2.52,2.94]
            rows[1:7,2] = [4.91,4.52,4.28,3.86,3.56,3.59]
            rows[2:5,4] = [3.17,3.14,2.78]
        axis = PchipInterpolator(rows[:,0],rows[:,1:],axis=0)
        prev = None
        for z in np.unique(np.r_[np.linspace(start,rows[-1,0],55),rows[:,0]]):
            x,y,w,d = axis(z)
            p = ellipse(sign*x,y,z,w,d)
            calf = np.exp(-((z-knee+.38*tibia)/(.23*tibia))**2)
            p[:,0] += sign*.043*w*calf*SIN
            p[:,1] -= .024*ry*np.exp(-((z-knee)/(.19*ry))**2)*np.maximum(-SIN,0)**5
            row = m.add(p)
            if prev is None:
                m.zip(foot,row,(sign*ax,ay),2)
            else:
                m.bridge(prev,row)
            prev = row
        # Turn the outside of each thigh into one half of the lower pelvis.
        ang = np.linspace(-np.pi/2,np.pi/2,M//2+1)[1:-1]
        outer = m.add(np.column_stack((sign*rx*.965*np.cos(ang),cy+ry*.84*np.sin(ang),
                                      crotch+ry*(.1+.07*np.sin(ang)**2))))
        # start at the lateral point of each ring to avoid twisting the seam
        ring = np.r_[outer,inner]
        ring = np.roll(ring,1-M//4)
        if sign<0:
            ring = np.roll(ring[::-1],M//2+1)
        m.bridge(prev,ring)
        last.append(outer)
    prev = np.roll(np.r_[last[0],inner[0],last[1][::-1],inner[-1]],1-M//4)
    for z,sw,sd,shift in [(crotch+.37*ry,.977,.926,.04),
                           (crotch+.62*ry,.995,.988,.08),
                           (h,1,1,.074),(h+(waist-h)*.35,.97,.973,.035),
                           (waist-1.4,.927,.93,0),(waist-.76,.924,.93,0)]:
        row = m.add(ellipse(0,cy+shift*ry,z,rx*sw,ry*sd))
        m.bridge(prev,row)
        prev = row
    m.zip(prev,raw['waist'],(0,cy),1)
    m.soften(crotch,ry,waist)
    m.save(out/f'{name}-figure.npz',waist=raw['waist'])
    print(name,[(r['outside'],round(r['margin_mm'],3)) for r in report.values()],flush=True)
    (out/f'{name}-stance.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__':
    out = Path(sys.argv[1])
    for item in sys.argv[2:] or SPECS:
        lower(out,item,garment(out,item))
