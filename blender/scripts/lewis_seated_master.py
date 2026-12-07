"""Build the articulated seated Lewis queen from the supplied scan (Blender 4.5).

Use Blender with --disable-autoexec --python-exit-code 1 --python <script>
-- <original queen.glb> <output directory>. All coordinates below are in
fractions of the scan height, facing -Y, with right on the viewer's left.
"""

import hashlib
import heapq
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m2_step1_sculpt import QUEEN_HEIGHT, QUEEN_HASH, build_scan_sampler, load_normalized_queen

# The centres travel under the mantle, along each carved cuff to its hand.
# The actual visible skin, fingers and textile come from the scanned surface.
# Each row gives a centre xyz and three local blend radii xyz.
ARMS = {
    "R": [
        (-0.140, -0.024, 0.632, 0.063, 0.069, 0.063),
        (-0.144, -0.037, 0.560, 0.059, 0.070, 0.069),
        (-0.116, -0.057, 0.504, 0.051, 0.064, 0.050),
        (-0.073, -0.080, 0.504, 0.041, 0.061, 0.037),
        (-0.061, -0.088, 0.544, 0.036, 0.053, 0.039),
        (-0.048, -0.088, 0.631, 0.024, 0.041, 0.038),
        (-0.046, -0.089, 0.679, 0.017, 0.037, 0.030),
        (-0.057, -0.091, 0.724, 0.023, 0.031, 0.033),
        (-0.062, -0.098, 0.764, 0.024, 0.030, 0.044),
        (-0.065, -0.098, 0.788, 0.019, 0.031, 0.021),
    ],
    "L": [
        (0.137, -0.017, 0.635, 0.062, 0.069, 0.063),
        (0.144, -0.037, 0.553, 0.057, 0.065, 0.065),
        (0.137, -0.052, 0.491, 0.057, 0.068, 0.057),
        (0.108, -0.072, 0.461, 0.052, 0.061, 0.047),
        (0.052, -0.087, 0.457, 0.044, 0.054, 0.037),
        (0.006, -0.099, 0.456, 0.034, 0.045, 0.031),
        (-0.038, -0.106, 0.457, 0.032, 0.038, 0.033),
        (-0.068, -0.109, 0.469, 0.027, 0.035, 0.024),
        (-0.081, -0.111, 0.476, 0.014, 0.024, 0.012),
    ],
}
BONE_POINTS = {"R": (0, 3, 6, 9), "L": (0, 3, 5, 8)}


# Only use the scan's visible exterior. The division hidden inside it
# follows the front apron, the nearly horizontal seat and the tall back.
def chair_field(x, y, z):
    apron = -0.083 + 0.026 * (1 - np.minimum((x / 0.19) ** 2, 1))
    seat = 0.239 + 0.026 * np.clip((y + 0.09) / 0.17, 0, 1) + 0.005 * (x / 0.20) ** 2
    back = 0.066 + 0.014 * np.clip((z - 0.26) / 0.27, 0, 1)
    lower = np.maximum(apron - y, z - seat)
    upper = np.maximum(back - y, z - (0.517 + 0.003 * np.cos(x * 15)))
    # A small fillet on the hidden inner seat/back corner.
    blend = np.maximum(0.017 - np.abs(lower - upper), 0)
    return np.minimum(lower, upper) - blend * blend / 0.068


