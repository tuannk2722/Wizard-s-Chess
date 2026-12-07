"""Clip a closed scan against a seeded Voronoi diagram, preserving its exterior UVs."""
import math
import random

import bmesh
from mathutils import Vector


def voronoi_cells(template, count, inside_material):
    rng = random.Random(179)
    template.normal_update()
    surface = sorted(template.verts,key=lambda v:(v.co.z,v.co.x,v.co.y))
    candidates = []
    for v in rng.sample(surface,min(len(surface),550)):
        # Place sites inside the scan, with finer pieces around shoulder contact.
        inset = rng.uniform(.0009,.0045)
        candidates.append(v.co-v.normal*inset)
    seeds = [candidates.pop(0)]
    while len(seeds) < count:
        def separation(point):
            spacing = min((point-s).length_squared for s in seeds)
            if len(seeds) < 15:
                return spacing
            chip_zone = Vector((-.006,.010,.040))
            return spacing * math.exp(-((point-chip_zone).length/.009)**2)
        candidate = max(candidates,key=separation)
        candidates.remove(candidate)
        seeds.append(candidate)
    for index,seed in enumerate(seeds):
        cell = template.copy()
        for other in sorted((s for i,s in enumerate(seeds) if i!=index),
                            key=lambda s:(s-seed).length_squared):
            normal = (other-seed).normalized()
            middle = (other+seed)*.5
            projections = [(v.co-middle).dot(normal) for v in cell.verts]
            if not projections or min(projections)>0:
                cell.clear()
                break
            if max(projections)<0.00000005:
                continue
            result = bmesh.ops.bisect_plane(cell,
                geom=[*cell.verts,*cell.edges,*cell.faces],dist=0.00000001,
                plane_co=middle,plane_no=normal,clear_outer=True)
            rim = [e for e in result["geom_cut"] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
            for face in bmesh.ops.holes_fill(cell,edges=rim,sides=0)["faces"]:
                face.material_index=inside_material
                face.smooth=False
        if not cell.faces or abs(cell.calc_volume())<1e-9:
            cell.free()
            continue
        bmesh.ops.recalc_face_normals(cell,faces=list(cell.faces))
        caps = [f for f in cell.faces if f.material_index==inside_material]
        cap_triangles = bmesh.ops.triangulate(cell,faces=caps)["faces"]
        # Leave edges shared with the adjoining cell; facet the interior only.
        for face in cap_triangles:
            if face.calc_area()<.000002:
                continue
            normal=face.normal.copy()
            center=face.calc_center_median()
            v=bmesh.ops.poke(cell,faces=[face])["verts"][0]
            v.co += normal*.00021*math.sin(center.x*1850+center.y*1170+center.z*1550)
        yield cell
