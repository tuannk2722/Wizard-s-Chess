"""Independently reopen Blender scenes. Measure foot-to-hem, torso and garment separations."""
from pathlib import Path
import sys

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).parent))
from source import NAMES, open_blend, read_json, triangles, world_vertices, write_json
from measure import Surface, stitched_section


def tree(v,f):
    unique,idx = np.unique(f.ravel(),return_inverse=True)
    return BVHTree.FromPolygons(v[unique].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)


def checkpart(obj,data):
    mesh = obj.data
    f = triangles(mesh)
    v = world_vertices(obj)*1000
    assert np.array_equal(f,data['f'])
    deviation = np.max(abs(v-data['v']))
    assert deviation<.0001
    if data['uv'].size:
        uv = np.empty((len(mesh.loops),2),np.float32)
        mesh.uv_layers.active.uv.foreach_get("vector",uv.ravel())
        assert np.array_equal(uv,data['uv'].reshape(-1,2))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    defects = sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
    border = sum(e.is_boundary for e in bm.edges)
    inconsistent = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    bm.free()
    fresh = f[data['src']<0]
    bvh = tree(v,fresh)
    overlaps = [(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(fresh[i]) & set(fresh[j])]
    locations = [v[fresh[i]].mean(0).round(3).tolist() for i,j in overlaps[:3]]
    return dict(vertices=len(v),faces=len(f),new_faces=len(fresh),boundary=border,nonmanifold=defects,
                winding=inconsistent,new_self_intersections=len(overlaps),samples=locations,
                roundtrip_max=float(deviation),uv_checked=bool(data['uv'].size))


def assess(out,name):
    objects = open_blend(out/(name+".blend"))
    a,b = [bpy.data.objects[name+"."+kind] for kind in ("figure","fabric")]
    va,vb = [world_vertices(o)*1000 for o in (a,b)]
    da,db = [np.load(out/f"{name}-{kind}.npz") for kind in ("figure","fabric")]
    fa,fb = da["f"],db["f"]
    result = dict(figure=checkpart(a,da),fabric=checkpart(b,db))
    top = vb[:,2].max()
    core = fa[va[fa,2].max(1)<top-.002]
    skirt = tree(vb,fb)
    collisions = tree(va,core).overlap(skirt)
    result["crossings"] = len(collisions)
    result["seam"] = float(abs(va[da["waist"]]-vb[db["waist"]]).max())
    result["expected_boundary"] = int(len(db['waist'])+len(db['edge']))
    mask = (va[:,2] < top-1.5)&(va[:,2]>vb[:,2].min())&(abs(va[:,0])<14)
    pts = va[mask]
    distances = [skirt.find_nearest(p)[3] for p in pts]
    result["body_clearance"] = np.percentile(distances,[0,5,50,95]).tolist()
    result["nearest"] = pts[np.argmin(distances)].tolist()
    result["samples"] = len(distances)
    print(name,result,flush=True)
    if "quick" in sys.argv:
        return
    sections = {}
    curves = {}
    knee = read_json(out/f"{name}-stance.json")["1"]["knee"][2]
    for obj,key in ((a,"body"),(b,"skirt")):
        surf = Surface([obj])
        for title,z in zip(("low","knee","thigh","hip"),(float(vb[:,2].min())+.96,knee+.007,.683*top,.871*top)):
            level,seg = surf.section(2,(z-surf.low[2])/surf.span[2])
            sections[title+key]=seg[:,:,:2]
            curves[title+key]=stitched_section(seg,2)
    openings = []
    for x in np.linspace(-17,17,69):
        for y in np.linspace(-15,15,61):
            hit = skirt.ray_cast((x,y,-1),(0,0,1),float(top*.62))[0]
            openings.append(hit is not None)
    result["upward_cloth_hits"] = int(sum(openings))
    result["grid"] = len(openings)
    result["sections"] = curves
    write_json(out/(name+"-check.json"),result)
    np.savez(out/(name+"-cuts.npz"),**sections)


if __name__=="__main__":
    for item in NAMES:
        assess(Path(sys.argv[-1]),item)
