"""Sculpt a closed Lewis queen and throne, bake the ivory albedos and rig the queen.

Run Blender with the original queen GLB and a local output directory after --.
The review scene, glTF pair and close-up renders are written to that directory.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

QUEEN_HASH = "1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826"
SQUARE_M = 0.06
QUEEN_HEIGHT = 1.64 * SQUARE_M  # 0.0984 m


def parse_args():
    args = sys.argv[sys.argv.index("--") + 1 :]
    queen_path = Path(args[0]).resolve()
    out_dir = Path(args[1]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    return queen_path, out_dir


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def load_normalized_queen(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != QUEEN_HASH:
        raise ValueError(f"Unexpected Queen GLB hash: {path}")
    scene = bpy.context.scene
    existing = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = set(scene.objects) - existing
    meshes = [o for o in imported if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        mat = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        obj.data.transform(mat)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    q = bpy.context.object
    q.name = "QueenScanSource"
    for obj in set(scene.objects) - existing - {q}:
        bpy.data.objects.remove(obj, do_unlink=True)

    # Align front to -Y (Blender Z-up) and normalize height to 1.0 m with base at z=0.
    q.data.transform(Matrix.Rotation(-math.pi / 2.0, 4, "Z"))
    pts = [v.co.copy() for v in q.data.vertices]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    mid = (lo + hi) * 0.5
    mid.z = lo.z
    q.data.transform(Matrix.Scale(1.0 / (hi.z - lo.z), 4) @ Matrix.Translation(-mid))
    return q


def build_scan_sampler(scan_obj):
    """Prepare fast BVH + NumPy pixel lookup into the original Lewis scan albedo."""
    mesh = scan_obj.data
    mesh.calc_loop_triangles()
    triangles = list(mesh.loop_triangles)
    verts = [v.co.copy() for v in mesh.vertices]
    tree = BVHTree.FromPolygons(verts, [t.vertices[:] for t in triangles], all_triangles=True)

    src_mat = mesh.materials[0]
    src_img = next(n.image for n in src_mat.node_tree.nodes if n.type == "TEX_IMAGE")
    w, h = src_img.size
    pixels = np.empty(w * h * 4, dtype=np.float32)
    src_img.pixels.foreach_get(pixels)
    pixels = pixels.reshape((h, w, 4))

    uv_data = mesh.uv_layers.active.data

    def sample_at(pos):
        hit, _, idx, _ = tree.find_nearest(pos)
        if idx is None:
            return np.array([0.48, 0.37, 0.25, 1.0], dtype=np.float32)
        tri = triangles[idx]
        src_pts = [verts[i] for i in tri.vertices]
        uv_pts = [Vector((uv_data[i].uv[0], uv_data[i].uv[1], 0.0)) for i in tri.loops]
        uv = barycentric_transform(hit, *src_pts, *uv_pts)
        px = int(max(0, min(w - 1, round((uv.x % 1.0) * (w - 1)))))
        py = int(max(0, min(h - 1, round((uv.y % 1.0) * (h - 1)))))
        return pixels[py, px]

    return tree, sample_at


def make_clean_left_head_mirror(scan_obj):
    """Build a symmetrical head surface by mirroring the unobstructed left cheek (+X)."""
    bm = bmesh.new()
    bm.from_mesh(scan_obj.data)
    # Keep upper body/head (+X clean side, plus nose/center band).
    to_del = [
        v
        for v in bm.verts
        if v.co.z < 0.56 or v.co.x < -0.008 or (v.co.y > 0.132 and v.co.z < 0.62)
    ]
    bmesh.ops.delete(bm, geom=to_del, context="VERTS")
    for v in bm.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new("CleanMirroredRightHead")
    bm.to_mesh(mesh)
    bm.free()
    mesh.calc_loop_triangles()
    tree = BVHTree.FromPolygons(
        [v.co.copy() for v in mesh.vertices],
        [t.vertices[:] for t in mesh.loop_triangles],
        all_triangles=True,
    )
    bpy.data.meshes.remove(mesh)
    return tree


def extract_repaired_head_and_veil(scan_obj, mirror_tree):
    """Extract head/crown/veil (z >= 0.58) and replace the glued cheek-hand with clean jaw/cheek."""
    bm = bmesh.new()
    bm.from_mesh(scan_obj.data)
    # Remove chair backrest & lower body below chest/shoulders.
    to_del = [
        v
        for v in bm.verts
        if v.co.z < 0.575
    ]
    bmesh.ops.delete(bm, geom=to_del, context="VERTS")

    # Replace the right cheek hand region (x < -0.006, y < 0.025, 0.58 < z < 0.815)
    # smoothly with the mirrored clean left cheek surface.
    for v in bm.verts:
        p = v.co
        if p.z < 0.815 and p.y < 0.028 and p.x < -0.006:
            wx = smoothstep(-0.006, -0.032, p.x)
            wz = 1.0 - smoothstep(0.790, 0.815, p.z)
            wy = 1.0 - smoothstep(-0.002, 0.028, p.y)
            w = wx * wz * wy
            if w > 0.0:
                hit, _, _, _ = mirror_tree.ray_cast(Vector((p.x, -.5, p.z)), Vector((0, 1, 0)))
                if hit is None:
                    hit, _, _, _ = mirror_tree.find_nearest(p)
                if hit is not None:
                    v.co = p.lerp(hit, w)

    # Feather the lower scan into the sculpted hood. The intact scan meets the
    # upper sleeve on a horizontal ledge; cloth now ends in a pointed liripipe.
    for v in bm.verts:
        p = v.co
        taper = 1 - smoothstep(.575,.666,p.z)
        angle = math.atan2(p.x, -p.y)
        # Round the rear termination into the back of the mantle. The chair
        # ends below z=.532, so the full upper scan belongs to the veil.
        rear = smoothstep(.008,.10,p.y)
        p.x *= 1-(.17+.12*rear)*taper
        p.y *= 1-(.20+.30*rear)*taper
        p.z -= taper*(.018+.035*(.5+.5*math.cos(2*angle)) + .065*rear)
    # Close bottom opening cleanly so voxel remesh merges solidly with torso/gown.
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0002)
    boundary = [e for e in bm.edges if e.is_boundary]
    if boundary:
        bmesh.ops.holes_fill(bm, edges=boundary, sides=0)

    mesh = bpy.data.meshes.new("QueenHeadRepaired")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("QueenHeadRepaired", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_bell_gown():
    """Sculpt a continuous flared bell-shaped medieval gown + pleated cloak (z=0.0..0.64)."""
    bm = bmesh.new()
    n_u = 256
    n_v = 150
    rows = []
    for j in range(n_v + 1):
        t = j / n_v
        z = 0.635 * t
        # Base flare -> gentle hip/knee drape -> waist -> chest/shoulders.
        # Matches movie standing silhouette (f16.jpg) & Lewis width.
        # Broad bell hem, narrowed waist and a mantle falling from the shoulders.
        rx = .145 + .068 * (1 - t)**1.48 + .021 * smoothstep(.72, .92, t)
        ry = .102 + .052 * (1 - t)**1.35 + .020 * smoothstep(.67, .93, t)
        row = []
        for i in range(n_u):
            a = 2 * math.pi * i / n_u
            ca, sa = math.cos(a), math.sin(a)
            front_angle = math.atan2(ca, -sa)
            opening = .37 + .63 * (1-t)**1.2
            edge = abs(front_angle) - opening
            mantle = smoothstep(-.065, .06, edge)
            phase = 10*a + .62*math.sin(3*a + 1.9*t) + .6*t
            valleys = (.5 + .5*math.cos(phase))**2.2
            drape = (.017 + .009*mantle) * (1-.57*t) * valleys
            drape += .007 * math.cos(5*a-.9*t)
            # Raised facing with two incised channels along the parted cloak.
            facing = .009 * math.exp(-(edge/.092)**2)
            facing -= .003 * math.exp(-((abs(edge)-.067)/.022)**2)
            hem_z = .024 + .004*math.cos(phase)
            welt = .005 * math.exp(-((z-hem_z)/.006)**2)
            hem_braid = .0028 * math.cos(46*a + 3*math.sin(phase)) * math.exp(-((z-.039)/.008)**2)
            depth = drape + mantle*.008 + facing + welt + hem_braid
            # A scalloped shoulder cape and a braided edge meet at a central brooch.
            cape_hem = .495 + .068*abs(math.sin(front_angle)) - .025*math.cos(2*front_angle)
            cape = smoothstep(cape_hem-.007, cape_hem+.006, z)
            depth += cape*(.013+.006*math.cos(16*a+.5*math.sin(3*a)))
            depth += .006*math.exp(-((z-cape_hem)/.006)**2)
            depth += .003*(1+math.sin(72*a))*math.exp(-((z-cape_hem-.012)/.006)**2)
            # Radiating stalks in the parted mantle, interlaced at the hem.
            depth -= .004*math.exp(-((abs(edge)-.108-.021*math.sin(65*z))/.021)**2)
            if sa < 0:
                bx, bz = rx*ca, z-.474
                radius = math.hypot(bx,bz)
                depth += .008*math.exp(-((radius-.023)/.004)**2)
                depth += .009*math.exp(-(radius/.007)**2)
                depth += .005*(.5+.5*math.cos(6*math.atan2(bz,bx)))*math.exp(-((radius-.014)/.007)**2)
            # Bring the collar inside the veil, with a convex shoulder slope.
            neck_taper = 1 - .47*smoothstep(.82,1,t)
            x = (rx + depth)*ca*neck_taper
            y = -.012*(1-t) + (ry + depth)*sa*neck_taper
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)

    for j in range(n_v):
        for i in range(n_u):
            nxt = (i + 1) % n_u
            bm.faces.new((rows[j][i], rows[j][nxt], rows[j + 1][nxt], rows[j + 1][i]))

    # Cap flat bottom base (z=0) and top neck/chest closure.
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    mesh = bpy.data.meshes.new("BellGown")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("BellGown", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_sculpted_arm(side_sign, name):
    """Build a continuous medieval sleeved arm + cuff + carved hand (no spheres, no cuts)."""
    bm = bmesh.new()
    # Centerline points from deep inside shoulder -> upper arm -> bent elbow -> forearm -> wrist -> hand tip.
    # Placed in a relaxed ready pose slightly forward so IK to throne grip is clean.
    spine = [
        # (x, y, z, rx, ry, cuff_flare)
        (side_sign * 0.105, 0.005, 0.565, 0.056, 0.056, 1.0),   # anchored inside torso
        (side_sign * 0.162, -0.004, 0.545, 0.052, 0.050, 1.0),  # shoulder drape
        (side_sign * 0.190, -0.015, 0.475, 0.044, 0.043, 1.0),  # mid upper arm
        (side_sign * 0.195, -0.030, 0.415, 0.041, 0.040, 1.0),  # elbow
        (side_sign * 0.186, -0.088, 0.382, 0.039, 0.038, 1.04), # mid forearm
        (side_sign * 0.175, -0.145, 0.365, 0.040, 0.036, 1.08), # ribbed medieval cuff
        (side_sign * 0.171, -0.160, 0.362, 0.029, 0.027, 0.90), # wrist neck
        (side_sign * 0.165, -0.185, 0.358, 0.032, 0.022, 0.95), # palm
        (side_sign * 0.158, -0.212, 0.354, 0.026, 0.016, 0.85), # fingers
        (side_sign * 0.154, -0.226, 0.352, 0.014, 0.010, 0.70), # fingertip cap
    ]
    n_seg = 48
    rings = []
    for idx, (px, py, pz, rx, ry, flare) in enumerate(spine):
        pos = Vector((px, py, pz))
        if idx == 0:
            tangent = (Vector(spine[1][:3]) - pos).normalized()
        elif idx == len(spine) - 1:
            tangent = (pos - Vector(spine[-2][:3])).normalized()
        else:
            tangent = (Vector(spine[idx + 1][:3]) - Vector(spine[idx - 1][:3])).normalized()
        across = (Vector((1,0,0)) - tangent*tangent.x).normalized()
        rot = Matrix((across, tangent.cross(across), tangent)).transposed()
        ring = []
        for i in range(n_seg):
            a = 2.0 * math.pi * i / n_seg
            # Subtle thumb ridge on inner/upper side of hand (idx 7..8).
            thumb = 1.0
            if idx in (7, 8):
                # inner side points toward -side_sign in X and +Z
                local_dir = Vector((math.cos(a), math.sin(a), 0.0))
                if local_dir.y > 0.3:
                    thumb = 1.25
            local = Vector((rx * flare * math.cos(a) * thumb, ry * flare * math.sin(a), 0.0))
            if idx <= 5:
                # Longitudinal sleeve pleats terminate in a narrow woven cuff.
                local *= 1 + (.065 if idx < 5 else .09)*math.cos(9*a + .35*idx)
            elif idx >= 7:
                # Three incisions divide the four curled finger pads across the hand.
                u = math.cos(a)
                grooves = sum(math.exp(-((u-c)/.09)**2) for c in (-.51, 0, .51))
                local.y *= 1 - .28*grooves
            world = pos + (rot @ local)
            ring.append(bm.verts.new(world))
        rings.append(ring)

    for j in range(len(rings) - 1):
        for i in range(n_seg):
            nxt = (i + 1) % n_seg
            bm.faces.new((rings[j][i], rings[j][nxt], rings[j + 1][nxt], rings[j + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_unified_queen(scan_obj, mirror_tree):
    """Join repaired head + bell gown + sculpted arms into 1 watertight manifold mesh."""
    head = extract_repaired_head_and_veil(scan_obj, mirror_tree)
    gown = build_bell_gown()
    arm_l = build_sculpted_arm(+1.0, "SculptedArm_L")
    arm_r = build_sculpted_arm(-1.0, "SculptedArm_R")

    # Build clean BVH surfaces of BellGown and Arm_L/Arm_R BEFORE joining so skinning knows exact Arm vs Skirt!
    def to_bvh(obj):
        m = obj.data
        m.calc_loop_triangles()
        return BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [t.vertices[:] for t in m.loop_triangles], all_triangles=True)

    bvh_gown = to_bvh(gown)
    bvh_arm_l = to_bvh(arm_l)
    bvh_arm_r = to_bvh(arm_r)

    # Join all 4 overlapping manifold components and Voxel Remesh into 1 continuous stone sculpture.
    bpy.ops.object.select_all(action="DESELECT")
    for obj in (head, gown, arm_l, arm_r):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    queen = bpy.context.object
    queen.name = "QueenUnified"

    # Union the overlapping garment and head surfaces before restoring scan detail.
    queen.data.remesh_voxel_size = 0.0026
    queen.data.use_remesh_preserve_volume = True
    bpy.ops.object.voxel_remesh()

    # Smooth shoulder/armpit/veil transition cleanly, keeping crown & face crisp!
    seam_group = queen.vertex_groups.new(name="SeamSmoothMask")
    for v in queen.data.vertices:
        w = smoothstep(0.52, 0.57, v.co.z) * (1.0 - smoothstep(0.63, 0.68, v.co.z))
        if w > 0.0:
            seam_group.add([v.index], w, "REPLACE")
    mod_smooth = queen.modifiers.new("BlendSeams", "SMOOTH")
    mod_smooth.factor = 0.40
    mod_smooth.iterations = 5
    mod_smooth.vertex_group = "SeamSmoothMask"
    bpy.ops.object.modifier_apply(modifier=mod_smooth.name)
    queen.vertex_groups.clear()

    # Restore razor-sharp crown & face details from the repaired head scan.
    head_ref = extract_repaired_head_and_veil(scan_obj, mirror_tree)
    head_group = queen.vertex_groups.new(name="HeadShrinkMask")
    for v in queen.data.vertices:
        # Only shrinkwrap above the shoulder mantle so gown/arms stay smooth.
        w = smoothstep(0.64, 0.72, v.co.z)
        if w > 0.0:
            head_group.add([v.index], w, "REPLACE")
    mod_sw = queen.modifiers.new("RestoreFaceCrown", "SHRINKWRAP")
    mod_sw.target = head_ref
    mod_sw.wrap_method = "NEAREST_SURFACEPOINT"
    mod_sw.vertex_group = "HeadShrinkMask"
    bpy.ops.object.modifier_apply(modifier=mod_sw.name)
    bpy.data.objects.remove(head_ref, do_unlink=True)
    queen.vertex_groups.clear()

    # Flatten bottom base cleanly at z >= 0.0
    for v in queen.data.vertices:
        if v.co.z < 0.001:
            v.co.z = 0.0

    # Reduce the surface after projecting the fine details.
    poly_count = len(queen.data.polygons)
    if poly_count > 65000:
        mod_dec = queen.modifiers.new("TargetBudget", "DECIMATE")
        mod_dec.ratio = 65000.0 / poly_count
        bpy.ops.object.modifier_apply(modifier=mod_dec.name)

    # A voxel inside a pore can survive remeshing as an isolated shell.
    # Keep only the external sculpture and verify that its entire surface is closed.
    bm = bmesh.new()
    bm.from_mesh(queen.data)
    remaining = set(bm.verts)
    islands = []
    while remaining:
        queue = [remaining.pop()]
        island = []
        while queue:
            vert = queue.pop()
            island.append(vert)
            for edge in vert.link_edges:
                other = edge.other_vert(vert)
                if other in remaining:
                    remaining.remove(other)
                    queue.append(other)
        islands.append(island)
    for island in sorted(islands,key=len,reverse=True)[1:]:
        bmesh.ops.delete(bm,geom=island,context="VERTS")
    if any(not edge.is_manifold for edge in bm.edges):
        raise ValueError("Open queen surface")
    bm.to_mesh(queen.data)
    bm.free()
    for f in queen.data.polygons:
        f.use_smooth = True
    queen.data.name = "QueenUnifiedMesh"

    return queen, bvh_gown, bvh_arm_l, bvh_arm_r


def build_solid_throne(scan_obj):
    """Build 1 solid watertight carved Lewis throne (backrest scrolls + rosette sides + closed seat)."""
    # 1. Extract outer backrest & side rosette reliefs from real scan.
    bm_scan = bmesh.new()
    bm_scan.from_mesh(scan_obj.data)
    to_del = []
    for v in bm_scan.verts:
        p = v.co
        in_back = (p.y > 0.084 and p.z < 0.532)
        in_side = (abs(p.x) > 0.178 and p.z < 0.262)
        if not (in_back or in_side):
            to_del.append(v)
    bmesh.ops.delete(bm_scan, geom=to_del, context="VERTS")
    scan_relief_mesh = bpy.data.meshes.new("ThroneReliefRef")
    bm_scan.to_mesh(scan_relief_mesh)
    bm_scan.free()
    relief_obj = bpy.data.objects.new("ThroneReliefRef", scan_relief_mesh)
    bpy.context.scene.collection.objects.link(relief_obj)

    # 2. Construct solid closed throne blocks overlapping the reliefs cleanly.
    parts = []
    def add_box(name, center, size):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
        o = bpy.context.object
        o.name = name
        o.scale = size
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        parts.append(o)
        return o

    # Solid seat & base block (z = 0.0 .. 0.250)
    add_box("CoreSeat", (0.0, 0.008, 0.125), (0.415, 0.305, 0.250))
    # Solid backrest slab (z = 0.230 .. 0.525, y = 0.088 .. 0.155)
    add_box("CoreBack", (0.0, 0.122, 0.378), (0.402, 0.068, 0.295))
    # Side moulded seat rails / armrests (z = 0.0 .. 0.268)
    add_box("CoreSideL", (0.194, 0.008, 0.134), (0.044, 0.305, 0.268))
    add_box("CoreSideR", (-0.194, 0.008, 0.134), (0.044, 0.305, 0.268))

    # First union only the closed solids. Register the outer scan relief by
    # directional sampling; torn scan boundaries never enter the finished mesh.
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    throne = bpy.context.object
    throne.name = "ThroneUnified"
    throne.data.remesh_voxel_size = .0026
    bpy.ops.object.voxel_remesh()
    relief_tree = BVHTree.FromObject(relief_obj,bpy.context.evaluated_depsgraph_get())
    for vert in throne.data.vertices:
        p = vert.co
        back_mask = smoothstep(.003,.015,min(.198-abs(p.x),p.z,.521-p.z))
        if p.y>.15 and back_mask:
            hit, _, _, _ = relief_tree.ray_cast((p.x,.4,p.z),(0,-1,0))
            if hit:
                p.y += back_mask*max(-.021,min(.021,hit.y-p.y))
        sign = 1 if p.x>0 else -1
        side_mask = smoothstep(.003,.015,min(.145-abs(p.y-.008),p.z,.264-p.z))
        if abs(p.x)>.212 and side_mask:
            hit, _, _, _ = relief_tree.ray_cast((sign*.4,p.y,p.z),(-sign,0,0))
            if hit:
                p.x += side_mask*max(-.022,min(.022,hit.x-p.x))
    bpy.data.objects.remove(relief_obj, do_unlink=True)

    # Incise a pair of inward-curling stems into the newly exposed inner back,
    # and a running interlace on the apron. The original outer panels keep their scan relief.
    coords = np.array([v.co[:] for v in throne.data.vertices])
    x, y, z = coords.T
    def groove(distance, width=.004):
        return np.exp(-np.square(distance/width))
    inner = (abs(y-.088) < .007) & (z>.268) & (z<.516)
    u, v = abs(x[inner]), z[inner]
    distance = np.full(len(u), 1.)
    for angle in np.linspace(-math.pi*.5, math.pi*2.35, 235):
        radius = .078 - .0068*(angle+math.pi*.5)
        distance = np.minimum(distance, np.hypot(u-(.093+radius*math.cos(angle)),
                                                  v-(.391+radius*math.sin(angle))))
    frame = np.minimum(.183-u, np.minimum(v-.276, .507-v))
    coords[inner,1] += .006*groove(distance) - .0035*groove(distance-.009)
    coords[inner,1] += .005*groove(frame) - .003*groove(frame-.009)
    apron = (abs(y+.1445)<.006) & (z>.008) & (z<.24)
    u, v = x[apron], z[apron]
    border = np.minimum(.192-abs(u), np.minimum(v-.019, .229-v))
    wave = .068*np.cos(u*36)
    braid = np.minimum(abs(v-.124-wave), abs(v-.124+wave))
    coords[apron,1] += .006*groove(braid,.005) + .006*groove(border)
    coords[apron,1] -= .003*groove(border-.009)
    throne.data.vertices.foreach_set("co", coords.astype(np.float32).ravel())
    throne.data.update()

    # Light smooth on inner seat/edges & flatten bottom.
    mod_sm = throne.modifiers.new("SoftEdge", "SMOOTH")
    mod_sm.factor = 0.22
    mod_sm.iterations = 2
    bpy.ops.object.modifier_apply(modifier=mod_sm.name)

    for v in throne.data.vertices:
        if v.co.z < 0.001:
            v.co.z = 0.0

    poly_count = len(throne.data.polygons)
    if poly_count > 48000:
        mod_dec = throne.modifiers.new("TargetBudget", "DECIMATE")
        mod_dec.ratio = 48000.0 / poly_count
        bpy.ops.object.modifier_apply(modifier=mod_dec.name)

    # Clean degenerate faces/edges so glTF export reports zero warnings.
    bm_clean = bmesh.new()
    bm_clean.from_mesh(throne.data)
    bmesh.ops.dissolve_degenerate(bm_clean, dist=1e-5, edges=list(bm_clean.edges))
    bmesh.ops.recalc_face_normals(bm_clean, faces=list(bm_clean.faces))
    bm_clean.to_mesh(throne.data)
    bm_clean.free()
    throne.data.name = "ThroneUnifiedMesh"

    for f in throne.data.polygons:
        f.use_smooth = True

    return throne


def unwrap_and_bake_texture(target_obj, scan_obj, scan_tree, scan_sample, out_path, tex_size=1024, is_queen=True):
    """Smart-UV-unwrap target_obj and bake seamless Lewis ivory albedo + subtle cavity."""
    bpy.ops.object.select_all(action="DESELECT")
    target_obj.select_set(True)
    bpy.context.view_layer.objects.active = target_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")

    mesh = target_obj.data
    mesh.calc_loop_triangles()
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices

    buf = np.zeros((tex_size, tex_size, 4), dtype=np.float32)
    occupied = np.zeros((tex_size, tex_size), dtype=bool)

    # Reference clean ivory stone sample from scan's well-lit robe/side ivory.
    clean_ivory = scan_sample(Vector((.10,.15,.34))).copy()
    robe_samples = [
        scan_sample(Vector((x, -0.105, z)))
        for x in (-0.115, -0.095, 0.095, 0.115)
        for z in (0.18, 0.30, 0.44)
    ]
    base_robe_col = np.mean(robe_samples, axis=0)

    # Rasterize UV triangles directly in NumPy.
    for tri in mesh.loop_triangles:
        uv0 = uv_layer[tri.loops[0]].uv
        uv1 = uv_layer[tri.loops[1]].uv
        uv2 = uv_layer[tri.loops[2]].uv
        p0 = verts[tri.vertices[0]].co
        p1 = verts[tri.vertices[1]].co
        p2 = verts[tri.vertices[2]].co

        x0, y0 = uv0.x * (tex_size - 1), uv0.y * (tex_size - 1)
        x1, y1 = uv1.x * (tex_size - 1), uv1.y * (tex_size - 1)
        x2, y2 = uv2.x * (tex_size - 1), uv2.y * (tex_size - 1)

        min_x = max(0, int(math.floor(min(x0, x1, x2))))
        max_x = min(tex_size - 1, int(math.ceil(max(x0, x1, x2))))
        min_y = max(0, int(math.floor(min(y0, y1, y2))))
        max_y = min(tex_size - 1, int(math.ceil(max(y0, y1, y2))))
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-8:
            continue

        xs = np.arange(min_x, max_x + 1, dtype=np.float32) + 0.5
        ys = np.arange(min_y, max_y + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / denom
        w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / denom
        w2 = 1.0 - w0 - w1
        mask = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not np.any(mask):
            continue

        iy, ix = np.where(mask)
        py_idx = min_y + iy
        px_idx = min_x + ix
        bw0 = np.clip(w0[iy, ix], 0.0, 1.0)
        bw1 = np.clip(w1[iy, ix], 0.0, 1.0)
        bw2 = np.clip(w2[iy, ix], 0.0, 1.0)
        bsum = bw0 + bw1 + bw2 + 1e-8
        bw0, bw1, bw2 = bw0 / bsum, bw1 / bsum, bw2 / bsum

        for k in range(len(px_idx)):
            pos = p0 * float(bw0[k]) + p1 * float(bw1[k]) + p2 * float(bw2[k])
            if is_queen:
                # For repaired right cheek, sample mirrored left cheek for clean ivory skin/veil!
                if 0.68 < pos.z < 0.815 and pos.y < 0.028 and pos.x < -0.006:
                    wx = smoothstep(-0.006, -0.032, pos.x)
                    wz = 1.0 - smoothstep(0.790, 0.815, pos.z)
                    wy = 1.0 - smoothstep(-0.002, 0.028, pos.y)
                    blend = wx * wz * wy
                    col_orig = scan_sample(pos)
                    col_mir = scan_sample(Vector((-pos.x, pos.y, pos.z)))
                    col = col_orig * (1.0 - blend) + col_mir * blend
                elif pos.z < 0.655:
                    # Continuous symmetrical ivory robe sampling with smooth blend into chest/shoulders (0.52..0.60).
                    ang = math.atan2(pos.y, pos.x)
                    grain = math.sin(128*pos.z + 3*math.sin(ang*12 + 17*pos.z))
                    band = math.exp(-((pos.z-.031)/.006)**2)
                    patina = .95 + .036*grain + .024*math.cos(10*ang+.6*pos.z) - .16*band
                    col_skirt = base_robe_col * patina
                    col_skirt[3] = 1.0
                    chest_blend = smoothstep(0.605, 0.655, pos.z)
                    if chest_blend > 0.0:
                        col = col_skirt * (1.0 - chest_blend) + scan_sample(pos) * chest_blend
                    else:
                        col = col_skirt
                else:
                    col = scan_sample(pos)
            else:
                # Throne: outer back/sides get authentic scan carvings; inner seat/top get natural mottled ivory.
                outer_back = smoothstep(0.095, 0.125, pos.y) * (1.0 - smoothstep(0.495, 0.520, pos.z))
                outer_side = smoothstep(0.19, 0.212, abs(pos.x)) * (1.0 - smoothstep(0.240, 0.260, pos.z))
                w_outer = max(outer_back, outer_side)
                if w_outer > 0.05:
                    col_scan = scan_sample(pos)
                    col = clean_ivory * (1.0 - .84*w_outer) + col_scan * (.84*w_outer)
                else:
                    # Subtle organic ivory stone mottling + soft seat-crease AO
                    mottle = (
                        1.0
                        + 0.035 * math.sin(pos.x * 38.0 + pos.z * 29.0) * math.cos(pos.y * 44.0)
                        + 0.020 * math.sin(pos.z * 72.0 - pos.x * 55.0)
                    )
                    crease = 1.0 - 0.08 * math.exp(-((pos.z - 0.25) / 0.03) ** 2) * smoothstep(0.04, 0.10, pos.y)
                    grain = scan_sample(Vector((.11*math.sin(6*pos.x+1.7*pos.z),.16,.26+.12*math.sin(5*pos.z+2.2*pos.y))))
                    col = (.77*clean_ivory + .23*grain) * mottle * crease
                    col[3] = 1.0

            buf[py_idx[k], px_idx[k]] = col
            occupied[py_idx[k], px_idx[k]] = True

    # 4-pass UV island edge dilation to prevent dark seam bleeding on mipmaps.
    for _ in range(4):
        pad = np.zeros_like(buf)
        cnt = np.zeros((tex_size, tex_size), dtype=np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sy = slice(max(0, dy), tex_size + min(0, dy))
            ty = slice(max(0, -dy), tex_size + min(0, -dy))
            sx = slice(max(0, dx), tex_size + min(0, dx))
            tx = slice(max(0, -dx), tex_size + min(0, -dx))
            m = occupied[sy, sx] & (~occupied[ty, tx])
            pad[ty, tx][m] += buf[sy, sx][m]
            cnt[ty, tx][m] += 1.0
        fill = cnt > 0
        buf[fill] = pad[fill] / cnt[fill, None]
        occupied[fill] = True

    # Fill any completely untouched pixel with warm ivory base.
    buf[~occupied] = clean_ivory

    img = bpy.data.images.new(target_obj.name + "_Albedo", width=tex_size, height=tex_size, alpha=False)
    img.pixels.foreach_set(buf.ravel())
    img.filepath_raw = str(out_path)
    img.file_format = "PNG"
    img.save()

    mat = bpy.data.materials.new(target_obj.name + "_Mat")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.0
    target_obj.data.materials.clear()
    target_obj.data.materials.append(mat)
    return img


def _seg_dist_and_t(p, a, b):
    ab = b - a
    len_sq = ab.length_squared
    if len_sq < 1e-12:
        return (p - a).length, 0.0
    t = max(0.0, min(1.0, (p - a).dot(ab) / len_sq))
    proj = a + ab * t
    return (p - proj).length, t


def rig_and_skin_queen(queen_obj, throne_obj, bvh_gown, bvh_arm_l, bvh_arm_r):
    """Build the armature and anatomical masks for the Bone Heat pass."""
    # Scale both meshes from normalized 1.0m to runtime chess height (1.64 * 0.06 = 0.0984m).
    for obj in (queen_obj, throne_obj):
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.data.transform(Matrix.Scale(QUEEN_HEIGHT, 4))

    S = QUEEN_HEIGHT
    arm = bpy.data.armatures.new("QueenRigArmature")
    arm.display_type = "STICK"
    rig = bpy.data.objects.new("QueenRig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(name, head, tail, parent=None, deform=True):
        b = arm.edit_bones.new(name)
        b.head = Vector(head) * S
        b.tail = Vector(tail) * S
        b.roll = 0.0
        b.use_deform = deform
        if parent:
            b.parent = arm.edit_bones[parent]
        return b

    add_bone("QueenRoot", (0.0, 0.0, 0.0), (0.0, 0.0, 0.12), deform=False)
    add_bone("Pelvis", (0.0, 0.0, 0.24), (0.0, 0.0, 0.36), "QueenRoot")
    add_bone("SkirtBase", (0.0, 0.0, 0.02), (0.0, 0.0, 0.22), "Pelvis")
    add_bone("Spine", (0.0, 0.0, 0.36), (0.0, 0.0, 0.50), "Pelvis")
    add_bone("Chest", (0.0, 0.0, 0.50), (0.0, 0.0, 0.64), "Spine")
    add_bone("Neck", (0.0, 0.0, 0.64), (0.0, 0.0, 0.71), "Chest")
    add_bone("Head", (0.0, 0.0, 0.71), (0.0, 0.0, 0.99), "Neck")

    arm_pts = {}
    for side, sgn in (("L", +1.0), ("R", -1.0)):
        p_clav = Vector((sgn * 0.04, 0.0, 0.57))
        p_sh = Vector((sgn * 0.16, -0.004, 0.545))
        p_el = Vector((sgn * 0.195, -0.030, 0.415))
        p_wr = Vector((sgn * 0.173, -0.152, 0.363))
        p_tip = Vector((sgn * 0.156, -0.222, 0.353))
        arm_pts[side] = (p_clav, p_sh, p_el, p_wr, p_tip)
        add_bone(f"Clavicle_{side}", p_clav, p_sh, "Chest")
        add_bone(f"UpperArm_{side}", p_sh, p_el, f"Clavicle_{side}")
        add_bone(f"Forearm_{side}", p_el, p_wr, f"UpperArm_{side}")
        add_bone(f"Hand_{side}", p_wr, p_tip, f"Forearm_{side}")

    bpy.ops.object.mode_set(mode="OBJECT")

    # Parent cleanly with empty vertex groups and populate guaranteed-normalized smooth weights.
    queen_obj.parent = rig
    queen_obj.matrix_parent_inverse = Matrix.Identity(4)
    mod_arm = queen_obj.modifiers.new("QueenArmature", "ARMATURE")
    mod_arm.object = rig

    vgroups = {b.name: queen_obj.vertex_groups.new(name=b.name) for b in arm.bones if b.use_deform}

    for v in queen_obj.data.vertices:
        p = v.co / S
        z = p.z
        w = {}

        if z >= 0.725:
            w["Head"] = 1.0
        else:
            # 1. Vertical body spine chain (bell robe + torso + neck + head)
            w_skirt = 1.0 - smoothstep(0.06, 0.28, z)
            w_pelvis = smoothstep(0.06, 0.28, z) * (1.0 - smoothstep(0.32, 0.44, z))
            w_spine = smoothstep(0.32, 0.44, z) * (1.0 - smoothstep(0.47, 0.57, z))
            w_chest = smoothstep(0.47, 0.57, z) * (1.0 - smoothstep(0.61, 0.67, z))
            w_neck = smoothstep(0.61, 0.67, z) * (1.0 - smoothstep(0.68, 0.725, z))
            w_head = smoothstep(0.68, 0.725, z)

            body_w = {
                "SkirtBase": w_skirt,
                "Pelvis": w_pelvis,
                "Spine": w_spine,
                "Chest": w_chest,
                "Neck": w_neck,
                "Head": w_head,
            }

            # 2. Exact BVH-based arm vs skirt membership (zero skirt pinching when arms swing backward).
            w_arm_total = 0.0
            arm_w = {}
            if 0.28 < z < 0.62:
                side = "L" if p.x >= 0.0 else "R"
                bvh_arm = bvh_arm_l if side == "L" else bvh_arm_r
                _, _, _, d_gown = bvh_gown.find_nearest(p)
                _, _, _, d_arm = bvh_arm.find_nearest(p)
                dg = 0.0 if d_gown is None else d_gown
                da = 1.0 if d_arm is None else d_arm
                # Vertex belongs to arm when it sits outside the bell gown surface (dg > da)
                # and is close to the sculpted arm mesh, ramping smoothly at the shoulder seam.
                w_arm_total = smoothstep(-0.004, 0.008, dg - da) * (
                    1.0 - smoothstep(0.012, 0.028, da)
                )

                if w_arm_total > 0.001:
                    _, p_sh, p_el, p_wr, p_tip = arm_pts[side]
                    d_up, t_up = _seg_dist_and_t(p, p_sh, p_el)
                    d_lo, t_lo = _seg_dist_and_t(p, p_el, p_wr)
                    d_hd, t_hd = _seg_dist_and_t(p, p_wr, p_tip)
                    if d_up <= d_lo and d_up <= d_hd:
                        clav_b = 1.0 - smoothstep(0.0, 0.30, t_up)
                        lo_b = smoothstep(0.75, 1.0, t_up) * 0.45
                        arm_w[f"Clavicle_{side}"] = clav_b
                        arm_w[f"UpperArm_{side}"] = max(0.0, 1.0 - clav_b - lo_b)
                        arm_w[f"Forearm_{side}"] = lo_b
                    elif d_lo <= d_hd:
                        up_b = (1.0 - smoothstep(0.0, 0.25, t_lo)) * 0.45
                        hd_b = smoothstep(0.78, 1.0, t_lo) * 0.40
                        arm_w[f"UpperArm_{side}"] = up_b
                        arm_w[f"Forearm_{side}"] = max(0.0, 1.0 - up_b - hd_b)
                        arm_w[f"Hand_{side}"] = hd_b
                    else:
                        lo_b = (1.0 - smoothstep(0.0, 0.30, t_hd)) * 0.35
                        arm_w[f"Forearm_{side}"] = lo_b
                        arm_w[f"Hand_{side}"] = max(0.0, 1.0 - lo_b)
                    s_tot = sum(arm_w.values()) + 1e-8
                    arm_w = {k: val / s_tot for k, val in arm_w.items()}

            for k, val in body_w.items():
                if val * (1.0 - w_arm_total) > 1e-4:
                    w[k] = val * (1.0 - w_arm_total)
            for k, val in arm_w.items():
                if val * w_arm_total > 1e-4:
                    w[k] = w.get(k, 0.0) + val * w_arm_total

        total = sum(w.values())
        if total < 1e-6:
            vgroups["Pelvis"].add([v.index], 1.0, "REPLACE")
        else:
            for k, val in w.items():
                if val / total > 1e-4:
                    vgroups[k].add([v.index], val / total, "REPLACE")

    # Parent ThroneRoot cleanly at origin with Grip & Impact empties.
    throne_root = bpy.data.objects.new("ThroneRoot", None)
    throne_root.empty_display_size = 0.004
    bpy.context.scene.collection.objects.link(throne_root)
    throne_obj.parent = throne_root
    throne_obj.matrix_parent_inverse = Matrix.Identity(4)

    def add_socket(name, pos):
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = 0.004
        bpy.context.scene.collection.objects.link(e)
        e.parent = throne_root
        e.location = Vector(pos) * S
        return e

    add_socket("Grip_L", (+0.145, 0.122, 0.525))
    add_socket("Grip_R", (-0.145, 0.122, 0.525))
    add_socket("ImpactSocket", (-0.205, 0.050, 0.360))

    return rig, throne_root


def paint_joint_transitions(queen, rig):
    """Bone Heat on a closed low-density cage, masked to the articulated seams."""
    from mathutils.kdtree import KDTree
    cage = bpy.data.objects.new("WeightPaintCage", queen.data.copy())
    bpy.context.collection.objects.link(cage)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = cage
    cage.select_set(True)
    decimate = cage.modifiers.new("HeatCage", "DECIMATE")
    decimate.ratio = min(1, 6000 / len(cage.data.vertices))
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    lookup = KDTree(len(cage.data.vertices))
    for vertex in cage.data.vertices:
        lookup.insert(vertex.co,vertex.index)
    lookup.balance()
    painted = 0
    for vertex in queen.data.vertices:
        z = vertex.co.z / QUEEN_HEIGHT
        mask = smoothstep(.04,.25,z) * (1-smoothstep(.62,.71,z))
        if not mask:
            continue
        _, index, _ = lookup.find(vertex.co)
        sample = cage.data.vertices[index]
        # Exclude heat diffusion across air between the sleeve and skirt.
        weights = {queen.vertex_groups[g.group].name:g.weight for g in vertex.groups}
        heat = {cage.vertex_groups[g.group].name:g.weight for g in sample.groups}
        local = {key:heat.get(key,0) for key in weights}
        total = sum(local.values())
        if total < .001:
            continue
        blend = .34 * mask
        for key, old in weights.items():
            queen.vertex_groups[key].add([vertex.index], old*(1-blend)+blend*local[key]/total, "REPLACE")
        painted += 1
    cage_mesh = cage.data
    bpy.data.objects.remove(cage, do_unlink=True)
    bpy.data.meshes.remove(cage_mesh)
    if painted == 0:
        raise ValueError("Bone Heat produced no joint weights")
    queen["heatPaintedVertices"] = painted
    print("Bone Heat and joint masks:", painted)


def carve_side_scrolls(throne):
    """Cut two small spiral terminals into each side rail around the scan rosette."""
    coords = np.array([vert.co[:] for vert in throne.data.vertices]) / QUEEN_HEIGHT
    x, y, z = coords.T
    mask = (abs(x)>.192) & (abs(y)<.14) & (z>.035) & (z<.239)
    u, v = abs(y[mask]), z[mask]
    distance = np.full(len(u), 1.)
    for angle in np.linspace(-math.pi*.5, 2.35*math.pi, 190):
        radius = .034-.0029*(angle+math.pi*.5)
        distance = np.minimum(distance,np.hypot(u-(.10+radius*math.cos(angle)),
                                                v-(.183+radius*math.sin(angle))))
    cut = .0055*np.exp(-(distance/.0038)**2)
    raised_lip = .0018*np.exp(-((distance-.006)/.003)**2)
    coords[mask,0] -= np.sign(x[mask])*(cut-raised_lip)
    throne.data.vertices.foreach_set("co",(coords*QUEEN_HEIGHT).astype(np.float32).ravel())
    throne.data.update()


def remove_surface_crossings(obj):
    """Relax only locally folded triangles after projection and decimation."""
    mesh = obj.data
    adjacent = [set() for v in mesh.vertices]
    for edge in mesh.edges:
        a,b = edge.vertices
        adjacent[a].add(b)
        adjacent[b].add(a)
    for iteration in range(32):
        mesh.calc_loop_triangles()
        triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
        points = [v.co.copy() for v in mesh.vertices]
        tree = BVHTree.FromPolygons(points, triangles, all_triangles=True)
        crossings = [(a,b) for a,b in tree.overlap(tree)
                     if a < b and set(triangles[a]).isdisjoint(triangles[b])]
        if not crossings:
            print(obj.name, "self-intersection repair passes:", iteration)
            return
        vertices = {v for pair in crossings for tri in pair for v in triangles[tri]}
        neighbors = vertices.union(*(adjacent[v] for v in vertices))
        for i in neighbors:
            average = sum((points[j] for j in adjacent[i]), Vector()) / len(adjacent[i])
            mesh.vertices[i].co = points[i].lerp(average,.68 if i in vertices else .28)
        mesh.update()
    raise ValueError(obj.name + " retains self-intersections")


def prepare_master(queen, throne):
    for obj in (queen, throne):
        remove_surface_crossings(obj)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_location = (0, 0, .048)
                space.region_3d.view_rotation = Vector((.3, 1, -.28)).to_track_quat("-Z","Y")
                space.region_3d.view_distance = .21
                space.clip_start = .0003
                space.overlay.show_overlays = False
                space.shading.color_type = "TEXTURE"


def render_review_sheet(rig, queen_obj, throne_root, out_dir):
    """Render turnaround + standalone throne + test pose verification sheets."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.view_settings.exposure = -.7

    world = bpy.data.worlds.new("ReviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.14, 0.11, 0.095, 1.0)
    bg.inputs["Strength"].default_value = 0.7

    bpy.ops.mesh.primitive_plane_add(size=0.36, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "StudioFloor"
    fmat = bpy.data.materials.new("StudioFloorMat")
    fmat.use_nodes = True
    fbsdf = next(n for n in fmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    fbsdf.inputs["Base Color"].default_value = (0.20, 0.14, 0.10, 1.0)
    fbsdf.inputs["Roughness"].default_value = 0.85
    floor.data.materials.append(fmat)

    def add_light(name, kind, loc, rot_deg, energy, color, size=0.25):
        ldata = bpy.data.lights.new(name, type=kind)
        ldata.energy = energy
        ldata.color = color
        if kind == "AREA":
            ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        lobj.rotation_euler = (Vector((0, 0, .045)) - lobj.location).to_track_quat("-Z", "Y").to_euler()

    add_light("KeyWarm", "AREA", (-0.28, -0.32, 0.34), (50, 0, -40), 18.0, (1.0, 0.91, 0.78), 0.35)
    add_light("FillCool", "AREA", (0.30, -0.22, 0.22), (62, 0, 52), 7.5, (0.82, 0.88, 1.0), 0.45)
    add_light("RimLight", "AREA", (0.05, 0.36, 0.28), (-65, 0, 180), 18.0, (1.0, 0.88, 0.72), 0.35)
    add_light("BackFill", "AREA", (-0.12, 0.30, 0.12), (-78, 0, 160), 10.0, (0.96, 0.90, 0.82), 0.40)

    cam_data = bpy.data.cameras.new("ReviewCam")
    cam_data.lens = 55
    cam_data.clip_start = 0.001
    cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def shoot(filename, target_pt, cam_pos):
        cam_obj.location = Vector(cam_pos)
        cam_obj.rotation_euler = (Vector(target_pt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out_dir / filename)
        bpy.ops.render.render(write_still=True)

    S = QUEEN_HEIGHT
    # Place Queen at (-0.015, -0.025, 0) and solid Throne right behind/beside so both read clearly!
    rig.location = (-0.018, -0.018, 0.0)
    throne_root.location = (0.026, 0.022, 0.0)

    target = (0.0, 0.0, 0.048)
    shoot("01_front_34.png", target, (-0.12, -0.23, 0.120))
    shoot("02_front.png", (-0.018, -0.018, 0.050), (-0.018, -0.25, 0.068))
    shoot("03_right_cheek.png", (-0.018, -0.018, 0.068), (-0.21, -0.12, 0.080))
    shoot("04_back.png", (0.005, 0.005, 0.045), (0.08, 0.25, 0.095))
    shoot("07_throne_solid_34.png", (0.026, 0.022, 0.028), (0.14, -0.14, 0.095))

    shoot("08_face.png", (-.018,-.024,.077), (-.046,-.110,.084))
    throne_mesh = bpy.data.objects["ThroneUnified"]
    throne_mesh.hide_render = True
    shoot("09_mantle.png", (-.018,-.018,.046), (.042,.126,.091))
    throne_mesh.hide_render = False
    rig.hide_render = True
    queen_obj.hide_render = True
    shoot("10_throne_inner.png", (.026,.022,.027), (.074,-.063,.063))
    shoot("11_throne_back.png", (.026,.022,.027), (-.029,.107,.055))
    shoot("12_throne_side.png", (.026,.022,.018), (.115,.005,.041))
    queen_obj.hide_render = False
    rig.hide_render = False

    # Pose Test A & B: Attach temporary IK constraints so both hands reach Throne grips accurately!
    ik_constraints = []
    for side in ("L", "R"):
        c = rig.pose.bones[f"Hand_{side}"].constraints.new("IK")
        c.target = bpy.data.objects[f"Grip_{side}"]
        c.chain_count = 3
        c.use_stretch = False
        ik_constraints.append((rig.pose.bones[f"Hand_{side}"], c))

    # Pose Test A: Reach / Grip Throne behind-right (hands actually touch top backrest rail!)
    rig.location = (-0.004, -0.015, 0.0)
    throne_root.location = (0.014, 0.008, 0.002)
    throne_root.rotation_euler = (math.radians(8), math.radians(-10), math.radians(-42))
    for b in rig.pose.bones:
        b.rotation_mode = "XYZ"
    rig.pose.bones["Pelvis"].rotation_euler = (math.radians(4), math.radians(-18), 0)
    rig.pose.bones["Spine"].rotation_euler = (math.radians(6), math.radians(-22), 0)
    rig.pose.bones["Chest"].rotation_euler = (math.radians(6), math.radians(-22), 0)
    rig.pose.bones["Neck"].rotation_euler = (math.radians(-4), math.radians(16), 0)
    rig.pose.bones["Head"].rotation_euler = (math.radians(-4), math.radians(22), 0)
    shoot("05_pose_lift_test.png", (0.0, 0.0, 0.048), (0.14, -0.20, 0.115))

    # Pose Test B: Horizontal Swing Strike pose (holding solid throne out in front-side, matching f22/f38)
    rig.location = (0.0, -0.012, 0.0)
    rig.pose.bones["Pelvis"].rotation_euler = (math.radians(4), math.radians(12), 0)
    rig.pose.bones["Spine"].rotation_euler = (math.radians(8), math.radians(14), 0)
    rig.pose.bones["Chest"].rotation_euler = (math.radians(8), math.radians(14), 0)
    rig.pose.bones["Neck"].rotation_euler = (math.radians(-4), math.radians(-10), 0)
    rig.pose.bones["Head"].rotation_euler = (math.radians(-4), math.radians(-14), 0)
    throne_root.location = (-0.012, -0.042, 0.036)
    throne_root.rotation_euler = (math.radians(-80), math.radians(6), math.radians(38))
    shoot("06_pose_swing_test.png", (0.0, -0.015, 0.050), (-0.15, -0.22, 0.120))

    for pb, c in ik_constraints:
        pb.constraints.remove(c)

    # Reset back to clean neutral rest pose before saving/exporting GLB.
    for b in rig.pose.bones:
        b.rotation_euler = (0.0, 0.0, 0.0)
    rig.location = (-.038, 0, 0)
    throne_root.location = (.038, 0, 0)
    throne_root.rotation_euler = (0.0, 0.0, 0.0)

    for obj in list(bpy.data.objects):
        if obj.name.startswith(("Studio", "Key", "Fill", "Rim", "BackFill", "ReviewCam")):
            bpy.data.objects.remove(obj, do_unlink=True)


def main():
    queen_path, out_dir = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    scan_obj = load_normalized_queen(queen_path)
    scan_tree, scan_sample = build_scan_sampler(scan_obj)
    mirror_tree = make_clean_left_head_mirror(scan_obj)

    queen_obj, bvh_gown, bvh_arm_l, bvh_arm_r = build_unified_queen(scan_obj, mirror_tree)
    throne_obj = build_solid_throne(scan_obj)

    unwrap_and_bake_texture(
        queen_obj, scan_obj, scan_tree, scan_sample, out_dir / "queen_albedo.png", tex_size=1536, is_queen=True
    )
    unwrap_and_bake_texture(
        throne_obj, scan_obj, scan_tree, scan_sample, out_dir / "throne_albedo.png", tex_size=1024, is_queen=False
    )

    # Remove raw scan object now that geometry & albedo are cleanly baked.
    bpy.data.objects.remove(scan_obj, do_unlink=True)

    rig, throne_root = rig_and_skin_queen(queen_obj, throne_obj, bvh_gown, bvh_arm_l, bvh_arm_r)

    paint_joint_transitions(queen_obj, rig)
    carve_side_scrolls(throne_obj)

    rig.location = (-.038, 0, 0)
    throne_root.location = (.038, 0, 0)
    prepare_master(queen_obj, throne_obj)
    # Save scene before rendering/exporting.
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    blend_path = out_dir / "queen_step1.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)

    render_review_sheet(rig, queen_obj, throne_root, out_dir)

    # Export clean GLB at neutral rest pose for glTF validator check.
    glb_path = out_dir / "queen_step1.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_apply=False,
    )

    stats = {
        "queenVerts": len(queen_obj.data.vertices),
        "queenFaces": len(queen_obj.data.polygons),
        "throneVerts": len(throne_obj.data.vertices),
        "throneFaces": len(throne_obj.data.polygons),
        "bones": [b.name for b in rig.data.bones],
        "glbBytes": glb_path.stat().st_size,
        "glbSha256": hashlib.sha256(glb_path.read_bytes()).hexdigest(),
    }
    (out_dir / "step1_stats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print("STEP1_STATS:", json.dumps(stats))


if __name__ == "__main__":
    main()
