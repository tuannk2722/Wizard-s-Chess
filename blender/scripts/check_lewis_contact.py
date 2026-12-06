"""Check contact on the reopened Lewis scene, excluding the seated display mesh."""
import bpy
from mathutils.bvhtree import BVHTree


def surface(obj, graph):
    mesh = obj.evaluated_get(graph)
    return BVHTree.FromPolygons([mesh.matrix_world @ p.co for p in mesh.data.vertices],
                                [f.vertices[:] for f in mesh.data.polygons])


scene = bpy.context.scene
impact = scene.timeline_markers["Impact"].frame
chair = [o for o in bpy.data.objects["ThroneRoot"].children if o.get("articulatedQueen")]
victim = bpy.data.objects["KnightScan"]
tree = surface(victim, bpy.context.evaluated_depsgraph_get())
# The chair's vertices are rigid. Reject distant pairs by their world bounds first.
from mathutils import Vector
victim_box = [victim.matrix_world @ Vector(p) for p in victim.bound_box]
for frame in range(impact+1):
    scene.frame_set(frame)
    hits=[]
    for o in chair:
        box = [o.matrix_world @ Vector(p) for p in o.bound_box]
        if any(max(v[i] for v in box)<min(v[i] for v in victim_box) or
               min(v[i] for v in box)>max(v[i] for v in victim_box) for i in range(3)):
            continue
        if surface(o,bpy.context.evaluated_depsgraph_get()).overlap(tree):
            hits.append(o.name)
    if bool(hits)!=(frame==impact):
        raise ValueError(f"Unexpected contact at frame {frame}: {hits}")
print("PASS first throne/knight surface contact", impact, hits)
