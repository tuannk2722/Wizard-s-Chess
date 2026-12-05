"""Check first mesh contact on the reopened M1 source, in authoring frames."""
import bpy
from mathutils.bvhtree import BVHTree


def world_mesh(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    points = [evaluated.matrix_world @ vertex.co for vertex in evaluated.data.vertices]
    return BVHTree.FromPolygons(points, [poly.vertices[:] for poly in evaluated.data.polygons])


scene = bpy.context.scene
chair = [obj for obj in bpy.data.objects["ThroneRoot"].children if obj.type == "MESH"]
knight = bpy.data.objects["KnightIntact"].children
impact = scene.timeline_markers["Impact"].frame
for frame in range(scene.frame_start, impact + 1):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    target = [(obj.name, world_mesh(obj, graph)) for obj in knight]
    contacts = []
    for obj in chair:
        surface = world_mesh(obj, graph)
        contacts.extend((obj.name, name) for name, other in target if surface.overlap(other))
    if contacts and frame < impact:
        raise ValueError(f"Early mesh intersection at frame {frame}: {contacts}")
    if frame == impact:
        if not any(name == "Muzzle" for _, name in contacts):
            raise ValueError(f"Expected contact with Muzzle at frame {impact}: {contacts}")
        print(f"PASS first mesh contact at source frame {frame}: {contacts}")
