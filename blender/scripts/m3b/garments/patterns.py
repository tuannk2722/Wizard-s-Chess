"""Separate raw clothing and footwear without resampling intact source faces."""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from rings import weld

# First clean source section, finished hem, waist seam, shoe extraction,
# centre Y, half-stance, pelvis Z, pelvis radii and knee Z. Millimetres.
SPECS = {
    'queen_body': (7.412,.08,59.21,0,.3,5.8,51.32,9.6,6.95,26.1),
    'king_body': (9.274,8.40,66.83,7.35,1.45,5.22,59.3,7.9,5.94,31.75),
    'bishop_body': (8.253,6.37,44.82,3.719,2.4,4.98,39.5,7.9,6.32,21.13),
    'rook_body': (11.09,7.83,51.03,6.53,1.55,5.78,44.15,9.1,6.86,23.15),
    'knight_rider': (13.225,12.71,39.41,10.51,3.93,4.41,34.3,6.61,5.21,18.45),
}


def area(p):
    return np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))/2


def loops(edges):
    links = {}
    for a,b in edges:
        links.setdefault(a,[]).append(b)
        links.setdefault(b,[]).append(a)
    assert all(len(nb)==2 for nb in links.values())
    result = []
    while links:
        a = next(iter(links))
        row = []
        while a in links:
            row.append(a)
            i,j = links.pop(a)
            a = i if i in links else j
        result.append(np.asarray(row))
    return result


def split(v,f,z,region=None):
    # Preserve winding and evaluate a shared point just once per crossed edge.
    low = v[:,2]<z
    if region is not None:
        low &= region
    sig = low[f]
    mixed = (sig[:,0]!=sig[:,1]) | (sig[:,1]!=sig[:,2])
    ids = np.nonzero(mixed)[0]
    rows = sig[ids]
    single = rows.sum(1)==1
    pos = np.argmax(rows==single[:,None],axis=1)
    a,b,c = f[ids[:,None],(pos[:,None]+np.arange(3))%3].T
    start,end = np.tile(a,2),np.r_[b,c]
    key,idx = np.unique(np.minimum(start,end)*np.int64(len(v))+np.maximum(start,end),return_inverse=True)
    u,w = key//len(v),key%len(v)
    assert np.all((v[u,2]<z)!=(v[w,2]<z))
    alpha = (z-v[u,2])/(v[w,2]-v[u,2])
    add = v[u]+alpha[:,None]*(v[w]-v[u])
    d,e = np.split(idx.reshape(-1)+len(v),2)
    cross = np.vstack([np.column_stack(t) for t in [(a,d,e),(d,b,c),(d,c,e)]])
    side = np.r_[single,~single,~single]
    new = np.vstack((v,add))
    def part(which):
        unchanged = np.flatnonzero((~mixed)&(sig[:,0]==which))
        return (np.vstack((f[unchanged],cross[side==which])),
                np.r_[unchanged,np.tile(ids,3)[side==which]])
    paths = loops(zip(d,e))
    paths = [p if area(new[p])>0 else p[::-1] for p in paths]
    return new,part(True),part(False),paths


def pieces(n,f):
    graph = coo_matrix((np.ones(f.size,np.int8),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(n,n))
    return connected_components(graph,directed=False)[1]


def compact(v,f,ids,paths):
    vi,fi = np.unique(f.ravel(),return_inverse=True)
    return v[vi],fi.reshape(-1,3),ids,[np.searchsorted(vi,p) for p in paths]


def original_uv(v,f,ids,raw):
    if not raw['uv'].size:
        return np.empty(0)
    uv = raw['uv'].reshape(-1,3,2)[ids].copy()
    ori = raw['v'][raw['f'][ids]]
    changed = np.max(abs(v[f]-ori),axis=(1,2))>0
    p = ori[changed].astype(float)
    if len(p):
        # Barycentric coordinates interpolate only within the same UV island.
        dif = p[:,1:]-p[:,:1]
        weights = (v[f[changed]]-p[:,:1]) @ np.linalg.pinv(dif)
        uv[changed] = uv[changed,:1]+weights@(uv[changed,1:]-uv[changed,:1])
    return uv


def prepare(out,name):
    source = np.load(out/(name+'-raw.npz'))
    v,f = weld(source['v'].astype(float),source['f'])
    low,hem,waist,ankle,*_ = SPECS[name]
    if ankle:
        shoe, (ft,ids),_,rows = split(v,f,ankle)
        assert len(rows)==2, (name,len(rows))
        labels = pieces(len(shoe),ft)
        for row in rows:
            sign = int(np.sign(shoe[row,0].mean()))
            take = labels[ft[:,0]]==labels[row[0]]
            a,b,c,(edge,) = compact(shoe,ft[take],ids[take],[row])
            np.savez(out/f'{name}-boot{sign}.npz',v=a,f=b,src=c,edge=edge,
                     uv=original_uv(a,b,c,source))
    v,_,(upper,idx),(rim,) = split(v,f,low)
    # Split only the central waist contour. Hands crossing the plane stay on the upper.
    v,(below,i),(above,j),rows = split(v,upper,waist)
    labels = pieces(len(v),below)
    central = labels[rim[0]]
    waist_loop, = [r for r in rows if labels[r[0]]==central]
    skirt = labels[below[:,0]]==central
    # Reuse untouched source triangles for all components other than the garment.
    garment_ids = np.unique(i[skirt])
    affected = np.zeros(len(upper),bool)
    affected[garment_ids] = True
    mask = affected[j]
    top = np.vstack((upper[~affected],above[mask]))
    top_src = np.r_[idx[~affected],idx[j[mask]]]
    for kind,tri,original,paths in [('torso',top,top_src,[waist_loop]),
                                    ('cloth',below[skirt],idx[i[skirt]],[waist_loop,rim])]:
        a,b,c,r = compact(v,tri,original,paths)
        print(name,kind,len(a),len(b),[len(row) for row in r],flush=True)
        np.savez(out/f'{name}-{kind}.npz',v=a,f=b,src=c,waist=r[0],edge=r[-1],
                 uv=original_uv(a,b,c,source))


if __name__=='__main__':
    for item in list(sys.argv[2:]) or SPECS:
        prepare(Path(sys.argv[1]),item)