def arm_field(x, y, z, side):
    # In the folded scan the pads are pressed together. Their inner relief,
    # web and opposing thumb have to remain part of the hand when it opens.
    rows = ARMS[side][: 7 if side == "R" else 6]
    branches = list(zip(rows, rows[1:]))
    if side == "R":
        heel = (-0.049, -0.092, 0.704, 0.018, 0.023, 0.026)
        palm = (-0.059, -0.094, 0.739, 0.029, 0.024, 0.025)
        branches.extend([(rows[-1], heel), (heel, palm)])
        for dx, length in [(-0.023, 0.052), (-0.009, 0.069), (0.005, 0.071), (0.019, 0.058)]:
            start = (-0.060 + dx, -0.093 + min(dx, 0) * -0.66, 0.744, 0.009, 0.016, 0.015)
            knuckle = (start[0] - 0.005, -0.096 + min(dx, 0) * -0.91, 0.761, 0.0079, 0.014, 0.011)
            tip = (
                start[0] - 0.008 + dx * 0.12,
                -0.101 + min(dx, 0) * -1.11,
                0.735 + length,
                0.0052,
                0.010,
                0.007,
            )
            if dx < -0.020:
                # The little finger wraps around the cheek towards the ear.
                start = (-0.074, -0.077, 0.741, 0.009, 0.016, 0.016)
                knuckle = (-0.081, -0.053, 0.758, 0.0078, 0.015, 0.012)
                tip = (-0.084, -0.035, 0.788, 0.0058, 0.013, 0.008)
            branches.extend([(start, knuckle), (knuckle, tip)])
        branches.append(
            ((-0.038, -0.100, 0.718, 0.013, 0.019, 0.018), (-0.025, -0.112, 0.754, 0.0075, 0.011, 0.012))
        )
    else:
        heel = (-0.017, -0.096, 0.452, 0.024, 0.021, 0.022)
        palm = (-0.036, -0.096, 0.454, 0.021, 0.025, 0.027)
        branches.extend([(rows[-1], heel), (heel, palm)])
        for dz, extension in [(-0.021, 0.030), (-0.007, 0.047), (0.007, 0.050), (0.021, 0.043)]:
            start = (-0.045, -0.096, 0.455 + dz, 0.016, 0.019, 0.0087)
            knuckle = (-0.059, -0.097, 0.455 + dz, 0.014, 0.016, 0.0080)
            tip = (
                -0.047 - extension,
                -0.091 - (dz + 0.02) * 0.2,
                0.459 + dz * 1.14,
                0.0065,
                0.010,
                0.0055,
            )
            branches.extend([(start, knuckle), (knuckle, tip)])
        branches.append(
            ((-0.029, -0.094, 0.470, 0.015, 0.020, 0.016), (-0.058, -0.086, 0.500, 0.009, 0.012, 0.008))
        )
    value = None
    for a, b in branches:
        radii = [(a[k + 3] + b[k + 3]) * 0.5 for k in range(3)]
        axis = [(b[k] - a[k]) / radii[k] for k in range(3)]
        pts = (x, y, z)
        u = np.clip(
            sum((pts[k] - a[k]) * axis[k] / radii[k] for k in range(3)) / sum(v * v for v in axis), 0, 1
        )
        rr = [a[k + 3] + u * (b[k + 3] - a[k + 3]) for k in range(3)]
        dist = np.sqrt(sum(((pts[k] - a[k] - u * (b[k] - a[k])) / rr[k]) ** 2 for k in range(3)))
        field = (dist - 1) * min(radii)
        value = field if value is None else np.minimum(value, field)
    return value


def cutter_field(name, field, low, high, step=0.004):
    # A positive padding layer closes the cutter outside the scan bounds.
    axes = [np.arange(a, b + step, step) for a, b in zip(low, high)]
    x, y, z = np.ix_(*axes)
    values = np.asarray(field(x, y, z), dtype=np.float32)
    for dim in range(3):
        for edge in (0, -1):
            section = [slice(None)] * 3
            section[dim] = edge
            values[tuple(section)] = 0.04
    grid = openvdb.FloatGrid(background=0.05)
    grid.copyFromArray(values)
    verts, tris, quads = grid.convertToPolygons(adaptivity=0.012)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((np.asarray(verts) * step + low).tolist(), [], list(tris) + list(quads))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def apply_boolean(obj, operation, cutter):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("Carving", "BOOLEAN")
    mod.operation = operation
    mod.solver = "MANIFOLD"
    mod.object = cutter
    mod.material_mode = "TRANSFER"
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if not obj.data.polygons:
        raise RuntimeError(f"Empty {obj.name} after {operation}")


def shoulder_distance(x, y, z, side):
    sign = -1 if side == "R" else 1
    return np.sqrt(
        ((x - sign * 0.148) / 0.057) ** 2 + ((y + 0.015) / 0.052) ** 2 + ((z - 0.635) / 0.067) ** 2
    )


