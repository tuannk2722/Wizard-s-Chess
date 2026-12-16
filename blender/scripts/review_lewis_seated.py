"""Render the source and the real seated skin from identical cameras, then test both elbows."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m2_step1_sculpt import QUEEN_HEIGHT, load_normalized_queen

source, out = map(lambda s: Path(s).resolve(), sys.argv[sys.argv.index("--") + 1 :])
scene = bpy.context.scene
queen = bpy.data.objects["QueenUnified"]
chair = bpy.data.objects["ThroneUnified"]
rig = bpy.data.objects["QueenRig"]
scene.frame_set(0)
graph = bpy.context.evaluated_depsgraph_get()


def surface(obj):
    state = obj.evaluated_get(graph)
    points = [state.matrix_world @ v.co for v in state.data.vertices]
    return BVHTree.FromPolygons(points, [tuple(poly.vertices) for poly in state.data.polygons])


def audit_hand_release():
    """Check skin regions after deformation, including every in-between frame."""
    names = [group.name for group in queen.vertex_groups]
    owners = [names[max(v.groups, key=lambda group: group.weight).group] for v in queen.data.vertices]
    regions = {"head": {"Head", "Neck"}, "right": {"Hand_R"}, "left": {"Hand_L"}}
    patches = {}
    for name, bones in regions.items():
        faces = [
            list(f.vertices) for f in queen.data.polygons if all(owners[i] in bones for i in f.vertices)
        ]
        indices = sorted({i for face in faces for i in face})
        if not indices:
            raise ValueError(f"No surface assigned to {name}")
        remap = {vertex: i for i, vertex in enumerate(indices)}
        patches[name] = (indices, [[remap[i] for i in f] for f in faces])
    for frame in range(25):
        scene.frame_set(frame)
        evaluated = queen.evaluated_get(graph)
        surfaces = {
            name: BVHTree.FromPolygons([evaluated.data.vertices[i].co for i in indices], faces)
            for name, (indices, faces) in patches.items()
        }
        for side in ("right", "left"):
            if surfaces["head"].overlap(surfaces[side]):
                raise ValueError(f"{side} hand crosses head at frame {frame}")
    scene.frame_set(0)
    return 25


release_frames = audit_hand_release()
intersections = surface(queen).overlap(surface(chair))
if intersections:
    raise ValueError(f"Seated queen crosses throne in {len(intersections)} triangle pairs")
raw = load_normalized_queen(source)
raw.data.transform(Matrix.Scale(QUEEN_HEIGHT, 4))
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "SINGLE"
sh.single_color = (0.69, 0.59, 0.47)
sh.show_shadows = False
sh.show_cavity = False
scene.render.film_transparent = True
scene.render.resolution_x = 720
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
cam = bpy.data.objects.new("Matched camera", bpy.data.cameras.new("Matched camera"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.clip_start = 0.0003


def shot(label, direction, center, span):
    look = Vector(direction)
    cam.location = Vector(center) + look.normalized() * 0.33
    cam.rotation_euler = (-look).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = span
    scene.render.filepath = str(out / (label + ".png"))
    bpy.ops.render.render(write_still=True)


for label in ["scan", "skin"]:
    raw.hide_render = label != "scan"
    queen.hide_render = chair.hide_render = label == "scan"
    for view, look in [("front", (0, -1, 0)), ("side", (1, 0, 0)), ("three", (-0.62, -1, 0.15))]:
        sh.color_type = "SINGLE"
        sh.light = "STUDIO"
        shot(label + "-" + view, look, (0, 0, 0.049), 0.110)
        sh.color_type = "TEXTURE"
        sh.light = "FLAT"
        shot(label + "-" + view + "-ivory", look, (0, 0, 0.049), 0.110)
    shot(label + "-rest-hands", (-0.18, -1, 0.08), (-0.002, -0.009, 0.061), 0.046)
sh.color_type = "SINGLE"
sh.light = "STUDIO"
raw.hide_render = chair.hide_render = True
scene.frame_set(24)
tests = {
    "seatedQueenThroneIntersections": len(intersections),
    "framesWithHandsClearOfHead": release_frames,
}
for side, sign in [("R", -1), ("L", 1)]:
    u, f, h = [rig.pose.bones[k + "_" + side] for k in ["UpperArm", "Forearm", "Hand"]]
    angle = math.degrees((u.head - f.head).angle(f.tail - f.head))
    tests[side] = {"elbowDegrees": angle, "wristWorld": [*h.head], "fingertipWorld": [*h.tail]}
    assert 160 < angle < 178
shot("extended-three", (0.40, -1, 0.40), (0, -0.020, 0.059), 0.115)
shot("extended-top", (0, -0.45, 1), (0, -0.021, 0.051), 0.112)
for side, sign in [("R", -1), ("L", 1)]:
    hand = rig.pose.bones["Hand_" + side]
    mid = (hand.head + hand.tail) / 2
    rotation = hand.matrix.to_quaternion() @ hand.bone.matrix_local.to_quaternion().inverted()
    dorsal = Vector((-0.45, -1, 0.04) if side == "R" else (0, -1, 0.04)).normalized()
    across = (rotation @ dorsal).normalized()
    along = (hand.tail - hand.head).normalized()
    for label, direction in [("palm", -across), ("backhand", across)]:
        shot(label + "-" + side, direction + 0.13 * along, mid, 0.019 if side == "R" else 0.021)
(out / "arm-test.json").write_text(json.dumps(tests, indent=2) + "\n")
