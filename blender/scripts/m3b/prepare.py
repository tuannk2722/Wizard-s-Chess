"""Freeze the M3A studies and create neutral working copies with editable-region IDs."""
import hashlib
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "m3a"))
from measure import Surface
from survey import open_blend, read_json, write_json, triangles, world_vertices


def marker(name, position):
    point = bpy.data.objects.new(name, None)
    point.empty_display_type = 'SPHERE'
    point.empty_display_size = .0004
    point.location = np.asarray(position) / 1000
    point.hide_viewport = True
    bpy.context.scene.collection.objects.link(point)


def mask(name, points):
    x, y, z = points.T
    if name == "queen_body":
        return (x > -.6) & (x < 17) & (z < 6.6) & (y < 13.5)
    if name == "king_scabbard":
        return (z < -1.0) & (abs(x) < 3.45) & (abs(y) < 1.48)
    return np.zeros(len(x), dtype=bool)


def prepare(a, out):
    scale = read_json(a / "scale-manifest.json")
    scale["stage"] = "M3B_SAMPLE_01"
    anatomy = read_json(a / "measurements/anatomy.json")
    folder = out / "rest"
    folder.mkdir(exist_ok=True)
    checks = {}
    for line in (a / "SHA256SUMS.txt").read_text().splitlines():
        expected, filename = line.split("  ", 1)
        with (a / filename).open("rb") as stream:
            checks[filename] = hashlib.file_digest(stream, 'sha256').hexdigest()
        assert checks[filename] == expected, filename
    write_json(out / "baseline-hashes.json", checks)
    for name, spec in scale["assets"].items():
        factor = spec["factor_vs_m2_master"]
        objects = open_blend(a / "baseline" / f"{name}-before.blend")
        scene = bpy.context.scene
        scene.name = "M3B - Rest - " + name
        scene["stage"] = "M3B REST / locked except M3B_allowed faces"
        scene.unit_settings.system = "METRIC"
        scene.unit_settings.scale_length = 1
        scene.unit_settings.length_unit = "MILLIMETERS"
        for obj in list(scene.objects):
            if not obj.parent:
                obj.matrix_world = Matrix.Scale(factor, 4) @ obj.matrix_world
        bpy.context.view_layer.update()
        spec["meshes"] = []
        for obj in objects:
            mesh = obj.data
            coords = world_vertices(obj) * 1000
            tri = triangles(mesh)
            assert len(mesh.polygons) == len(tri)
            allowed = mask(name, coords)[tri].all(axis=1)
            flag = mesh.attributes.new("M3B_allowed", "BOOLEAN", "FACE")
            flag.data.foreach_set("value", allowed)
            spec["meshes"].append(dict(name=obj.name, faces=len(tri), allowed=int(allowed.sum()),
                                       verts=len(coords), uv=len(mesh.uv_layers)))
        surf = Surface(objects)
        print(name, spec["meshes"], surf.low, surf.high, flush=True)
        assert np.max(abs(surf.span - spec["proposed_xyz_mm"])) < .001
        points = {key: (np.array(p["position_mm"]) * factor).tolist()
                  for key, p in anatomy.get(name, {}).get("points", {}).items()}
        for level in (.06, .18, .30, .50, .85):
            points[f"Z{round(level * 1000):03}"] = [0, 0, surf.coordinate(2, level)]
        if name == "king_sword":
            points["M3A_anchor"] = [0, 0, surf.coordinate(2, .16)]
        if name == "king_scabbard":
            points["M3A_opening"] = [0, 0, float(surf.low[2])]
        spec["markers_mm"] = points
        for label, pos in points.items():
            marker("Guide." + label, pos)
        if name in ("queen_body", "king_sword", "king_scabbard"):
            np.savez(out / f"{name}.npz", v=surf.vertices, f=surf.triangles)
            if name == "queen_body":
                for x in (0, 4, 6, 8, 10, 12, 14, 16):
                    for z in (.2, .5, 1, 2, 3, 4, 5, 6):
                        print(x, z, [round(h[1][1], 2) for h in surf.line(1, (x, z))])
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"{name}.blend"), compress=True)
    write_json(out / "scale.json", scale)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[-2:]))