def open_arm_seam(queen, side, interior):
    # Offset two level sets, not polygon normals: at folded fingertips the
    # latter can cross and leave a bridge to the adjacent forearm.
    def volume(offset):
        def field(x, y, z):
            signed = arm_field(x, y, z, side) - offset
            if side != "R" or offset < 0:
                return signed
            # Open an outward path for the fingers. A complementary mould
            # around a bent little finger otherwise traps it inside the cheek.
            opened = signed.copy()
            for k in range(1, 24):
                dx = max(1, round(0.7 * k))
                swept = np.maximum(signed[dx:, k:, :], 0.634 - z)
                np.minimum(opened[:-dx, :-k, :], swept, out=opened[:-dx, :-k, :])
            return opened

        return cutter_field(
            "Sleeve separation",
            field,
            (-0.25, -0.21, 0.365),
            (0.25, 0.092, 0.846),
            0.0025,
        )

    arm = volume(0.0011)
    inside = volume(-0.0011)
    apply_boolean(arm, "DIFFERENCE", inside)
    bpy.data.objects.remove(inside, do_unlink=True)
    root = cutter_field(
        "Shoulder bridge",
        lambda x, y, z: shoulder_distance(x, y, z, side) - 1,
        (-0.24, -0.09, 0.54),
        (0.24, 0.065, 0.73),
        0.004,
    )
    apply_boolean(arm, "DIFFERENCE", root)
    bpy.data.objects.remove(root, do_unlink=True)
    if side == "R":
        # Keep the full supporting hand when the inner right sleeve is opened.
        left_hand = cutter_field(
            "Palm over right sleeve",
            lambda x, y, z: arm_field(x, y, z, "L") + 0.001,
            (-0.13, -0.17, 0.395),
            (0.015, -0.035, 0.528),
            0.0024,
        )
        apply_boolean(arm, "DIFFERENCE", left_hand)
        bpy.data.objects.remove(left_hand, do_unlink=True)
    arm.data.materials.append(interior)
    apply_boolean(queen, "DIFFERENCE", arm)
    bpy.data.objects.remove(arm, do_unlink=True)


def prepare_scan(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00002)
    if any(not e.is_manifold for e in bm.edges):
        raise ValueError("Original scan did not weld to a closed surface")
    bm.to_mesh(obj.data)
    bm.free()
    # Replace the scan's archival unlit shader with rough ivory. Leave all
    # original texture images, colour spaces and per-corner UVs untouched.
    for mat in set(obj.data.materials):
        nodes = mat.node_tree.nodes
        tex = next(n for n in nodes if n.type == "TEX_IMAGE")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.84
        output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        mat.node_tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
        nodes.active = tex


def components_of(bm):
    pending = set(bm.verts)
    components = []
    while pending:
        stack = [pending.pop()]
        component = []
        while stack:
            v = stack.pop()
            component.append(v)
            for edge in v.link_edges:
                neighbor = edge.other_vert(v)
                if neighbor in pending:
                    pending.remove(neighbor)
                    stack.append(neighbor)
        components.append(component)
    return sorted(components, key=len, reverse=True)


