"""Audit the baked contact, seated clearance and sweep timing in the M2 scene."""
import bpy
from mathutils.bvhtree import BVHTree


def surface(obj, graph):
    mesh = obj.evaluated_get(graph)
    points = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    return BVHTree.FromPolygons(points, [tuple(face.vertices) for face in mesh.data.polygons])


scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
markers = scene.timeline_markers
impact = markers["Impact"].frame
throne = bpy.data.objects["ThroneUnified"]
queen = bpy.data.objects["QueenUnified"]
victim = surface(bpy.data.objects["KnightScan"], graph)
socket = bpy.data.objects["ImpactSocket"]
positions = []
for frame in range(scene.frame_start, scene.frame_end+1):
    scene.frame_set(frame)
    chair = surface(throne, graph)
    if frame <= impact and bool(chair.overlap(victim)) != (frame == impact):
        raise ValueError(f"Unexpected throne/knight contact at frame {frame}")
    if chair.overlap(surface(queen, graph)):
        raise ValueError(f"Queen crosses throne at frame {frame}")
    positions.append(socket.matrix_world.translation.copy())

start = markers["WindUp"].frame
end = markers["FollowThrough"].frame
assert 7 <= end - start <= 9
impulse_speed = (positions[impact] - positions[impact-1]).length * scene.render.fps
previous_max = max((b-a).length * scene.render.fps
                   for a,b in zip(positions[:start-1],positions[1:start]))
assert impulse_speed > previous_max * 2
print("PASS queen/throne clearance throughout the clip and first impact", impact,
      "swing frames", end-start, "socket speed m/s at impact", impulse_speed)
