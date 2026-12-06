"""Audit the two carved solids and contact on the reopened Blender lab scene."""
import bpy
import bmesh
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
queen = bpy.data.objects["QueenUnified"]
throne = bpy.data.objects["ThroneUnified"]
for obj in (queen, throne):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    if any(not edge.is_manifold for edge in mesh.edges):
        raise ValueError(f"{obj.name} has an open or non-manifold edge")
    first = next(iter(mesh.verts))
    seen = {first}
    queue = [first]
    while queue:
        vertex = queue.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    volume = mesh.calc_volume(signed=True)
    if len(seen) != len(mesh.verts) or volume <= 0:
        raise ValueError(f"{obj.name} contains detached or inverted shells")
    print(obj.name, len(seen), "vertices, one closed shell, volume m3", volume)
    mesh.free()
    data = obj.data
    data.calc_loop_triangles()
    triangles = [tuple(t.vertices) for t in data.loop_triangles]
    tree = BVHTree.FromPolygons([v.co for v in data.vertices],triangles,all_triangles=True)
    assert not any(i < j and set(triangles[i]).isdisjoint(triangles[j])
                   for i,j in tree.overlap(tree)), f"{obj.name} has intersecting triangles"

rig = queen.find_armature()
assert rig and queen.get("heatPaintedVertices", 0) > 0
assert not throne.modifiers and not bpy.data.objects.get("QueenSeatedScan")
head = queen.vertex_groups["Head"].index
for vertex in queen.data.vertices:
    total = sum(group.weight for group in vertex.groups)
    assert abs(1 - total) < .001
    if vertex.co.z > .075:
        assert any(group.group == head and group.weight > .999 for group in vertex.groups)
print("Bone Heat vertices", queen["heatPaintedVertices"])
worst = (0, 0, "")
for frame in range(scene.timeline_markers["GripOn"].frame, scene.timeline_markers["ThronePlaced"].frame+1):
    scene.frame_set(frame)
    for side in ("L", "R"):
        tip = rig.matrix_world @ rig.pose.bones["Hand_" + side].tail
        grip = bpy.data.objects["Grip_" + side].matrix_world.translation
        worst = max(worst, ((tip-grip).length,frame,side))
print("Largest fingertip/socket deviation (m, frame, side)", worst)

assert worst[0] < .0006, "Grip drift exceeds 1% of a square"
