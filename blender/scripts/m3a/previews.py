"""Render neutral orthographic views and save independent before-reconstruction scenes."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from survey import bounds, catalog, import_source, open_blend, read_json, world_vertices, write_json


# Each basis has screen-right, screen-up and camera-outward vectors.
VIEWS = {
    "front": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
    "back": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "left": ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    "right": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
    "top": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "bottom": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
}


def describe_scene(objects):
    return bounds(np.concatenate([world_vertices(obj) for obj in objects]))


def configure_render():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    shade = scene.display.shading
    shade.light = "STUDIO"
    shade.studio_light = "paint.sl"
    shade.color_type = "SINGLE"
    shade.single_color = (0.68, 0.62, 0.50)
    shade.background_type = "WORLD"
    shade.show_shadows = True
    shade.show_cavity = True
    shade.cavity_type = "BOTH"
    shade.curvature_ridge_factor = 1.1
    shade.curvature_valley_factor = 1.0
    shade.show_specular_highlight = True
    if not scene.world:
        scene.world = bpy.data.worlds.new("M3A preview backdrop")
    scene.world.color = (0.04, 0.05, 0.065)
    return scene


def camera_for(scene, orientation, extent, center, span, name):
    camera = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = float(span)
    camera.data.clip_start = max(0.00001, extent / 1000)
    camera.data.clip_end = max(10, 10 * extent)
    camera.location = Vector(center) + Vector(orientation[2]) * (extent * 2.5)
    camera.rotation_euler = Matrix(orientation).transposed().to_euler()
    return camera


def render_views(objects, folder, views, keep_cameras=False):
    geom = describe_scene(objects)
    low, high = np.array(geom["min"]), np.array(geom["max"])
    extent = float((high - low).max())
    center = (low + high) * 0.5
    span = 1.12 * extent
    scene = configure_render()
    folder.mkdir(parents=True, exist_ok=True)
    info = {"bounds": geom, "center": center.tolist(), "span": span, "size_px": 512, "views": {}}
    for name in views:
        orientation = VIEWS[name]
        camera = camera_for(scene, orientation, extent, center, span, "M3A · " + name)
        scene.camera = camera
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        info["views"][name] = orientation
        if not keep_cameras:
            bpy.data.objects.remove(camera, do_unlink=True)
    write_json(folder / "camera.json", info)
    return info


def calibrate_scan(objects, reference):
    rotation = Matrix(reference["raw_rotation"]).to_4x4()
    for obj in objects:
        if obj.parent:
            # Detach only diagnostic copies, preserving their evaluated raw world matrices.
            world = obj.matrix_world.copy()
            obj.parent = None
            obj.matrix_world = world
        obj.matrix_world = rotation @ obj.matrix_world
    bpy.context.view_layer.update()
    geom = describe_scene(objects)
    lo, hi = np.array(geom["min"]), np.array(geom["max"])
    origin = np.array([(lo[0] + hi[0]) * 0.5, (lo[1] + hi[1]) * 0.5, lo[2]])
    k = reference["catalogue_width_depth_height_m"][2] / (hi[2] - lo[2])
    transform = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(origin))
    for obj in objects:
        obj.matrix_world = transform @ obj.matrix_world
    bpy.context.view_layer.update()
    return {"rotation": [list(row) for row in rotation.to_3x3()],
            "source_origin_rotated_BU": origin.tolist(), "metres_per_import_BU": k,
            "source_bounds_rotated_BU": geom, "calibrated_bounds_m": describe_scene(objects)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("assets", "scans", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--asset", action="append")
    parser.add_argument("--scans-only", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    out = args.output
    if not args.scans_only:
        for name, row in catalog(args.assets).items():
            if args.asset and name not in args.asset:
                continue
            objects = open_blend(Path(row["master_file"]))
            print("PREVIEW", name, flush=True)
            # Use source UV/material data from the master. Do not write to that master.
            bpy.context.preferences.filepaths.save_version = 0
            render_views(objects, out / "views" / name, VIEWS, keep_cameras=True)
            scene = bpy.context.scene
            scene.name = "M3A · Before reconstruction · " + name
            scene.camera = bpy.data.objects["M3A · front"]
            scene.render.filepath = "//m3a-preview.png"
            scene["stage"] = "RAW_REST_GEOMETRY / M3A assessment only"
            scene["source_file"] = row["source"]
            scene["source_master"] = Path(row["master_file"]).name
            scene["pose"] = "Unchanged imported neutral mesh; no assembly"
            folder = out / "baseline"
            folder.mkdir(exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=str(folder / (name + "-before.blend")), compress=True)
    if not args.asset:
        scans = read_json(args.assets / "reports" / "assembly_validation" / "museum_references.json")["references"]
        for name, row in scans.items():
            filename = "warder" if name == "rook" else name
            print("SCAN PREVIEW", name, flush=True)
            objects = import_source(args.scans / f"a_{filename}_from_the_lewis_chessmen.glb")
            info = calibrate_scan(objects, row)
            folder = out / "views" / ("scan_" + name)
            render_views(objects, folder, ("front", "left", "top", "bottom"))
            write_json(folder / "calibration.json", info)


if __name__ == "__main__":
    main()
