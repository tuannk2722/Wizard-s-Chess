"""Measure saved trial surfaces, including seams and clearance from the visible side."""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).parent))
from samples import Q, K, LEG, open_blend, read_json, write_json, world_vertices
from prepare import Surface, mask, triangles
from measure import stitched_section


def stats(values):
    return np.percentile(values, [0, 5, 50, 95, 100]).tolist()


def tree(v, f):
    return BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)


def check_shell(obj, out, name):
    original = np.load(out / f"{name}.npz")
    v, f = original["v"], original["f"]
    allowed = mask(name, v)[f].all(axis=1)
    points = world_vertices(obj) * 1000
    mesh = obj.data
    mat = np.empty(len(mesh.polygons), np.int32)
    src = np.empty_like(mat)
    mesh.polygons.foreach_get("material_index", mat)
    mesh.attributes["M3B_source"].data.foreach_get("value", src)
    faces = triangles(mesh)
    print("ids", src.min(), src.max(), len(faces), len(mat), flush=True)
    parents = np.empty(len(faces), np.int32)
    mesh.loop_triangles.foreach_get("polygon_index", parents)
    mat, src = mat[parents], src[parents]
    src -= 1
    old = (src >= 0) & (mat == 0)
    prev = v[f[src[old]]]
    now = points[faces[old]]
    delta = np.minimum.reduce([np.abs(prev-np.roll(now, k, axis=1)).max(axis=(1,2)) for k in range(3)])
    retained = np.zeros(len(f), bool)
    retained[src[old][delta < .0001]] = True
    leak = ~allowed & ~retained
    print(name, "outside", leak.sum(), "changed", (~retained).sum(), stats(delta))
    if leak.any():
        loc = v[f[leak]].mean(1)
        print("LEAK", loc.min(0), loc.max(0))
    np.savez(out / (name+"-difference.npz"), previous=v[f[~retained]].mean(1), inner=points[faces[mat==1]].mean(1))
    exterior = faces[mat == 0]
    bvh = tree(points, exterior)
    sample = v[f[~allowed][::157]].mean(1)
    bvh_dev = [bvh.find_nearest(p)[3] for p in sample]
    kd = KDTree(len(points))
    for i, p in enumerate(points):
        kd.insert(p, i)
    kd.balance()
    kd_dev = [kd.find(p)[2] for p in v[f[~allowed][::157,0]]]
    inside = faces[mat == 1]
    inner = points[inside].mean(1)
    band = inner[:,2] > (6.7 if name == Q else -.30)
    wall = np.array([bvh.find_nearest(p)[3] for p in inner[band]])
    near = inner[band][wall.argmin()]
    result = dict(protected=int((~allowed).sum()), protected_differences=int(leak.sum()),
                  edited_faces=int((~retained).sum()), inner_triangles=len(inner),
                  protected_samples=len(sample), kd=stats(kd_dev), bvh=stats(bvh_dev),
                  wall=stats(wall), wall_samples=len(wall), thinnest=near.tolist())
    print(result, flush=True)
    return result


def topology(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    result = dict(V=len(bm.verts), F=len(bm.faces), open_or_nonmanifold=sum(not e.is_manifold for e in bm.edges),
                  inconsistent=sum(not e.is_contiguous for e in bm.edges),
                  euler=len(bm.verts)-len(bm.edges)+len(bm.faces), volume_mm3=bm.calc_volume(signed=True)*1e9)
    bm.free()
    return result


def clearance(obj, leg, out):
    a = Surface([obj])
    b = Surface([leg])
    body = tree(a.vertices, a.triangles)
    limb = tree(b.vertices, b.triangles)
    hits = body.overlap(limb)
    samples = np.concatenate((b.vertices,b.vertices[b.triangles].mean(1)))
    gap = np.array([body.find_nearest(p)[3] for p in samples])
    bands = {}
    for low, high in [(0, 5.4), (5.4, 10), (10, 24), (24, 30), (30, 46), (46, 54)]:
        subset = (samples[:,2]>=low)&(samples[:,2]<high)
        bands[str(low)] = stats(gap[subset])
    return dict(intersections=len(hits), samples=len(gap), distances=stats(gap),
                nearest=samples[gap.argmin()].tolist(), bands=bands)


def rays(surface, out, name):
    paths = []
    if name == Q:
        for x in np.linspace(5.3,10.8,23):
            for y in np.linspace(.5,3.5,13):
                paths.append((x,y))
    else:
        ref = read_json(out / "prop-reference.json")
        hull = np.asarray(ref["projection"]) - ref["origin_mm"][:2] + [0,ref["offset_y"]]
        # Include all projected edges, the central ray and interior traces.
        for t in np.linspace(0, 1, 9, endpoint=False):
            paths.extend((1-t)*hull+t*np.roll(hull, -1, axis=0))
        paths.extend(hull*.5)
        paths.append((0.,0.))
    start = surface.low[2]-1
    first = [surface.ray((x,y,start), (0,0,1), 110)[0][1][2] for x,y in paths]
    return dict(paths=len(paths), first_hit_z=stats(first))


def sections(objects, name, out):
    result, data = {}, {}
    planes = ([(2,z) for z in (1.49, 5.45, 6.013, 18.04, 26.06, 30.07, 46.31, 51.32)] + [(0,8.8)]
              if name==Q else [(2,z) for z in (-1.04, -.64, .05, 2.8, 6.8, 7.32)] + [(0,0), (1,0)])
    for obj in objects:
        surf = Surface([obj])
        for axis, value in planes:
            key = f"{obj.name}_{'xyz'[axis]}{value}"
            level, seg = surf.section(axis, (value-surf.low[axis])/surf.span[axis])
            data[key] = np.delete(seg, axis, 2)
            result[key] = stitched_section(seg, axis)
    np.savez(out / f"{name}-sections.npz", **data)
    write_json(out / f"{name}-sections.json", result)


def main(out):
    for name in (Q,K):
        objects = open_blend(out / f"{name}-sample.blend")
        obj = bpy.data.objects[name]
        row = check_shell(obj,out,name)
        row["topology"] = {o.name:topology(o) for o in objects}
        if name == Q:
            row["gap"] = clearance(obj, bpy.data.objects[LEG], out)
        row["after"] = rays(Surface(objects),out,name)
        print(row, flush=True)
        sections(objects,name,out)
        row["before"] = rays(Surface(open_blend(out/"rest"/f"{name}.blend")),out,name)
        write_json(out / f"{name}-qa.json", row)


if __name__ == "__main__":
    main(Path(sys.argv[-1]))
