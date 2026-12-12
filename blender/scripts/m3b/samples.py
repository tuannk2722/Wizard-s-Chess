"""Build the two limited M3B visual samples on copies. Modelling coordinates are mm."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import convex_hull_2d

sys.path.insert(0, str(Path(__file__).parent))
from prepare import marker, open_blend, read_json, world_vertices, write_json

Q, K = "queen_body", "king_scabbard"
LEG = "L.Shoe_to_hip"
DEPTH = 8.6
OFFSET_Y = .13

# z, centre X, front, back, half-width. The underside of the old shoe constrains
# the first rows; from the heel up, the contour is a design hypothesis.
LIMB = [
    (0, 8.8, -16.80, -4.9, 3.78), (.12, 8.8, -17.03, -4.71, 3.99),
    (.31, 8.8, -17.17, -4.55, 4.08), (.53, 8.8, -17.22, -4.51, 4.13),
    (.64, 8.8, -17.12, -4.58, 4.03), (.74, 8.8, -17.26, -4.46, 4.14),
    (1.47, 8.8, -17.53, -4.19, 4.30), (2.2, 8.8, -17.36, -4.02, 4.22),
    (3, 8.8, -16.89, -3.9, 3.91), (3.7, 8.8, -15.89, -3.79, 3.58),
    (4.23, 8.8, -14.55, -3.71, 3.16), (4.75, 8.8, -12.45, -3.63, 2.86),
    (5.4, 8.8, -10.54, -3.5, 2.55), (6.5, 8.8, -9.30, -3.26, 2.48),
    (7.3, 8.8, -8.84, -3.0, 2.55), (7.45, 8.8, -8.93, -2.82, 2.68),
    (7.8, 8.8, -8.78, -2.69, 2.68), (7.98, 8.8, -8.4, -2.81, 2.42),
    (8.12, 8.8, -8.07, -3.02, 2.23), (10, 8.83, -7.58, -1.85, 2.46),
    (13, 8.92, -7.06, -.08, 2.98), (16.3, 9.06, -6.38, 1.6, 3.43),
    (19, 9.18, -5.94, 2.42, 3.54), (22, 9.3, -5.47, 2.25, 3.28),
    (24.6, 9.42, -5.52, 2.04, 3.16), (26.06, 9.47, -5.78, 2.46, 3.37),
    (27.8, 9.35, -5.45, 2.88, 3.46), (31, 9, -5.4, 3.92, 3.81),
    (36, 8.2, -5.63, 4.71, 4.26), (41, 7.4, -5.85, 5.15, 4.64),
    (46.3, 6.8, -5.99, 5.51, 4.89), (49.3, 6.55, -5.74, 5.52, 4.74),
    (51.32, 6.47, -5.1, 4.84, 4.12), (52.6, 6.47, -3.71, 3.45, 3.13),
    (53.47, 6.47, -1.86, 1.6, 1.6), (53.71, 6.47, -.52, .26, .38)
]
LINING = [
    (-1, 8.36, -23, 11.3, 7.6), (.69, 8.36, -23, 11.3, 7.6),
    (1.1, 8.36, -22, 10.9, 7.5), (2.55, 8.49, -21, 10.4, 7.16),
    (3.77, 8.6, -18.7, 10.12, 6.94), (4.7, 8.68, -16.93, 9.8, 6.75),
    (5.32, 8.75, -14.27, 9.6, 6.65), (5.83, 8.8, -11.87, 9.44, 6.51),
    (6.56, 8.8, -10.15, 9.32, 5.19), (8, 8.8, -9.02, 9.14, 4.64),
    (12, 8.84, -7.28, 8.74, 4.70), (17, 8.98, -6.30, 8.18, 4.77),
    (22, 9.12, -6.01, 7.33, 4.83), (26, 9.18, -7.12, 6.7, 5.21),
    (30, 8.93, -6.98, 6.5, 5.34), (36, 8.2, -7.11, 6.39, 5.69),
    (41, 7.4, -7.16, 6.38, 5.82), (46.3, 6.8, -7.08, 6.55, 5.83),
    (49.3, 6.55, -6.76, 6.52, 5.58), (51.32, 6.47, -6.12, 5.86, 5.06),
    (53, 6.47, -4.66, 4.4, 3.99), (54.12, 6.47, -2.63, 2.37, 2.27),
    (54.53, 6.47, -.73, .47, .54)
]


def profiles(rows, shoe=False):
    t = np.arange(96) * (np.pi / 48)
    rings = []
    for z, x, front, back, width in rows:
        c, s = np.cos(t), np.sin(t)
        if shoe:
            shift = np.interp(z, [4.23, 5.4, 8, 13, 19, 26], [0, .20, .74, 1.04, .90, 0])
            front += shift
            back += shift
            # Slightly broader toe and narrower heel, with shallow fluting on the upper.
            amount = np.interp(z, [.62, .8, 2.7, 4.3, 5.3], [0, 1, 1, .4, 0])
            flute = 1 + .021 * amount * np.cos(18*t) * np.maximum(-s, 0)
            c = c * flute * (1 - .105*s * np.clip((6-z)/2, 0, 1))
            s = s * flute
        else:
            power = np.interp(z, [0, 4, 6, 8, 12, 22], [.73, .77, 1.06, 1.13, 1.03, 1])
            c, s = [np.sign(v) * abs(v)**power for v in (c, s)]
        u = x + width*c
        v = (front+back)/2 + (back-front)/2*s
        if not shoe and z < 6.56:
            # Tuck the lining behind the folded arch. Leave room for the top of the shoe.
            limit = np.interp(z, [0,1.1,2.55,3.77,4.7,5.32,5.83],
                              [5.15,5.08,4.96,4.43,3.77,3.22,2.94])
            weight = np.clip((-v-4)/6, 0, 1)
            taper = (8.8 + c*limit / .94)
            u = (1-weight)*u + weight*taper
        if z > 36:
            u -= np.interp(z, [36, 41, 46, 49, 52, 54], [0,.12,.38,.42,.17,0])*np.maximum(c,0)
        rings.append(np.column_stack((u,v,t*0 + z)))
    return np.asarray(rings)


def prop_profile(out, z0):
    points = np.load(out / "king_sword.npz")["v"]
    root = float(points[:, 2].min() + .16 * np.ptp(points[:, 2]))
    xy = points[points[:, 2] >= root, :2]
    indices = convex_hull_2d([Vector(p) for p in xy])
    hull = xy[indices]
    center = (hull.min(0) + hull.max(0)) / 2
    t = np.arange(96) * (np.pi / 48)
    normals = np.column_stack((np.cos(t), np.sin(t)))
    radius = np.max((hull-center) @ normals.T, axis=0)
    rows = []
    for dz, pad in [(-.8, .4), (.10, .4), (.19, .34), (.34, .28), (.53, .27),
                    (2, .27), (4, .27), (6, .27), (8, .27), (8.37, .27),
                    (8.48, .21), (8.57, .10), (DEPTH, .04)]:
        mat = np.stack((normals, np.roll(normals, -1, axis=0)), axis=1)
        b = np.column_stack((radius, np.roll(radius, -1))) + pad
        contour = np.linalg.solve(mat, b[..., None])[..., 0]
        contour[:,1] += OFFSET_Y
        rows.append(np.column_stack((contour, np.full(len(t), z0+dz))))
    write_json(out / "prop-reference.json", dict(origin_mm=[*center.tolist(),root],
               projection=hull.tolist(), offset_y=OFFSET_Y, mouth_z_mm=z0, sample_depth_mm=DEPTH))
    return np.array(rows)


def loft(name, rings):
    levels, count = rings.shape[:2]
    faces = []
    for row in range(levels-1):
        for i in range(count):
            a, b = row*count+i, row*count+(i+1)%count
            faces.extend(((a,b,b+count), (a,b+count,a+count)))
    pts = rings.reshape(-1, 3).tolist()
    for row, reverse in ((0, True), (levels-1, False)):
        center = len(pts)
        pts.append(rings[row].mean(0).tolist())
        for i in range(count):
            tri = (center, row*count+i, row*count+(i+1)%count)
            faces.append(tri[::-1] if reverse else tri)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def color(obj, label, rgb):
    m = bpy.data.materials.new(label)
    m.diffuse_color = (*rgb, 1.)
    obj.data.materials.append(m)


def build(name, out):
    obj, = open_blend(out / "rest" / f"{name}.blend")
    scene = bpy.context.scene
    scene.name = "M3B - Sample - " + name
    scene["stage"] = "LOCAL SAMPLE / owner review"
    xyz = world_vertices(obj)*1000
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    obj.data.vertices.foreach_set("co", xyz.ravel())
    obj.data.update()
    obj.data.materials.clear()
    color(obj, "01 | RAW", (.68,.54,.35))
    color(obj, "02 | Inner sample", (.07,.38,.43))
    attr = obj.data.attributes.new("M3B_source", 'INT', 'FACE')
    attr.data.foreach_set("value", np.arange(1, 1+len(obj.data.polygons), dtype=np.int32))
    rings = profiles(LINING) if name == Q else prop_profile(out, float(xyz[:,2].min()))
    tool = loft("Local relief", rings)
    for mat in obj.data.materials:
        tool.data.materials.append(mat)
    tool.data.polygons.foreach_set("material_index", np.ones(len(tool.data.polygons), np.int32))
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("Local sample", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = tool
    mod.solver = 'MANIFOLD'
    print("RELIEF", name, flush=True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    obj.data.transform(Matrix.Scale(.001, 4))
    idx = np.empty(len(obj.data.polygons), np.int32)
    obj.data.polygons.foreach_get("material_index", idx)
    print(name, len(idx), idx.sum(), obj.data.attributes.keys(), flush=True)
    assert idx.sum() > 500
    obj.data.polygons.foreach_set("use_smooth", np.ones(len(idx), bool))
    # Keep the seam crisp while smoothing the wall faces.
    edge_ids = np.empty(len(obj.data.loops), np.int32)
    obj.data.loops.foreach_get("edge_index", edge_ids)
    lengths = np.empty(len(idx), np.int32)
    obj.data.polygons.foreach_get("loop_total", lengths)
    seam = np.bincount(edge_ids, weights=np.repeat(idx, lengths), minlength=len(obj.data.edges)) == 1
    obj.data.attributes["sharp_edge"].data.foreach_set("value", seam)
    if name == Q:
        leg = loft(LEG, profiles(LIMB, True))
        leg.data.transform(Matrix.Scale(.001, 4))
        color(leg, "03 | Footwear", (.29,.092,.041))
        color(leg, "04 | Covered limb", (.76,.34,.10))
        for f in leg.data.polygons:
            f.use_smooth = True
            f.material_index = int(f.center.z > .008)
        for key, xyz in dict(ankle=(8.8,-6.82,5.4), knee=(9.47,-1.66,26.06),
                             hip=(6.47,-.13,51.32)).items():
            marker("Sample.L."+key, xyz)
    else:
        marker("Sample.limit", (0,OFFSET_Y,rings[-1,0,2]))
        ref = read_json(out / "prop-reference.json")
        xy = np.asarray(ref["projection"]) - ref["origin_mm"][:2]
        guide = bpy.data.curves.new("Sample.Envelope", "CURVE")
        guide.dimensions = "3D"
        for depth in (0, 4, 8):
            spline = guide.splines.new("POLY")
            spline.points.add(len(xy)-1)
            for point, (x,y) in zip(spline.points,xy):
                point.co = x*.001, (y+OFFSET_Y)*.001, (depth+ref["mouth_z_mm"])*.001, 1
            spline.use_cyclic_u = True
        proxy = bpy.data.objects.new(guide.name, guide)
        proxy.hide_viewport = proxy.hide_render = True
        scene.collection.objects.link(proxy)
    scene.display.shading.color_type = 'MATERIAL'
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.clip_start = .00001
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
            view.region_3d.view_location = (0, 0, .024 if name == Q else .002)
            view.region_3d.view_distance = .109 if name == Q else .023
            view.region_3d.view_rotation = Vector((-.35,1,1)).to_track_quat('-Z','Y')
            view.region_3d.view_perspective = 'ORTHO'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}-sample.blend"), compress=True)


if __name__ == "__main__":
    for name in (K, Q):
        build(name, Path(sys.argv[-1]))