def discard_cut_islands(obj):
    # Discard small chips in narrow cuts, preserving the main shell.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    components = components_of(bm)
    for component in components[1:]:
        if len(component) > len(components[0]) * 0.007:
            raise ValueError("The carve released a substantial part of the sculpture")
        bmesh.ops.delete(bm, geom=component, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()


def topology(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    shells = [len(component) for component in components_of(bm)]
    bad = sum(not edge.is_manifold for edge in bm.edges)
    volume = bm.calc_volume(signed=True)
    bm.free()
    return dict(
        vertices=len(obj.data.vertices),
        faces=len(obj.data.polygons),
        shells=sorted(shells, reverse=True),
        nonManifoldEdges=bad,
        volume=volume,
    )


def sleeve_ownership(mesh, positions):
    # Skin topology distinguishes two nearly coincident sides of each slit.
    # Grow from the free sleeves and blend only through their shared shoulders.
    count = len(positions)
    edges = np.empty(len(mesh.edges) * 2, np.int32)
    mesh.edges.foreach_get("vertices", edges)
    edges = edges.reshape(-1, 2)
    lengths = np.linalg.norm(positions[edges[:, 1]] - positions[edges[:, 0]], axis=1)
    adjacent = [[] for _ in range(count)]
    for (i, j), length in zip(edges, lengths):
        adjacent[i].append((int(j), float(length)))
        adjacent[j].append((int(i), float(length)))
    free = np.ones(count, bool)
    for side in ARMS:
        free &= shoulder_distance(*positions.T, side) > 1.42
    owners = np.full(count, -1, np.int8)
    remaining = set(np.flatnonzero(free))
    sides = list(ARMS)
    while remaining:
        component = []
        stack = [remaining.pop()]
        while stack:
            i = stack.pop()
            component.append(i)
            for j, _ in adjacent[i]:
                if j in remaining:
                    stack.append(j)
                    remaining.remove(j)
        region = positions[component]
        fractions = [np.mean(arm_field(*region.T, side) < 0.004) for side in sides]
        owner = np.argmax(fractions) + 1 if max(fractions) > 0.80 else 0
        owners[component] = owner
    if any(np.sum(owners == i) < 3000 for i in (0, 1, 2)):
        raise ValueError("Sleeves must separate from the torso below the shoulders")
    # At each shoulder use geodesic distance to the sleeve and to the body.
    # This also handles the closed face beneath the supporting palm.
    boundary = np.unique(edges[(owners[edges[:, 0]] < 0) != (owners[edges[:, 1]] < 0)])
    distances = []
    for k in (0, 1, 2):
        d = np.full(count, np.inf)
        seeds = boundary[owners[boundary] == k]
        queue = [(0, int(i)) for i in seeds]
        d[seeds] = 0
        heapq.heapify(queue)
        while queue:
            dist, i = heapq.heappop(queue)
            if dist > d[i]:
                continue
            for j, length in adjacent[i]:
                step = dist + length
                if owners[j] < 0 and step < d[j]:
                    d[j] = step
                    heapq.heappush(queue, (step, j))
        distances.append(d)
    result = {}
    for k, side in enumerate(sides, 1):
        influence = (owners == k).astype(float)
        mask = (owners < 0) & np.isfinite(distances[k])
        a, b = distances[0][mask], distances[k][mask]
        blend = np.divide(a, a + b, out=np.ones_like(a), where=np.isfinite(a))
        influence[mask] = blend * blend * (3 - 2 * blend)
        result[side] = influence
    return result, edges


def rig_seated(queen):
    arm = bpy.data.armatures.new("Lewis seated skeleton")
    obj = bpy.data.objects.new("QueenRig", arm)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, start, end, parent=None):
        b = arm.edit_bones.new(name)
        b.head = Vector(start) * QUEEN_HEIGHT
        b.tail = Vector(end) * QUEEN_HEIGHT
        if parent:
            b.parent = arm.edit_bones[parent]
        return b

    bone("QueenRoot", (0, 0, 0), (0, 0, 0.12)).use_deform = False
    points = [
        (0, -0.03, 0.027),
        (0, 0, 0.28),
        (0, -0.005, 0.41),
        (0, 0, 0.52),
        (0, 0.005, 0.64),
        (0, 0.008, 0.69),
        (0, 0.01, 0.99),
    ]
    body = ["SkirtBase", "Pelvis", "Spine", "Chest", "Neck", "Head"]
    for i, n in enumerate(body):
        bone(n, points[i], points[i + 1], body[i - 1] if i else "QueenRoot")
    for side, indices in BONE_POINTS.items():
        p = [ARMS[side][idx][:3] for idx in indices]
        names = [name + "_" + side for name in ["Clavicle", "UpperArm", "Forearm", "Hand"]]
        chain = [(0, 0, 0.625)] + p
        for i, n in enumerate(names):
            bone(n, chain[i], chain[i + 1], names[i - 1] if i else "Chest")
    bpy.ops.object.mode_set(mode="OBJECT")
    queen.parent = obj
    modifier = queen.modifiers.new("LewisArmature", "ARMATURE")
    modifier.object = obj
    names = [b.name for b in arm.bones if b.use_deform]
    groups = {n: queen.vertex_groups.new(name=n) for n in names}
    coords = np.empty(len(queen.data.vertices) * 3, dtype=np.float32)
    queen.data.vertices.foreach_get("co", coords)
    p = coords.reshape(-1, 3)
    x, y, z = p.T
    # Smooth weights within an anatomical region. The air slit keeps a cheek
    # vertex rigid even when the adjacent palm is assigned entirely to the hand.
    weights = {n: np.zeros(len(p)) for n in names}
    for i, n in enumerate(body):
        centers = [0.12, 0.31, 0.445, 0.55, 0.64, 0.705]
        weights[n] = np.interp(z, centers, np.eye(len(body))[i])
    ownership, edges = sleeve_ownership(queen.data, p)
    for side, indices in BONE_POINTS.items():
        path = np.asarray(ARMS[side])[:, :3]
        influence = ownership[side]
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        nearest = np.full(len(p), np.inf)
        along = np.zeros(len(p))
        for i, (a, b) in enumerate(zip(path, path[1:])):
            axis = b - a
            t = np.clip(np.sum((p - a) * axis, axis=1) / np.dot(axis, axis), 0, 1)
            d = np.sum((p - a - t[:, None] * axis) ** 2, axis=1)
            closer = d < nearest
            along[closer] = arc[i] + t[closer] * (arc[i + 1] - arc[i])
            nearest = np.minimum(nearest, d)
        for n in weights:
            weights[n] *= 1 - influence
        along = np.where((influence > 0) & (influence < 0.999), np.minimum(along, 0.071), along)
        pivots = arc[list(indices)]
        for name, centre, width in [
            ("Clavicle", pivots[0], 0.042),
            ("UpperArm", pivots[1], 0.043),
            ("Forearm", pivots[2], 0.025),
        ]:
            k = np.clip((along - centre + width) / (2 * width), 0, 1)
            k = k * k * (3 - 2 * k)
            if name == "Clavicle":
                previous = np.ones(len(p))
            weights[name + "_" + side] += influence * (previous - k)
            previous = k
        weights["Hand_" + side] += influence * previous
    matrix = np.column_stack([weights[n] for n in names])
    # Smooth sparse cutter triangles and the shoulder transition along edges.
    # Geometrically adjacent lips have no edge across their clearance.
    i, j = edges.T
    degree = np.bincount(i, minlength=len(p)) + np.bincount(j, minlength=len(p))
    for col in range(matrix.shape[1]):
        value = matrix[:, col]
        for _ in range(12):
            neighbors = np.bincount(i, weights=value[j], minlength=len(p)) + np.bincount(
                j, weights=value[i], minlength=len(p)
            )
            value = 0.48 * value + 0.52 * neighbors / degree
        matrix[:, col] = value
    # glTF supports four influences in the runtime path.
    chosen = np.argsort(-matrix, axis=1)[:, :4]
    selected = np.take_along_axis(matrix, chosen, axis=1)
    selected /= selected.sum(axis=1)[:, None]
    for v, (j, w) in enumerate(zip(chosen, selected)):
        for k, f in zip(j, w):
            if f > 1e-7:
                groups[names[k]].add([v], float(f), "REPLACE")
    arm.display_type = "STICK"
    return obj


def recover_surfaces(queen, throne, ivory, scan_tree, sample):
    # The scan cannot describe two different surfaces at a contact. On the
    # stationary side, unwrap the cheek from its unobstructed counterpart and
    # extend the mantle cross sections under the folded sleeves on release.
    queen.shape_key_add(name="Basis")
    free = queen.shape_key_add(name="ReleaseArms")
    angles = np.linspace(-math.pi, math.pi, 145)
    levels = np.linspace(0.365, 0.849, 122)
    radius = np.empty((len(levels), len(angles)))
    for i, z in enumerate(levels):
        for j, a in enumerate(angles):
            u = Vector((math.cos(a), math.sin(a), 0))
            hit = scan_tree.ray_cast(Vector((0, 0.003, z)) + 0.40 * u, -u)[0]
            radius[i, j] = (hit - Vector((0, 0.003, z))).dot(u) if hit else 0.08
    # Extend the textile across a cuff impression without copying its ridges.
    smooth = radius.copy()
    for _ in range(20):
        smooth[1:-1, 1:-1] = 0.44 * smooth[1:-1, 1:-1] + 0.14 * (
            smooth[1:-1, :-2] + smooth[1:-1, 2:] + smooth[:-2, 1:-1] + smooth[2:, 1:-1]
        )
    for obj in (queen, throne):
        mesh = obj.data
        repaired = set()
        exterior = set()
        for f in mesh.polygons:
            (repaired if mesh.materials[f.material_index] == ivory else exterior).update(f.vertices)
        colors = mesh.color_attributes.new(name="RecoveredIvory", type="BYTE_COLOR", domain="CORNER")
        rgba = np.ones((len(mesh.loops), 4), dtype=np.float32)
        recovered = {}
        for idx in repaired:
            v = mesh.vertices[idx]
            pt = v.co.copy()
            donor = pt.copy()
            if obj == queen and 0.371 < pt.z < 0.842:
                arm = sum(g.weight for g in v.groups if "_" in obj.vertex_groups[g.group].name)
                unit = Vector((pt.x, pt.y - 0.003, 0))
                rad = unit.length
                if rad > 0.001 and arm < 0.25 and pt.y < 0.084:
                    unit.normalize()
                    ang = math.atan2(unit.y, unit.x)
                    zi = round((pt.z - levels[0]) / (levels[-1] - levels[0]) * (len(levels) - 1))
                    ai = round((ang + math.pi) / (2 * math.pi) * (len(angles) - 1))
                    target = smooth[zi, ai]
                    cheek = (
                        np.clip((pt.z - 0.64) / 0.04, 0, 1) * np.clip((0.84 - pt.z) / 0.025, 0, 1)
                        if pt.x < 0
                        else 0
                    )
                    if cheek:
                        mirror = Vector((-unit.x, unit.y, 0))
                        origin = Vector((0, 0.003, pt.z))
                        hit = scan_tree.ray_cast(origin + 0.40 * mirror, -mirror)[0]
                        if hit:
                            target = (1 - cheek) * target + cheek * (hit - origin).dot(mirror)
                            donor = hit
                    # The perimeter is shared with the original external skin.
                    # Keep it welded as the patch takes its free shape.
                    if idx not in exterior:
                        free.data[idx].co += unit * max(0, target - rad) * 0.96 * (1 - arm)
                    if not cheek:
                        donor = Vector((0, 0.003, pt.z)) + unit * target
            # The archived albedo stores sRGB bytes; glTF vertex colours are
            # linear. Match the texture decoder used by the outward-facing skin.
            pixel = sample(donor).copy()
            rgb = pixel[:3]
            pixel[:3] = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
            recovered[idx] = pixel
        for f in mesh.polygons:
            if mesh.materials[f.material_index] == ivory:
                for loop in f.loop_indices:
                    rgba[loop] = recovered[mesh.loops[loop].vertex_index]
        colors.data.foreach_set("color", rgba.ravel())
    node = ivory.node_tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = "RecoveredIvory"
    bsdf = ivory.node_tree.nodes.get("Principled BSDF")
    ivory.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    # The slivers of the original surface between the touching fingers
    # belong to the cheek after release. Restore those as well as the cut.
    for v in queen.data.vertices:
        x, y, z = v.co
        if not (-0.105 < x < -0.019 and y < -0.015 and 0.635 < z < 0.841):
            continue
        limb = sum(g.weight for g in v.groups if "_" in queen.vertex_groups[g.group].name)
        if limb > 0.02:
            continue
        edge = min(
            (x + 0.105) / 0.013,
            (-0.019 - x) / 0.013,
            (-0.015 - y) / 0.015,
            (z - 0.635) / 0.033,
            (0.841 - z) / 0.027,
            1,
        )
        weight = max(0, edge) ** 2 * (3 - 2 * max(0, edge))
        radial = Vector((-x, y - 0.003, 0)).normalized()
        center = Vector((0, 0.003, z))
        hit = scan_tree.ray_cast(center + 0.4 * radial, -radial)[0]
        if hit:
            hit.x = -hit.x
            free.data[v.index].co = free.data[v.index].co.lerp(hit, weight)
    # The little finger follows the curved cheek when seated. As the palm
    # opens it can lie beside the other fingers without stretching the wrist.
    right_hand = queen.vertex_groups["Hand_R"].index
    for v in queen.data.vertices:
        x, y, z = v.co
        if z > 0.738 and x < -0.065 and any(g.group == right_hand and g.weight > 0.95 for g in v.groups):
            amount = np.clip((z - 0.740) / 0.048, 0, 1) * np.clip((y + 0.086) / 0.039, 0, 1)
            free.data[v.index].co.y -= 0.037 * amount
    return free


def finish_exposed_skin(queen, relief, donor, tree, interior):
    """Continue the opposite cheek and nearby cloth across the revealed surfaces."""
    from mathutils.geometry import barycentric_transform

    mesh = queen.data
    raw = donor.data
    raw.calc_loop_triangles()
    raw_uv = raw.uv_layers.active.data
    target_uv = mesh.uv_layers.active.data
    texture = mesh.materials[0].copy()
    texture.name = "Ivory ? restored cheek and mantle"
    mesh.materials.append(texture)
    slot = len(mesh.materials) - 1
    colours = mesh.color_attributes["RecoveredIvory"].data
    donors = {}
    for v in mesh.vertices:
        x, y, z = v.co
        if y > -0.012 or x < -0.133 or x > 0.145 or not 0.39 < z < 0.847:
            continue
        limb = sum(g.weight for g in v.groups if "_" in queen.vertex_groups[g.group].name)
        if limb > 0.035:
            continue
        face = z > 0.648 and -0.108 < x < -0.018
        cloth = 0.394 < z < 0.65 and x < 0.137
        if not (face or cloth):
            continue
        if face:
            sample_x, sample_z = -x, z
        else:
            # A strip of mantle beside the crossed arm supplies its weave.
            sample_x = 0.081 + 0.22 * x
            sample_z = z + 0.090 * math.exp(-(((z - 0.460) / 0.052) ** 2))
        hit, _, tri, _ = tree.ray_cast((sample_x, -0.45, sample_z), (0, 1, 0))
        if hit is None:
            continue
        t = raw.loop_triangles[tri]
        uv = barycentric_transform(
            hit,
            *[raw.vertices[i].co for i in t.vertices],
            *[Vector((*raw_uv[i].uv, 0)) for i in t.loops],
        )
        donors[v.index] = (uv.x, uv.y)
        if cloth:
            # Remove the carved negative of the folded forearm as the hand
            # leaves. Interpolate the garment's front from above and below.
            taper = min(
                1,
                (z - 0.394) / 0.030,
                (0.650 - z) / 0.030,
                (x + 0.133) / 0.025,
                (0.137 - x) / 0.025,
                (-y - 0.012) / 0.027,
            )
            taper = max(0, taper)
            taper = taper * taper * (3 - 2 * taper)
            lo = tree.ray_cast((x, -0.45, 0.391), (0, 1, 0))[0]
            hi = tree.ray_cast((max(x, 0.04), -0.45, 0.648), (0, 1, 0))[0]
            if lo and hi:
                t = (z - 0.391) / (0.648 - 0.391)
                front = (1 - t) * lo.y + t * hi.y
                q = relief.data[v.index].co
                q.y += (front - q.y) * taper
    for polygon in mesh.polygons:
        if not all(i in donors for i in polygon.vertices):
            continue
        # Only the reconstructed area and the strips caught between fingers.
        cx, cy, cz = polygon.center
        if mesh.materials[polygon.material_index] != interior:
            if not (-0.095 < cx < -0.024 and 0.657 < cz < 0.826):
                continue
        uvs = [donors[i] for i in polygon.vertices]
        if max(max(t[k] for t in uvs) - min(t[k] for t in uvs) for k in (0, 1)) > 0.08:
            continue  # retain the sampled corner colours at original UV islands
        polygon.material_index = slot
        for i, uv in zip(polygon.loop_indices, uvs):
            target_uv[i].uv = uv
            colours[i].color = (1, 1, 1, 1)


def arm_proof(rig, release):
    # A short range-of-motion study, authored independently of the combat
    # timeline. Both GLB and Blender open in the untouched seated bind pose.
    def aim(bone, direction):
        old = (bone.tail - bone.head).normalized()
        rotation = old.rotation_difference(Vector(direction).normalized()).to_matrix()
        matrix = (rotation @ bone.matrix.to_3x3()).to_4x4()
        matrix.translation = bone.head
        bone.matrix = matrix
        bpy.context.view_layer.update()

    for side, sign in [("R", -1), ("L", 1)]:
        chain = [rig.pose.bones[key + "_" + side] for key in ("UpperArm", "Forearm", "Hand")]
        for bone in chain:
            bone.rotation_mode = "QUATERNION"
            bone.keyframe_insert(data_path="rotation_quaternion", frame=0, group=side)
        if side == "R":
            # Peel the hand sideways from its contact before unfolding the elbow.
            upper = chain[0]
            turn = (Matrix.Rotation(math.radians(-38), 3, "Z") @ upper.matrix.to_3x3()).to_4x4()
            turn.translation = upper.head
            upper.matrix = turn
            bpy.context.view_layer.update()
            for bone in chain:
                bone.keyframe_insert(data_path="rotation_quaternion", frame=6, group=side)
        for bone, direction in zip(
            chain, [(sign * 0.59, -0.80, -0.04), (sign * 0.60, -0.76, 0.20), (sign * 0.58, -0.81, 0.045)]
        ):
            aim(bone, direction)
            bone.keyframe_insert(data_path="rotation_quaternion", frame=24, group=side)
    for frame, value in [(0, 0), (6, 0), (24, 1)]:
        release.value = value
        release.keyframe_insert(data_path="value", frame=frame)
    for target in (rig, release.id_data):
        action = target.animation_data.action
        action.name = "Arm_Range_Of_Motion" if target == rig else "Released_Carving"
        track = target.animation_data.nla_tracks.new()
        track.name = "Arm_Range_Of_Motion"
        track.strips.new(action.name, 0, action)
        target.animation_data.action = None
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = 24
    scene.render.fps = 30
    scene.frame_set(0)
    scene.timeline_markers.new("Seated", frame=0)
    scene.timeline_markers.new("Extended", frame=24)


def main():
    source, out = map(lambda s: Path(s).resolve(), sys.argv[sys.argv.index("--") + 1 :])
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    queen = load_normalized_queen(source)
    donor = queen.copy()
    donor.data = queen.data.copy()
    scan_tree, scan_sample = build_scan_sampler(donor)
    prepare_scan(queen)
    queen.name = "QueenUnified"
    throne = queen.copy()
    throne.data = queen.data.copy()
    throne.name = "ThroneUnified"
    bpy.context.collection.objects.link(throne)
    interior = bpy.data.materials.new("NgÃ  nÃ¢u Â· máº·t khuáº¥t phá»¥c dá»±ng")
    interior.diffuse_color = (0.275, 0.175, 0.09, 1)
    interior.use_nodes = True
    bsdf = interior.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = interior.diffuse_color
    bsdf.inputs["Roughness"].default_value = 0.91
    # Two nearby isosurfaces give closed backs and a sub-millimetre seam.
    for obj, operation, offset in [(throne, "INTERSECT", -0.0028), (queen, "DIFFERENCE", 0.00035)]:
        cutter = cutter_field(
            "Seat and back",
            lambda x, y, z: chair_field(x, y, z) - offset,
            (-0.30, -0.25, -0.09),
            (0.30, 0.25, 0.62),
        )
        cutter.data.materials.append(interior)
        apply_boolean(obj, operation, cutter)
        bpy.data.objects.remove(cutter, do_unlink=True)
    for side in ARMS:
        open_arm_seam(queen, side, interior)
    for obj in (queen, throne):
        for face in obj.data.polygons:
            # The manifold solver can return -1 for an unmaterialled operand.
            # Python indexes the last slot with -1; glTF falls back to slot 0.
            if face.material_index < 0:
                face.material_index = obj.data.materials.find(interior.name)
            if obj.data.materials[face.material_index] == interior:
                face.use_smooth = True
    discard_cut_islands(queen)
    discard_cut_islands(throne)
    rig = rig_seated(queen)
    release = recover_surfaces(queen, throne, interior, scan_tree, scan_sample)
    finish_exposed_skin(queen, release, donor, scan_tree, interior)
    donor_mesh = donor.data
    bpy.data.objects.remove(donor, do_unlink=True)
    bpy.data.meshes.remove(donor_mesh)
    for obj in (queen, throne):
        obj.data.transform(Matrix.Scale(QUEEN_HEIGHT, 4), shape_keys=True)
    arm_proof(rig, release)
    stats = {o.name: topology(o) for o in [queen, throne]}
    print("TOPOLOGY", stats, flush=True)
    if any(s["nonManifoldEdges"] or len(s["shells"]) != 1 or s["volume"] <= 0 for s in stats.values()):
        raise ValueError("Invalid closed seated sculpture")
    throne_root = bpy.data.objects.new("ThroneRoot", None)
    bpy.context.collection.objects.link(throne_root)
    throne.parent = throne_root
    for name, pos in [
        ("Grip_L", (-0.15, 0.09, 0.502)),
        ("Grip_R", (0.15, 0.09, 0.502)),
        ("ImpactSocket", (0.18, 0.10, 0.505)),
    ]:
        empty = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(empty)
        empty.parent = throne_root
        empty.location = Vector(pos) * QUEEN_HEIGHT
        empty.empty_display_size = 0.002
    bpy.ops.object.select_all(action="DESELECT")
    queen.select_set(True)
    bpy.context.view_layer.objects.active = queen
    blend = out / "lewis-seated.blend"
    glb = out / "lewis-seated.glb"
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                v = area.spaces.active
                v.region_3d.view_rotation = Vector((0.42, 1, -0.12)).to_track_quat("-Z", "Y")
                v.region_3d.view_location = (0, 0, 0.049)
                v.region_3d.view_distance = 0.16
                v.clip_start = 0.0003
                v.overlay.show_overlays = False
                v.shading.color_type = "TEXTURE"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb),
        export_format="GLB",
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_frame_range=True,
    )
    stats["sourceSha256"] = QUEEN_HASH
    stats["glbSha256"] = hashlib.sha256(glb.read_bytes()).hexdigest()
    stats["blendSha256"] = hashlib.sha256(blend.read_bytes()).hexdigest()
    (out / "seated-mesh.json").write_text(json.dumps(stats, indent=2) + "\n")


if __name__ == "__main__":
    main()
